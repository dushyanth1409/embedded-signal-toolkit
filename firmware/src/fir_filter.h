/**
 * @file  fir_filter.h
 * @brief FIR filter — bare-metal C99, no stdlib, no dynamic allocation
 *
 * Coefficients are pre-computed in Python (see python/filters/fir.py)
 * and exported via FIRFilter.export_coeffs_c().
 */

#ifndef FIR_FILTER_H
#define FIR_FILTER_H

#ifdef __cplusplus
extern "C" {
#endif

#define FIR_MAX_TAPS 128

typedef struct {
    float       coeffs[FIR_MAX_TAPS];
    float       buf[FIR_MAX_TAPS];
    unsigned    num_taps;
    unsigned    idx;        /* circular buffer index */
} FIRFilter;

void  fir_init(FIRFilter *f, const float *coeffs, unsigned num_taps);
void  fir_reset(FIRFilter *f);
float fir_update(FIRFilter *f, float sample);

#ifdef __cplusplus
}
#endif
#endif /* FIR_FILTER_H */
