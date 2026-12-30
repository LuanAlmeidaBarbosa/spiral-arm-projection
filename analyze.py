"""Measure how an imposed tilt changes angular brightness profiles in M51."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

SOURCE = Path(__file__).parent / "data/heic0506a.jpg"
SHA256 = "626f7d6ba30d186a87b834c089b449e3b77c8defce4fe85ab7edf2078e3633e2"
CENTER = (498, 430)  # x, y in the 1280 × 888 release image
RADII = range(60, 201, 10)
ANGLES = range(0, 61, 5)
THETA = np.deg2rad(np.arange(360))


def load_image(path: Path) -> np.ndarray:
    """Verify the release JPEG before using its fixed pixel coordinates."""
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError(
            "Unexpected image. Check the file and resolution against README.md."
        )
    with Image.open(path) as image:
        return np.asarray(image.convert("L"), dtype=float)


def compress(image: np.ndarray, angle: float, y0: int) -> np.ndarray:
    """Simulate a vertical squeeze on a pixel grid. Missing rows stay undefined."""
    if not 0 <= angle < 90:
        raise ValueError("Tilt must be in [0, 90) degrees.")
    rows = y0 + (np.arange(image.shape[0]) - y0) / np.cos(np.deg2rad(angle))
    # Linear interpolation along y only. No horizontal motion is imposed.
    return np.apply_along_axis(
        lambda column: np.interp(
            rows, np.arange(len(column)), column, left=np.nan, right=np.nan
        ),
        0,
        image,
    )


def profile(
    image: np.ndarray, center: tuple[int, int], radius: int, ratio: float = 1.0
) -> np.ndarray:
    """Sample five adjacent rings, starting at the right and moving clockwise."""
    if radius <= 2 or not 0 < ratio <= 1:
        raise ValueError("Expected radius > 2 and axis ratio in (0, 1].")
    r = radius + np.arange(-2, 3)[:, None]
    x = center[0] + r * np.cos(THETA)
    y = center[1] + ratio * r * np.sin(THETA)
    values = map_coordinates(image, [y, x], order=1, cval=np.nan)
    if not np.isfinite(values).all():
        raise ValueError("Ring extends outside the valid image.")
    return values.mean(axis=0)


def harmonics(values: np.ndarray) -> np.ndarray:
    """Return relative sinusoidal amplitudes for orders 1 through 6."""
    if values.sum() <= 0:
        raise ValueError("Mean brightness must be positive.")
    spectrum = np.fft.rfft(values)
    return 2 * np.abs(spectrum[1:7]) / values.sum()


def run(output: Path) -> None:
    """Export the full sweep as a table and a compact browser data set."""
    image = load_image(SOURCE)
    output.mkdir(parents=True, exist_ok=True)
    samples = {}
    with (output / "amplitudes.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(
            ["tilt_deg", "radius_px", "path", *[f"A{i}" for i in range(1, 7)]]
        )
        for angle in ANGLES:
            view = compress(image, angle, CENTER[1])
            for radius in RADII:
                sample = {}
                for name, ratio in (
                    ("circle", 1.0),
                    ("ellipse", np.cos(np.deg2rad(angle))),
                ):
                    values = profile(view, CENTER, radius, ratio)
                    amplitudes = harmonics(values).round(6).tolist()
                    writer.writerow([angle, radius, name, *amplitudes])
                    sample[name] = {"a": amplitudes, "y": values.round(1).tolist()}
                samples[f"{angle}-{radius}"] = sample
    payload = {
        "center": CENTER,
        "radii": list(RADII),
        "angles": list(ANGLES),
        "samples": samples,
    }
    (output / "profiles.json").write_text(
        json.dumps(payload, separators=(",", ":")) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("results"))
    run(parser.parse_args().output)
