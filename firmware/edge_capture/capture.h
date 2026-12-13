#ifndef OPENPLOTTER_CAPTURE_H
#define OPENPLOTTER_CAPTURE_H
#include <stdint.h>
enum { PERIOD_US = 20, MAX_GAP_US = 50, WINDOW_US = 3000000,
       MIN_DWELL_US = 20000, CHANNELS = 4 };
enum Problem { TIMING = 1, START = 2, REVERSAL = 4, INCOMPLETE = 8, SHORT_DWELL = 16 };

typedef struct {
    uint32_t first[CHANNELS], last[CHANNELS];
    uint32_t samples, previous, end, worst, fault, seen;
} Capture;

// Zero before each acquisition. Bits 0..3 follow GP16..19. Asserted = 1.
static inline void sample(Capture *c, uint32_t before, uint32_t after, uint32_t asserted) {
    if (after < before || (c->samples && before <= c->end) || asserted > 15)
        c->fault |= TIMING;
    uint32_t gap = after - c->previous;
    if (gap > c->worst) c->worst = gap;
    if (gap > MAX_GAP_US) c->fault |= TIMING;
    if (!c->samples && asserted) c->fault |= START;
    if (c->seen & ~asserted) c->fault |= REVERSAL;
    if (asserted != c->seen) {
        for (unsigned i = 0; i < CHANNELS; ++i) {
            uint32_t bit = 1u << i;
            if ((asserted & bit) && !(c->seen & bit)) {
                c->first[i] = c->previous;
                c->last[i] = after;
            }
        }
        c->seen |= asserted;
    }
    c->previous = before;
    c->end = after;
    c->samples++;
}

static inline void finish(Capture *c) {
    if (c->end < WINDOW_US || c->end > WINDOW_US + MAX_GAP_US || c->seen != 15)
        c->fault |= INCOMPLETE;
    for (unsigned i = 0; i < CHANNELS; ++i)
        if (c->first[i] < MIN_DWELL_US || c->last[i] > WINDOW_US - MIN_DWELL_US)
            c->fault |= SHORT_DWELL;
}
#endif
