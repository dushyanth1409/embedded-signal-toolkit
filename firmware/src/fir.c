/**
 * @file  fir.c
 * @brief FIR filter — circular buffer convolution
 */

#include "fir.h"
#include <string.h>

void fir_init(FIRFilter *f, const float *coeffs, uint16_t num_taps)
{
    f->num_taps = (num_taps > FIR_MAX_TAPS) ? FIR_MAX_TAPS : num_taps;
    f->index    = 0;
    memcpy(f->coeffs, coeffs, f->num_taps * sizeof(float));
    memset(f->buffer, 0,      f->num_taps * sizeof(float));
}

void fir_reset(FIRFilter *f)
{
    f->index = 0;
    memset(f->buffer, 0, f->num_taps * sizeof(float));
}

float fir_update(FIRFilter *f, float sample)
{
    f->buffer[f->index] = sample;
    f->index = (f->index + 1) % f->num_taps;

    float acc = 0.0f;
    uint16_t i, j = f->index;
    for (i = 0; i < f->num_taps; i++) {
        j = (j == 0) ? f->num_taps - 1 : j - 1;
        acc += f->coeffs[i] * f->buffer[j];
    }
    return acc;
}
