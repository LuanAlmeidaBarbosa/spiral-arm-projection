# Measuring angular structure in a projected image

## Input and coordinate system

The starting plane is the [ESA/Hubble release image](https://esahubble.org/images/heic0506a/), including its existing viewing angle, color mapping, dust lanes and companion. The bundled screen JPEG has SHA-256 `626f7d6ba30d186a87b834c089b449e3b77c8defce4fe85ab7edf2078e3633e2`. Pillow converts it to 8-bit grayscale (mode L). Values represent display brightness, with no sky subtraction or photometric calibration.

The origin is the top-left pixel center. I fixed the center at (498, 430), the brightest pixel in the first 775 columns after Gaussian smoothing (σ = 10 px, SciPy, float64 grayscale). The search region isolates the main galaxy. The center stays fixed throughout.

## Projection and sampling

For each added tilt i from 0° through 60° in 5° steps, let q = cos(i). Each output row y samples the source at y₀ + (y − y₀)/q by linear interpolation. Columns stay fixed. Missing rows remain undefined. This operation models the projected shape of a flat image. It omits disk thickness, extinction changes, and line-of-sight integration.

For each radius r from 60 to 200 px in 10 px steps, sample 360 angles clockwise from the positive horizontal axis. At each angle θ, average the bilinearly interpolated brightness over five source radius parameters s = r − 2 through r + 2:

- Circle: (x₀ + s cos θ, y₀ + s sin θ).
- Matched ellipse: (x₀ + s cos θ, y₀ + q s sin θ).

The ellipse uses the source angle as its parameter. Equal angle steps do not correspond to equal arc lengths. Resampling the compressed raster leaves a small residual even with the exact projection factor.

## Harmonics and comparison

For positive mean brightness and orders m = 1 through 6, compute

```text
A_m = 2 |Σ_j I_j exp(−2πimj/360)| / Σ_j I_j
```

This convention returns a for a signal of the form 1 + a cos(mθ), with 0 ≤ a ≤ 1. It is twice the normalized Fourier modulus in [Elmegreen et al. (2011), Eq. 4](https://doi.org/10.1088/0004-637X/737/1/32). A₂ is dimensionless. It discards phase and cannot distinguish arms from a bar or an elliptical brightness gradient.

For each path and radius, subtract the zero-tilt circular A₂, take the absolute value, and report the median across the 12 nonzero tilts and 15 radii. The CSV rounds amplitudes to six decimal places. The browser profiles round brightness to one decimal place after the transform. The 160 px example was selected after exploring the grid to illustrate cancellation. All 390 path measurements are included.

The sweep is deterministic. There is no training, random seed, train/test split, masking, or exclusion within the grid. The synthetic tests check the implementation. Only the release image contributes to the reported measurements.
