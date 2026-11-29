/* SPDX-License-Identifier: GPL-2.0-or-later
 * Model-Author: Codex
 */

#include "lrt_native.h"

#include <math.h>

int lrt_segment_lengths(const float *start, const float *end, size_t count, double *out)
{
    if (count > SIZE_MAX / (3 * sizeof(*start)) || count > SIZE_MAX / sizeof(*out)
        || (count != 0 && (start == NULL || end == NULL || out == NULL))) {
        return LRT_NATIVE_EINVAL;
    }

    for (size_t i = 0; i < count; ++i) {
        const size_t base = 3 * i;
        const double dx = (double)end[base] - start[base];
        const double dy = (double)end[base + 1] - start[base + 1];
        const double dz = (double)end[base + 2] - start[base + 2];

        if (!isfinite(dx) || !isfinite(dy) || !isfinite(dz)) {
            return LRT_NATIVE_EINVAL;
        }
        out[i] = sqrt((dx * dx + dy * dy) + dz * dz);
    }
    return LRT_NATIVE_OK;
}
