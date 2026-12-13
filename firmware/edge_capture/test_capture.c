#include "report.h"
#include <assert.h>

// Eight fault injections and a clean passage across the 32-bit timer boundary.
static Capture trace(unsigned mode) {
    Capture c = {0};
    uint32_t origin = UINT32_MAX - 900000;
    for (uint32_t t = 0; t <= WINDOW_US; t += PERIOD_US) {
        uint32_t clock = origin + t;
        unsigned level = (t >= 999400) | ((t >= 1000800) << 1) |
                         ((t >= 1000000) << 2) | ((t >= 1000000) << 3);
        if (mode == 1 && t == 0) level |= 1;
        if (mode == 2 && t == 1500000) level &= ~2u;
        if (mode == 3) level &= ~4u;
        if (mode == 4 && t == 2000000) break;
        if (mode == 5 && t >= 300000 && t < 300060) continue;
        if (mode == 6 && t >= 10000) level |= 8;
        if (mode == 7 && t == 900000) clock -= 25;
        if (mode == 8 && t == 1000000) level |= 16;
        sample(&c, clock-origin, clock-origin+1, level);
    }
    finish(&c);
    return c;
}

int main(void) {
    Capture c=trace(0);
    assert(!c.fault && c.samples==150001 && c.worst==21);
    assert(c.first[0]==999380 && c.last[0]==999401);
    assert(c.first[2]==999980 && c.last[2]==1000001);
    emit(&c,1);
    const unsigned flags[]={0,START,REVERSAL,INCOMPLETE,INCOMPLETE,TIMING,SHORT_DWELL,TIMING,TIMING};
    for (unsigned i=1; i<9; ++i) assert(trace(i).fault & flags[i]);
}
