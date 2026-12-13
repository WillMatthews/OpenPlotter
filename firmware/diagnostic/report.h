#ifndef OPENPLOTTER_REPORT_H
#define OPENPLOTTER_REPORT_H
#include "diagnostic.h"

#define BIT(n) (1u << (n))
#define DIRECT (BIT(10)|BIT(13)|BIT(14)|BIT(15)|BIT(16)|BIT(17)|BIT(18)|BIT(19)|BIT(22)|BIT(27)|BIT(28))

typedef struct {
    Diagnostic diag;
    uint64_t stamp;
    uint32_t gpio, changed, dropped, bus_hz;
    uint16_t adc, contacts_changed;
} Snapshot;
void report(const Snapshot *r, uint64_t sent_at);
#endif
