# Spiral arms under projection

**How much can a change in viewing geometry alter the apparent strength of a two-armed pattern?** I applied a known vertical compression to a Hubble image of the Whirlpool Galaxy (M51) and measured the brightness around its nucleus along two paths.

[Explore the interactive figure](https://luanalmeidabarbosa.com/spiral-arms/) · [Methods](METHODS.md) · [All measurements](results/amplitudes.csv)

![The Whirlpool Galaxy and its smaller companion in the Hubble release image](data/heic0506a.jpg)

Image credit: NASA, ESA, S. Beckwith (STScI), and The Hubble Heritage Team (STScI/AURA). [ESA/Hubble heic0506a](https://esahubble.org/images/heic0506a/) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The file above is unchanged. The demo compresses the image and overlays sampling paths.

## What changed?

At a radius of 160 pixels, the second harmonic almost vanished along a circle at 45°. At 60° it exceeded the original value. A path that follows the imposed compression tracked the original signal much more closely.

| Added tilt | Circular path, A₂ | Matched ellipse, A₂ |
| ---: | ---: | ---: |
| 0° | 0.188473 | 0.188473 |
| 45° | 0.003752 | 0.189222 |
| 60° | 0.292232 | 0.187051 |

A₂ measures the relative amplitude of a brightness pattern that repeats twice per turn. A circle in the compressed view crosses different radii in the source. Those radii can have different brightness levels and spiral phases. Even a smooth disk with no arms can produce a strong second harmonic under compression, as the [radial gradient test](tests/test_analysis.py) demonstrates.

Across 180 nonzero tilt–radius combinations, the median absolute difference in A₂ from the original ring at the same radius was **0.026623** for circles and **0.0002845** for matched ellipses. These are repeated measurements of one image. The ellipse uses the known transformation, so this is a geometry check with interpolation error. It does not estimate M51’s intrinsic inclination, count its arms, or establish how well a method generalizes to other galaxies.

## Reproduce the experiment

Use Python 3.11 and the pinned CPU dependencies. The repository includes the [1280 × 888 JPEG](https://cdn.esahubble.org/archives/images/screen/heic0506a.jpg). No network access is needed after installation.

```sh
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python analyze.py --output reproduced
diff -u results/amplitudes.csv reproduced/amplitudes.csv
python summarize.py reproduced/amplitudes.csv
```

The default output directory is `results/`. The CSV stores amplitudes for orders 1–6. The interactive figure reads [profiles.json](results/profiles.json), which pairs the amplitudes with the 360 brightness samples for each path. To change the grid, edit `ANGLES` and `RADII` in [analyze.py](analyze.py). A ring touching undefined pixels raises an error. A different source requires a new checksum, center and valid sampling region.

This independent project uses public data. See [NASA’s description of M51](https://science.nasa.gov/asset/hubble/out-of-this-whirl-the-whirlpool-galaxy-m51-and-companion-galaxy/) for astronomical context.
