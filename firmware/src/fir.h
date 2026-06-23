/**
 * @file  fir.h
 * @brief FIR filter — bare-metal C99, circular buffer, no malloc
 */
#ifndef FIR_H
#define FIR_H

#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

#define FIR_MAX_TAPS 128

typedef struct {
    float       coeffs[FIR_MAX_TAPS];
    float       buffer[FIR_MAX_TAPS];
    uint16_t    num_taps;
    uint16_t    index;
} FIRFilter;

void  fir_init   (FIRFilter *f, const float *coeffs, uint16_t num_taps);
void  fir_reset  (FIRFilter *f);
float fir_update (FIRFilter *f, float sample);

#ifdef __cplusplus
}
#endif
#endif /* FIR_H */
