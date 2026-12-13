#ifndef OPENPLOTTER_CAPTURE_REPORT_H
#define OPENPLOTTER_CAPTURE_REPORT_H
#include "capture.h"
#include <stdio.h>

static void emit(const Capture *c, unsigned sequence) {
    printf("{\"format\":\"edges1\",\"trial\":%u,\"samples\":%u,\"end_us\":%u,"
           "\"max_gap_us\":%u,\"fault\":%u,\"intervals_us\":[", sequence,
           (unsigned)c->samples, (unsigned)c->end, (unsigned)c->worst, (unsigned)c->fault);
    for (unsigned i = 0; i < CHANNELS; ++i)
        printf("%s[%u,%u]", i ? "," : "", (unsigned)c->first[i], (unsigned)c->last[i]);
    puts("]}");
}
#endif
