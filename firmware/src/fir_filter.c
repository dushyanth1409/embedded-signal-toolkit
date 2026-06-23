/**
 * @file  fir_filter.c
 * @brief FIR filter using circular buffer — O(N) per sample
 */

#include "fir_filter.h"
#include <string.h>

void fir_init(FIRFilter *f, const float *coeffs, unsigned num_taps)
{
    f->num_taps = (num_taps > FIR_MAX_TAPS) ? FIR_MAX_TAPS : num_taps;
    memcpy(f->coeffs, coeffs, f->num_taps * sizeof(float));
    fir_reset(f);
}

void fir_reset(FIRFilter *f)
{
    memset(f->buf, 0, sizeof(f->buf));
    f->idx = 0;
}

float fir_update(FIRFilter *f, float sample)
{
    f->buf[f->idx] = sample;
    f->idx = (f->idx + 1) % f->num_taps;

    float acc = 0.0f;
    unsigned i, j = f->idx;
    for (i = 0; i < f->num_taps; i++) {
        j = (j == 0) ? (f->num_taps - 1) : (j - 1);
        acc += f->coeffs[i] * f->buf[j];
    }
    return acc;
}
