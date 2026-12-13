#ifndef OPENPLOTTER_SCALE_H
#define OPENPLOTTER_SCALE_H
#include <stdbool.h>
#include <stdint.h>

enum { CENTRE = 1, LEFT = 2, RIGHT = 4, WINDOW = 8 };
enum phase { BASELINE, ARMED, TRANSIT, QUIET, PULSE, DWELL, DONE, FAILED };
typedef struct {
    enum phase phase;
    const char *fault;
    int counts_per_g;
    uint64_t last, start, sample_at, first, onset[3], cleared[3], quiet_since, pulse_at;
    uint32_t sequence;
    int32_t readings[WINDOW], last_raw;
    int64_t anchor, before, after; // sums of WINDOW raw conversions
    unsigned used, repeats;
    bool held, seen_sample;
} Scale;

// One manual trial. Initialise to zero except counts_per_g (signed, calibrated).
// All times are monotonic microseconds. Call on each scan, including between
// conversions. sequence is zero for no new conversion, then 1, 2, ... on reads.
void observe(Scale *s, uint64_t now, bool permit, unsigned blocked, uint32_t sequence,
             int32_t raw);
void reject(Scale *s, const char *reason);
#endif
