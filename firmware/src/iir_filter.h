/**
 * @file  iir_filter.h
 * @brief IIR biquad filter — Direct Form II Transposed, C99, no stdlib
 */

#ifndef IIR_FILTER_H
#define IIR_FILTER_H

#ifdef __cplusplus
extern "C" {
#endif

typedef struct {
    float b0, b1, b2;   /* feedforward coefficients */
    float a1, a2;       /* feedback coefficients (a0 = 1 normalized) */
    float w1, w2;       /* state variables */
} IIRFilter;

void  iir_init(IIRFilter *f, float b0, float b1, float b2, float a1, float a2);
void  iir_reset(IIRFilter *f);
float iir_update(IIRFilter *f, float sample);

#ifdef __cplusplus
}
#endif
#endif /* IIR_FILTER_H */
