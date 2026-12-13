#include "scale.h"
#include <string.h>

static int64_t magnitude(int64_t x) { return x < 0 ? -x : x; }

void reject(Scale *s, const char *reason) {
    if (!s->fault)
        s->fault = reason;
    s->phase = FAILED;
}

static bool plateau(Scale *s, int64_t *sum) {
    int32_t low = s->readings[0], high = low;
    int64_t diff = 0, total = 0;
    for (unsigned i = 0; i < WINDOW; ++i) {
        int32_t v = s->readings[i];
        if (v > high)
            high = v;
        if (v < low)
            low = v;
        diff += i < WINDOW / 2 ? -v : v;
        total += v;
    }
    int64_t gain = magnitude(s->counts_per_g);
    if (high == low || 2LL * (high - low) > gain ||
        magnitude(diff) * 100 > 15 * gain * (WINDOW / 2))
        return false;
    *sum = total;
    return true;
}

static void sample(Scale *s, uint64_t now, int32_t raw) {
    int64_t gain = magnitude(s->counts_per_g);
    if (s->phase == ARMED &&
        2 * magnitude(WINDOW * (int64_t)raw - s->anchor) > WINDOW * gain) {
        reject(s, "baseline_changed");
        return;
    }
    if (s->phase == ARMED) {
        memmove(s->readings, s->readings + 1, sizeof(int32_t) * (WINDOW - 1));
        s->readings[WINDOW - 1] = raw;
        if (!plateau(s, &s->before))
            reject(s, "baseline_drift");
        return;
    }
    if (s->phase == PULSE || s->phase == DWELL) {
        if (2 * magnitude(WINDOW * (int64_t)raw - s->after) > WINDOW * gain)
            reject(s, "lost_load");
        return;
    }
    if (s->phase == BASELINE && now - s->start < 100000)
        return;
    if (s->phase == QUIET && now - s->quiet_since < 170000)
        return;
    if (s->phase != QUIET && s->phase != BASELINE)
        return;
    s->readings[s->used++] = raw;
    if (s->used != WINDOW)
        return;
    s->used = 0;
    if (s->phase == BASELINE) {
        if (!plateau(s, &s->before)) {
            reject(s, "baseline_noisy");
            return;
        }
        s->anchor = s->before;
        s->phase = ARMED;
    } else {
        if (!plateau(s, &s->after)) {
            reject(s, "load_noisy");
            return;
        }
        int64_t change = (s->after - s->before) * (s->counts_per_g < 0 ? -1 : 1);
        // A4 80 gsm is 4989.6 mg. Trial window 3990..5990 mg.
        if (change * 1000 < 3990 * gain * WINDOW ||
            change * 1000 > 5990 * gain * WINDOW) {
            reject(s, "wrong_mass");
            return;
        }
        s->phase = PULSE;
        s->pulse_at = now;
    }
}

static void transit(Scale *s, uint64_t now, unsigned blocked) {
    if (s->phase == ARMED && blocked) {
        s->phase = TRANSIT;
        s->first = now;
    }
    if (s->phase != TRANSIT) {
        if (blocked)
            reject(s, "out_of_order");
        return;
    }
    uint64_t last_clear = 0;
    bool complete = true;
    for (unsigned i = 0; i < 3; ++i) {
        bool on = (blocked & (1u << i)) != 0;
        if (!s->onset[i]) {
            if (now - s->first > 40000) {
                reject(s, "missing_beam");
                return;
            }
            if (on)
                s->onset[i] = now;
        } else if (s->cleared[i]) {
            if (on) {
                reject(s, "second_drop");
                return;
            }
        } else if (now - s->onset[i] > 600000) {
            reject(s, "blocked");
            return;
        } else if (!on) {
            if (now - s->onset[i] < 20000) {
                reject(s, "short_drop");
                return;
            }
            s->cleared[i] = now;
        }
        if (!s->cleared[i])
            complete = false;
        if (s->cleared[i] > last_clear)
            last_clear = s->cleared[i];
    }
    if (s->cleared[0] && now - s->cleared[0] > 40000 && !complete) {
        reject(s, "late_corner");
        return;
    }
    if (complete && now - last_clear >= 6000) {
        for (unsigned i = 0; i < 3; ++i)
            if (last_clear - s->cleared[i] > 40000) {
                reject(s, "skew");
                return;
            }
        s->quiet_since = now;
        s->phase = QUIET;
    }
}

void observe(Scale *s, uint64_t now, bool permit, unsigned blocked, uint32_t sequence,
             int32_t raw) {
    if (s->phase == FAILED || s->phase == DONE)
        return;
    int64_t gain = magnitude(s->counts_per_g);
    if (gain < 1000 || gain > 2400) {
        reject(s, "calibration");
        return;
    }
    if (blocked && s->phase == BASELINE) {
        reject(s, "early_drop");
        return;
    }
    if (!permit || blocked > 7) {
        reject(s, "permit");
        return;
    }
    if (s->held && (now <= s->last || now - s->last > 2000)) {
        reject(s, "scan_gap");
        return;
    }
    if (!s->held) {
        s->start = now;
        s->held = true;
    }
    s->last = now;
    if (now - s->start > 5000000 && s->phase <= ARMED) {
        reject(s, "no_sheet");
        return;
    }
    if (now - (s->seen_sample ? s->sample_at : s->start) > 18000) {
        reject(s, "stale_adc");
        return;
    }
    if (sequence) {
        if (sequence != s->sequence + 1 ||
            (s->seen_sample && now - s->sample_at < 9000)) {
            reject(s, "conversion_order");
            return;
        }
        if (raw <= -8388608 || raw >= 8388607) {
            reject(s, "adc_rail");
            return;
        }
        s->repeats = s->seen_sample && raw == s->last_raw ? s->repeats + 1 : 1;
        if (s->repeats >= WINDOW) {
            reject(s, "frozen_adc");
            return;
        }
        s->last_raw = raw;
        s->sequence = sequence;
        s->sample_at = now;
        s->seen_sample = true;
        // The last pre-drop window ends strictly before the first obstruction.
        if (!(blocked && s->phase == ARMED))
            sample(s, now, raw);
    }
    if (s->phase == FAILED)
        return;
    transit(s, now, blocked);
    if (s->phase == FAILED)
        return;
    if (s->phase == PULSE && now - s->pulse_at >= 20000)
        s->phase = DWELL;
    if (s->cleared[0] && now - s->cleared[0] > 470000 && s->phase < DWELL) {
        reject(s, "deadline");
        return;
    }
    if (s->phase == DWELL && now - s->pulse_at >= 780000)
        s->phase = DONE;
}
