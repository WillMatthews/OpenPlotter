// Bench only. No bridge enable, PWM or motion interfaces.
#include "report.h"
#include "pico/multicore.h"
#include "pico/stdlib.h"
#include "pico/util/queue.h"

static queue_t results;
static void acquire(void) {
    for (;;) {
        (void)multicore_fifo_pop_blocking();
        Capture c = {0};
        uint32_t start = time_us_32(), due = 0;
        do {
            uint32_t before;
            do {
                before = time_us_32() - start;
            } while (before < due);
            uint32_t bits = (~gpio_get_all() >> 16) & 15u;
            uint32_t after = time_us_32() - start;
            sample(&c, before, after, bits);
            due = before + PERIOD_US;
        } while (c.end < WINDOW_US);
        finish(&c);
        queue_add_blocking(&results, &c);
    }
}

int main(void) {
    gpio_init(13);
    gpio_put(13, false);
    gpio_set_dir(13, GPIO_OUT);
    for (unsigned i = 0; i < 13; ++i) {
        gpio_init(i);
        if (i == 0 || i == 2 || i == 4 || i == 6 || i == 8 || i == 9 || i == 12)
            gpio_pull_down(i);
        else
            gpio_disable_pulls(i);
    }
    for (unsigned i = 16; i <= 19; ++i) {
        gpio_init(i);
        gpio_disable_pulls(i);
    }
    queue_init(&results, sizeof(Capture), 1);
    stdio_init_all();
    multicore_launch_core1(acquire);
    unsigned sequence = 0;
    for (;;) {
        if (getchar_timeout_us(100000) != 'E') continue;
        multicore_fifo_push_blocking(1);
        Capture c;
        queue_remove_blocking(&results, &c);
        emit(&c, ++sequence);
        fflush(stdout);
    }
}
