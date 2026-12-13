#include "diagnostic.h"
#include <string.h>

const char *fault_name(unsigned flag) {
    switch (flag) {
        case IO_ERROR: return "bus";
        case SHORT_IO: return "short";
        case DEADLINE: return "deadline";
        case BAD_MASK: return "mux";
        case EXP_CONFIG: return "expander_config";
        case STALE: return "stale";
        case MAGNET: return "magnet";
        case JUMP: return "jump";
        case STOP_OPEN: return "stop_open";
        case CONFLICT: return "switch_conflict";
        case INVALID_RAW: return "angle_format";
        case CLOCK_ERROR: return "clock";
        default: return "unknown";
    }
}

typedef struct {
    Diagnostic *d;
    const Bus *bus;
    uint64_t deadline, now;
} Scan;

static bool halt(Scan *s, unsigned code) {
    s->d->fault |= code;
    s->d->halted = true;
    return false;
}

static bool transfer(Scan *s, uint8_t addr, bool read, uint8_t *bytes,
                     int count, bool nostop) {
    Diagnostic *d = s->d;
    d->address = addr;
    d->stage++;
    if (s->now >= s->deadline)
        return halt(s, DEADLINE);
    d->returned = s->bus->transfer(s->bus->ctx, addr, read, bytes, count,
                                    nostop, s->deadline);
    uint64_t end = s->bus->now(s->bus->ctx);
    if (end <= s->now)
        return halt(s, CLOCK_ERROR);
    s->now = end;
    if (end > s->deadline || d->returned == -2)
        return halt(s, DEADLINE);
    if (d->returned < 0)
        return halt(s, IO_ERROR);
    return d->returned == count || halt(s, SHORT_IO);
}

static bool select_mask(Scan *s, uint8_t mask) {
    s->d->expected = mask;
    s->d->received = 0xff;
    return transfer(s, MUX, false, &mask, 1, false) &&
           transfer(s, MUX, true, &s->d->received, 1, false) &&
           (s->d->received == mask || halt(s, BAD_MASK));
}

static bool registers(Scan *s, uint8_t addr, uint8_t reg, uint8_t *data, int len) {
    return transfer(s, addr, false, &reg, 1, true) &&
           transfer(s, addr, true, data, len, false);
}

// Only pointers are sent to the TCA9535. Never repair a bad direction or
// polarity by writing a register. Check while idle before starting the cadence.
static bool check_bus(Scan *s) {
    uint8_t buf[2];
    if (!s->d->contacts_only && !select_mask(s, 0))
        return false;
    if (!registers(s, CONTACTS, 6, buf, 2))
        return false;
    if (buf[0] != 255 || buf[1] != 255)
        return halt(s, EXP_CONFIG);
    if (!registers(s, CONTACTS, 4, buf, 2))
        return false;
    if (buf[0] || buf[1])
        return halt(s, EXP_CONFIG);
    return true;
}

static uint32_t bounded(uint64_t value) {
    return value > UINT32_MAX ? UINT32_MAX : (uint32_t)value;
}

static void interval(Diagnostic *d, uint64_t last, uint64_t now) {
    if (!last)
        return;
    uint32_t gap = bounded(now - last);
    if (gap > d->max_gap_us)
        d->max_gap_us = gap;
    if (now <= last || gap > (d->period_us == FAST_US ? 2000u : 12000u))
        d->fault |= STALE;
}

static bool read_frame(Scan *s) {
    Diagnostic *d = s->d;
    uint16_t raw[AXES] = {0};
    int delta[AXES] = {0};
    uint8_t buf[3];
    if (!d->contacts_only) {
        for (unsigned i = 0; i < AXES; ++i) {
            if (!select_mask(s, (uint8_t)(1u << i)) ||
                !registers(s, ANGLE, 0x0b, buf, 3))
                return false;
            interval(d, d->sample_at[i], s->now);
            d->sample_at[i] = s->now;
            d->status[i] = buf[0];
            raw[i] = (uint16_t)((buf[1] << 8) | buf[2]);
            int change = (int)raw[i] - d->angle[i];
            if (change > 2047) change -= 4096;
            if (change < -2048) change += 4096;
            int limit = d->period_us == FAST_US ? 8 : 48;
            unsigned errors = 0;
            if ((buf[0] & 0x38) != 0x20)
                errors |= MAGNET;
            if (buf[1] > 15)
                errors |= INVALID_RAW;
            if (!errors && d->tracking && (change > limit || change < -limit))
                errors |= JUMP;
            if (errors) {
                d->axis_errors |= 1u << i;
                d->fault |= errors;
            }
            delta[i] = change;
        }
        if (!select_mask(s, 0))
            return false;
    }
    if (!registers(s, CONTACTS, 0, buf, 2))
        return false;
    interval(d, d->contact_at, s->now);
    d->contact_at = s->now;
    // Pocket wiring. Ignore reserved P1.6/P1.7 (pulled high on Transport A2).
    d->contacts = (uint16_t)~(buf[0] | (buf[1] << 8)) & 0x3fff;
    if (!(d->contacts & 0x80))
        d->fault |= STOP_OPEN;
    if ((d->contacts & (d->contacts >> 1)) & 0x140a)
        d->fault |= CONFLICT; // both ends of relay/exit lift or either grit arm
    d->fresh = true;
    memcpy(d->angle, raw, sizeof(raw));
    bool valid = !d->contacts_only && !d->axis_errors && !(d->fault & STALE);
    if (valid && !d->tracking)
        d->epochs++;
    for (unsigned i = 0; i < AXES; ++i)
        d->counts[i] = valid && d->tracking ? d->counts[i] + delta[i] : 0;
    d->tracking = valid;
    return true;
}

void acquire(Diagnostic *d, const Bus *bus, uint64_t due) {
    if (d->halted)
        return;
    uint64_t start = bus->now(bus->ctx);
    Scan s = {d, bus, due + d->period_us, start};
    d->scans++;
    d->stage = d->axis_errors = 0;
    d->fault = 0;
    d->fresh = false;
    d->late_us = start > due ? bounded(start - due) : 0;
    if (start < due || start < d->finished)
        halt(&s, CLOCK_ERROR);
    else if (!d->checked)
        d->checked = check_bus(&s);
    else
        read_frame(&s);
    if (d->halted) {
        d->tracking = false;
        memset(d->counts, 0, sizeof(d->counts));
    }
    d->started = start;
    d->finished = s.now;
    d->scan_us = bounded(s.now - start);
    if (d->scan_us > d->max_scan_us)
        d->max_scan_us = d->scan_us;
    d->sticky |= d->fault;
    d->ever_axes |= d->axis_errors;
    if (d->fault)
        d->bad_scans++;
}

uint64_t next_slot(Diagnostic *d, uint64_t due, uint64_t end) {
    // Never catch up in a burst after an overrun. On an exact boundary
    // the next slot is still usable. Per-sensor intervals are checked too.
    uint64_t next = due + d->period_us;
    if (next < end) {
        uint64_t missed = (end - next - 1) / d->period_us + 1;
        d->missed = bounded(missed + d->missed);
        next += missed * d->period_us;
    }
    return next;
}
