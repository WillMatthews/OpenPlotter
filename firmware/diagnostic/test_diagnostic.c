// Host tests. No SDK, USB or hardware libraries.
#include "report.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>

typedef struct {
    uint64_t now, deadline;
    unsigned call, clocks, mask, previous_addr, reg, corrupt_read, inject;
    unsigned expected_axis;
    int error;
    uint32_t delay;
    bool fast, contacts_only, busy, check, rollback, expired;
    uint8_t status[AXES], polarity, direction;
    uint16_t angle[AXES], contacts;
} Mock;

static uint64_t now(void *ctx) {
    return ((Mock *)ctx)->now;
}

static int transaction(void *ctx, uint8_t addr, bool read, uint8_t *data,
                       int len, bool nostop, uint64_t deadline) {
    Mock *m = ctx;
    assert(deadline == m->deadline && deadline > m->now);
    ++m->call;
    unsigned clocks = 9 * (1 + len);
    m->clocks += clocks;
    m->now += (m->fast ? (5 * clocks + 1) / 2 : 10 * clocks) + 12;
    if (m->call == m->inject) {
        if (m->rollback)
            m->now -= 500;
        else if (m->expired)
            m->now = deadline + 1;
        else if (m->delay)
            m->now += m->delay;
        else
            return m->error;
    }
    if (m->busy)
        assert(addr == m->previous_addr && read);
    if (addr == MUX) {
        assert(!m->contacts_only && !nostop && len == 1);
        if (!read) {
            unsigned expected = m->check || m->expected_axis == AXES ?
                0 : (1u << m->expected_axis);
            assert(data[0] == expected);
            m->mask = data[0];
        } else {
            data[0] = m->mask ^ (m->corrupt_read == m->call ? 0x80 : 0);
        }
    } else if (!read) {
        assert(nostop && len == 1);
        m->reg = data[0];
        assert(addr == ANGLE || addr == CONTACTS);
    } else {
        assert(m->busy && !nostop);
        if (addr == ANGLE) {
            assert(!m->check && !m->contacts_only && m->reg == 11 && len == 3);
            unsigned i = m->expected_axis++;
            assert(i < AXES && m->mask == 1u << i);
            data[0] = m->status[i];
            data[1] = m->angle[i] >> 8;
            data[2] = m->angle[i] & 255;
        } else {
            assert(addr == CONTACTS && !m->mask && len == 2);
            if (m->check) {
                assert(m->reg == (m->call == (m->contacts_only ? 2u : 4u) ? 6 : 4));
                memset(data, m->reg == 6 ? m->direction : m->polarity, 2);
            } else {
                assert(!m->reg && (m->contacts_only || m->expected_axis == AXES));
                data[0] = ~m->contacts;
                data[1] = ~(m->contacts >> 8);
            }
        }
    }
    m->previous_addr = addr;
    m->busy = nostop;
    return len;
}

static Mock initial(void) {
    return (Mock){.direction = 255, .status = {32, 32, 32, 32}, .contacts = 0x80};
}

static void run(Diagnostic *d, Mock *m, uint64_t when) {
    m->now = when;
    m->deadline = when + d->period_us;
    m->check = !d->checked;
    m->expected_axis = m->call = m->clocks = 0;
    m->fast = d->period_us == FAST_US;
    m->contacts_only = d->contacts_only;
    const Bus bus = {m, now, transaction};
    acquire(d, &bus, when);
    if (!d->halted) {
        assert(!m->busy && m->mask == 0);
        if (!m->check && !d->contacts_only)
            assert(m->call == 20 && m->clocks == 441);
    }
}

static void print_test(const Diagnostic *d) {
    Snapshot s = {.stamp=d->started, .diag=*d, .bus_hz=400000};
    report(&s, s.stamp + 1200);
}

static void wrap_test(void) {
    Diagnostic d = {.period_us=FAST_US};
    Mock m = initial();
    uint64_t t = UINT32_MAX - 500;
    run(&d, &m, t);
    assert(d.checked && !d.fresh && !d.fault && m.call == 6);
    // Exercise both wrap directions across the 32-bit microsecond boundary.
    for (int i = 0; i <= 100000; ++i) {
        for (int j = 0; j < AXES; ++j)
            m.angle[j] = (uint16_t)((j % 2 ? -1 : 1) * (j + 1) * i) & 4095;
        run(&d, &m, t += FAST_US);
        assert(d.fresh && d.tracking && !d.fault && d.epochs == 1);
        for (int j = 0; j < AXES; ++j)
            assert(d.counts[j] == (j % 2 ? -1 : 1) * (j + 1) * i);
    }
    assert(d.max_gap_us == FAST_US && d.max_scan_us < FAST_US);
    print_test(&d);
    m.angle[3] = (m.angle[3] + 9) & 4095;
    run(&d, &m, t += FAST_US);
    assert(d.fault == JUMP && !d.tracking && d.axis_errors == 8);
    print_test(&d);
    run(&d, &m, t += FAST_US);
    assert(d.tracking && d.epochs == 2 && !d.counts[3] && d.sticky == JUMP);
    run(&d, &m, t += 2001);
    assert(d.fault == STALE && !d.tracking && d.max_gap_us == 2001);
    run(&d, &m, t += FAST_US);
    assert(!d.fault && d.epochs == 3);
    m.inject = 4;
    m.delay = 201;
    run(&d, &m, t += FAST_US);
    assert(d.fault == STALE && !d.tracking && !d.halted);
}

static void bus_test(void) {
    for (unsigned check = 0; check < 2; ++check) {
        for (unsigned i = 1; i <= (check ? 6u : 20u); ++i) {
            for (int err = -2; err <= 0; ++err) {
                Diagnostic d = {.period_us=FAST_US};
                Mock m = initial();
                if (!check) {
                    run(&d, &m, 0);
                    run(&d, &m, 1800);
                    assert(d.fresh && d.tracking);
                }
                m.inject = i;
                m.error = err;
                run(&d, &m, 3600);
                assert(d.fault == (err == -2 ? DEADLINE : err ? IO_ERROR : SHORT_IO));
                assert(!d.fresh && d.halted && !d.tracking && d.stage == i);
                run(&d, &m, 5400);
                assert(!m.call && d.halted);
                if (i == 20 && err == -1)
                    print_test(&d);
            }
        }
    }
    for (unsigned i = 2; i <= 18; i += 4) {
        Diagnostic d = {.period_us=STATIC_US};
        Mock m = initial();
        run(&d, &m, 0);
        m.corrupt_read = i;
        run(&d, &m, STATIC_US);
        assert(d.halted && d.fault == BAD_MASK && d.stage == i);
    }
    for (unsigned i = 0; i < 4; ++i) {
        Diagnostic d = {.period_us=FAST_US};
        Mock m = initial();
        if (i == 0) m.polarity = 1;
        if (i == 1) m.direction = 254;
        if (i == 2) m.rollback = true;
        if (i == 3) m.expired = true;
        m.inject = i < 2 ? 0 : 2;
        run(&d, &m, 1000);
        assert(d.halted && !d.fresh);
        assert(d.fault == (i < 2 ? EXP_CONFIG : i == 2 ? CLOCK_ERROR : DEADLINE));
    }
}

static void sensors_test(void) {
    Diagnostic d = {.period_us=STATIC_US};
    Mock m = initial();
    run(&d, &m, 0);
    m.status[0] = 0;
    m.status[1] = 0x30;
    m.status[2] = 0x28;
    m.angle[3] = 4096;
    run(&d, &m, STATIC_US);
    assert(d.fault == (MAGNET | INVALID_RAW) && d.axis_errors == 15);
    assert(d.fresh && !d.tracking && !d.halted && d.scan_us > 2000);
    m = initial();
    m.contacts = 0xc360; // ignored bits plus both cam locks, fitted and stack clear, stop open
    run(&d, &m, STATIC_US * 2);
    assert(d.fault == STOP_OPEN && d.contacts == 0x360 && d.ever_axes == 15);
    m.contacts = 0x80;
    run(&d, &m, STATIC_US * 3);
    assert(!d.fault && d.bad_scans == 2 && d.tracking);
    for (unsigned i = 0; i < 14; ++i) {
        m.contacts = 0x80 | (3 << i);
        run(&d, &m, STATIC_US * (4 + i));
        bool conflict = i == 1 || i == 3 || i == 10 || i == 12;
        assert(d.fault == (conflict ? CONFLICT : 0));
    }
    d = (Diagnostic){.period_us=STATIC_US, .contacts_only=true};
    m = initial();
    run(&d, &m, 0);
    assert(m.call == 4);
    run(&d, &m, STATIC_US);
    assert(m.call == 2 && !d.fault && !d.tracking && d.fresh);
    print_test(&d);
}

int main(void) {
    Diagnostic d = {.period_us = FAST_US};
    assert(next_slot(&d, 1000, 2799) == 2800 && !d.missed);
    assert(next_slot(&d, 1000, 2800) == 2800 && !d.missed);
    assert(next_slot(&d, 1000, 2801) == 4600 && d.missed == 1);
    assert(next_slot(&d, 1000, 6400) == 6400 && d.missed == 3);
    wrap_test();
    bus_test();
    sensors_test();
    return 0;
}
