#include "report.h"
#include <stdio.h>

static void faults(unsigned flags) {
    const char *separator = "";
    printf("[");
    for (unsigned bit = 1; bit <= CLOCK_ERROR; bit <<= 1) {
        if (flags & bit) {
            printf("%s\"%s\"", separator, fault_name(bit));
            separator = ",";
        }
    }
    printf("]");
}

void report(const Snapshot *r, uint64_t sent_at) {
    const Diagnostic *d = &r->diag;
    printf("{\"us\":%llu,\"age_us\":%llu,\"hz\":%u,\"period_us\":%u,"
           "\"gpio\":%u,\"changed\":%u,\"adc\":%u,\"dropped\":%u,"
           "\"scans\":%u,\"bad\":%u,\"scan_us\":%u,\"max_us\":%u,"
           "\"max_gap_us\":%u,\"late_us\":%u,\"fault\":",
           (unsigned long long)r->stamp, (unsigned long long)(sent_at - r->stamp),
           (unsigned)r->bus_hz, (unsigned)d->period_us, (unsigned)r->gpio,
           (unsigned)r->changed, r->adc, (unsigned)r->dropped, (unsigned)d->scans,
           (unsigned)d->bad_scans, (unsigned)d->scan_us, (unsigned)d->max_scan_us,
           (unsigned)d->max_gap_us, (unsigned)d->late_us);
    faults(d->fault);
    printf(",\"start_us\":%llu,\"missed\":%u", (unsigned long long)d->started,
           (unsigned)d->missed);
    printf(",\"ever\":");
    faults(d->sticky);
    printf(",\"axes_bad\":%u,\"ever_axes\":%u,\"epoch\":%u,"
           "\"halted\":%s,\"contacts_only\":%s",
           d->axis_errors, d->ever_axes, (unsigned)d->epochs,
           d->halted ? "true" : "false", d->contacts_only ? "true" : "false");
    if (d->halted) {
        printf(",\"stage\":%u,\"addr\":%u,\"rc\":%d,\"mask\":%u,\"echo\":%u",
               d->stage, d->address, d->returned, d->expected, d->received);
    }
    printf(",\"frame\":");
    if (d->fresh) {
        printf("{\"contacts\":%u,\"contacts_changed\":%u,\"contacts_us\":%u",
               d->contacts, r->contacts_changed, (unsigned)(d->contact_at - d->started));
        if (!d->contacts_only) {
            printf(",\"heads\":[");
            for (unsigned i = 0; i < AXES; ++i)
                printf("%s[%u,%u,%u]", i ? "," : "", d->status[i], d->angle[i],
                       (unsigned)(d->sample_at[i] - d->started));
            printf("],\"counts\":");
            if (d->tracking)
                printf("[%lld,%lld,%lld,%lld]", (long long)d->counts[0],
                       (long long)d->counts[1], (long long)d->counts[2],
                       (long long)d->counts[3]);
            else
                printf("null");
        }
        printf("}");
    } else {
        printf("null");
    }
    printf("}\n");
}
