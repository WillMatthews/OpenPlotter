// Transport Rev A, Pico WH. No motion commands, no UART, no PWM.
#include "report.h"
#include "hardware/adc.h"
#include "hardware/i2c.h"
#include "pico/multicore.h"
#include "pico/stdlib.h"
#include "pico/util/queue.h"
#include <stdio.h>

static queue_t messages;
static uint64_t now(void *ctx) {
    (void)ctx;
    return time_us_64();
}

static int transfer(void *ctx, uint8_t addr, bool read, uint8_t *data,
                    int length, bool nostop, uint64_t deadline) {
    i2c_inst_t *port = ctx;
    absolute_time_t until = from_us_since_boot(deadline);
    int rc = read ? i2c_read_blocking_until(port, addr, data, length, nostop, until)
                  : i2c_write_blocking_until(port, addr, data, length, nostop, until);
    if (rc != length)
        return rc == PICO_ERROR_TIMEOUT ? -2 : rc;
    // SDK 2.2.0 waits for and clears STOP on writes. Its read helper
    // returns on RX FIFO availability. Finish the read before retargeting.
    if (read && !nostop) {
        i2c_hw_t *hw = i2c_get_hw(port);
        while (!(hw->raw_intr_stat & I2C_IC_RAW_INTR_STAT_STOP_DET_BITS)) {
            if (time_reached(until)) return -2;
        }
        (void)hw->clr_stop_det;
    }
    if (!nostop)
        busy_wait_us_32(FAST_SCAN ? 2 : 5); // TCA9548A bus-free time
    return rc;
}

static void sampler(void) {
    static Snapshot r;
    Diagnostic *d = &r.diag;
    d->period_us = FAST_SCAN ? FAST_US : STATIC_US;
    d->contacts_only = CONTACTS_ONLY;
    adc_init();
    adc_gpio_init(26);
    adc_select_input(0);
    r.bus_hz = i2c_init(i2c0, FAST_SCAN ? 400000 : 100000);
    for (unsigned pin = 20; pin <= 21; ++pin) {
        gpio_disable_pulls(pin);
        gpio_set_function(pin, GPIO_FUNC_I2C);
    }
    Bus bus = {i2c0, now, transfer};
    uint64_t due = time_us_64(), next_report = due;
    for (;;) {
        busy_wait_until(from_us_since_boot(due));
        uint32_t previous = r.gpio;
        uint16_t contacts = d->contacts;
        r.stamp = time_us_64();
        r.gpio = gpio_get_all() & DIRECT; // GP16/17 from one hardware snapshot
        r.adc = adc_read();
        if (d->scans)
            r.changed |= previous ^ r.gpio;
        bool had_frame = d->fresh;
        acquire(d, &bus, due);
        if (had_frame && d->fresh)
            r.contacts_changed |= contacts ^ d->contacts;
        if (r.stamp >= next_report && (d->fresh || d->halted)) {
            if (queue_try_add(&messages, &r)) {
                r.changed = 0;
                r.contacts_changed = 0;
            } else {
                r.dropped++;
            }
            next_report = r.stamp + 100000;
        }
        due = next_slot(d, due, time_us_64());
    }
}

int main(void) {
    gpio_init(13);
    gpio_put(13, false);
    gpio_set_dir(13, GPIO_OUT); // active inhibit, never written high
    for (unsigned pin = 0; pin <= 28; ++pin) {
        if (pin == 13) continue;
        if ((DIRECT & BIT(pin)) || pin == 11) {
            gpio_init(pin);
            gpio_disable_pulls(pin);
        } else if (pin == 0 || pin == 2 || pin == 4 || pin == 6 ||
                   pin == 8 || pin == 9 || pin == 12) {
            gpio_init(pin);
            gpio_pull_down(pin); // passive motor and servo inputs
        }
    }
    queue_init(&messages, sizeof(Snapshot), 2);
    stdio_init_all();
    multicore_launch_core1(sampler);
    uint64_t last = time_us_64();
    for (;;) {
        Snapshot sample;
        if (queue_try_remove(&messages, &sample)) {
            last = time_us_64();
            if (stdio_usb_connected())
                report(&sample, last);
        } else if (time_us_64() - last > 500000) {
            printf("{\"fault\":[\"sampler_silent\"],\"frame\":null}\n");
            last = time_us_64();
        } else {
            sleep_ms(1);
        }
    }
}
