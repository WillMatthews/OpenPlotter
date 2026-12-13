// Standalone RP2040 Pico. Never fit this firmware to the transport carrier.
#include "hardware/sync.h"
#include "pico/multicore.h"
#include "pico/stdlib.h"
#include "pico/util/queue.h"
#include "scale.h"
#include <stdio.h>

enum { DAT = 2, CLK = 3, ARM = 4, BEAMS = 5, SEAT = 18, VALID = 19, READY = 22 };
typedef struct {
    uint64_t time;
    uint32_t sequence, lost;
    int32_t raw;
    enum phase phase;
    const char *fault;
    unsigned blocked;
    bool fresh;
} Record;
static queue_t records;

// Data ready is already low. 24 MSB-first bits plus one A128 select pulse.
// Critical region in SRAM, no stdio or interrupts during a clock high.
static bool __not_in_flash_func(convert)(int32_t *raw) {
    uint32_t data = 0;
    uint32_t flags = save_and_disable_interrupts();
    uint64_t start = time_us_64();
    for (unsigned i = 0; i < 25; ++i) {
        gpio_put(CLK, true);
        busy_wait_us_32(2);
        if (i < 24)
            data = (data << 1) | gpio_get(DAT);
        gpio_put(CLK, false);
        busy_wait_us_32(2);
    }
    bool ok = gpio_get(DAT) && time_us_64() - start < 250;
    restore_interrupts(flags);
    *raw = (int32_t)(data ^ 0x800000) - 0x800000;
    return ok;
}

static void acquire(void) {
    static Scale s = {.counts_per_g = COUNTS_PER_G};
    Record r = {0};
    bool arm_released = false, active = false, saw_high = false;
    uint64_t boot = time_us_64(), due = boot, last_report = 0, pressed = 0;
    for (;;) {
        busy_wait_until(from_us_since_boot(due));
        uint32_t pins = gpio_get_all();
        bool button = !(pins & (1u << ARM));
        r.blocked = (~pins >> BEAMS) & 7;
        uint64_t now = time_us_64();
        if (!button) {
            arm_released = true;
            pressed = 0;
        } else if (!pressed) {
            pressed = now;
        }
        if (COUNTS_PER_G && arm_released && !active && button &&
            now - pressed >= 50000 && now - boot >= 500000) {
            active = true;
            r.sequence = 0;
        }
        r.fresh = false;
        if (pins & (1u << DAT)) {
            saw_high = true;
        } else {
            bool ok = convert(&r.raw);
            if (active && (!ok || !saw_high))
                reject(&s, "adc_handshake");
            r.fresh = ok && saw_high;
            if (r.fresh)
                ++r.sequence;
            saw_high = false;
        }
        r.time = time_us_64();
        if (active) {
            observe(&s, r.time, button, r.blocked, r.fresh ? r.sequence : 0, r.raw);
            // Validity falls before an invalidated pulse can clear.
            gpio_put(VALID,
                     s.phase != FAILED && s.phase != DONE && s.phase != BASELINE);
            gpio_put(SEAT, s.phase == PULSE);
            gpio_put(READY, s.phase == ARMED);
        }
        if (r.fresh || r.phase != s.phase || r.time - last_report >= 100000) {
            r.phase = s.phase;
            r.fault = s.fault;
            if (!queue_try_add(&records, &r))
                ++r.lost;
            last_report = r.time;
        }
        due += 1000;
        if (time_us_64() > due)
            due = time_us_64() + 1000;
    }
}

int main(void) {
    for (unsigned i = DAT; i <= BEAMS + 2; ++i) {
        gpio_init(i);
        if (i == CLK) {
            gpio_put(i, false);
            gpio_set_dir(i, GPIO_OUT);
        } else
            gpio_pull_up(i);
    }
    const unsigned outputs[] = {SEAT, VALID, READY};
    for (unsigned i = 0; i < 3; ++i) {
        gpio_init(outputs[i]);
        gpio_put(outputs[i], false);
        gpio_set_dir(outputs[i], GPIO_OUT);
    }
    queue_init(&records, sizeof(Record), 16);
    stdio_init_all();
    multicore_launch_core1(acquire);
    for (;;) {
        Record r;
        queue_remove_blocking(&records, &r);
        if (stdio_usb_connected())
            printf("%llu,%u,%d,%u,%d,%d,%u,%s\n", (unsigned long long)r.time,
                   (unsigned)r.sequence, (int)r.raw, r.blocked, r.fresh, r.phase,
                   (unsigned)r.lost, r.fault ? r.fault : "-");
    }
}
