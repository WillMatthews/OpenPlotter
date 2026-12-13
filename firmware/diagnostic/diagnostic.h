#ifndef OPENPLOTTER_DIAGNOSTIC_H
#define OPENPLOTTER_DIAGNOSTIC_H

#include <stdbool.h>
#include <stdint.h>

enum { AXES = 4, CONTACTS = 0x20, ANGLE = 0x36, MUX = 0x70 };
enum { STATIC_US = 10000, FAST_US = 1800 };
enum fault {
    IO_ERROR = 1, SHORT_IO = 2, DEADLINE = 4, BAD_MASK = 8,
    EXP_CONFIG = 16, STALE = 32, MAGNET = 64, JUMP = 128,
    STOP_OPEN = 256, CONFLICT = 512, INVALID_RAW = 1024, CLOCK_ERROR = 2048
};

typedef struct {
    void *ctx;
    uint64_t (*now)(void *);
    // Return bytes transferred, -2 on timeout, other negative on bus failure.
    int (*transfer)(void *, uint8_t addr, bool read, uint8_t *data,
                    int length, bool nostop, uint64_t deadline);
} Bus;

typedef struct {
    uint32_t period_us;
    bool contacts_only;
    bool checked, halted, fresh, tracking;
    uint8_t stage, address, expected, received, axis_errors, ever_axes;
    int returned;
    uint16_t fault, sticky, contacts;
    uint32_t scans, bad_scans, epochs, scan_us, max_scan_us, max_gap_us, late_us, missed;
    uint64_t started, finished, contact_at, sample_at[AXES];
    uint8_t status[AXES];
    uint16_t angle[AXES];
    int64_t counts[AXES];
} Diagnostic;

// Start with a zeroed Diagnostic and set period_us and contacts_only.
// The caller controls the absolute start schedule. No retries after a bus fault.
void acquire(Diagnostic *d, const Bus *bus, uint64_t due);
uint64_t next_slot(Diagnostic *d, uint64_t due, uint64_t end);
const char *fault_name(unsigned flag);
#endif
