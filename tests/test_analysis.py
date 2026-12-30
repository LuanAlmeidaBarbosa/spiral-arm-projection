"""Analytical controls for the geometry and a regression check on the release image."""

import unittest

import numpy as np

from analyze import CENTER, SOURCE, THETA, compress, harmonics, load_image, profile


class AngularAnalysis(unittest.TestCase):
    def test_sinusoidal_amplitude_is_invariant_to_phase_and_gain(self):
        for m in range(1, 7):
            signal = 75 * (1 + 0.32 * np.sin(m * THETA + 0.64))
            expected = np.zeros(6)
            expected[m - 1] = 0.32
            np.testing.assert_allclose(harmonics(signal), expected, atol=1e-12)

    def test_zero_contrast(self):
        np.testing.assert_allclose(harmonics(np.ones(360)), 0)
        with self.assertRaises(ValueError):
            harmonics(np.zeros(360))

    def test_tilted_radial_gradient_can_mimic_two_arms(self):
        y, x = np.mgrid[-100:101, -100:101]
        view = compress(170 - np.hypot(x, y), 60, 100)
        circle = profile(view, (100, 100), 40)
        ellipse = profile(view, (100, 100), 40, 0.5)
        self.assertGreater(harmonics(circle)[1], 0.1)
        self.assertLess(harmonics(ellipse)[1], 0.001)

    def test_missing_pixels_are_rejected(self):
        view = compress(np.ones((81, 81)), 60, 40)
        with self.assertRaises(ValueError):
            profile(view, (40, 40), 30)
        with self.assertRaises(ValueError):
            compress(view, 90, 40)

    def test_m51_reference_case(self):
        source = load_image(SOURCE)
        view = compress(source, 45, CENTER[1])
        for image, ratio, expected in (
            (source, 1, 0.188473),
            (view, 1, 0.003752),
            (view, np.sqrt(0.5), 0.189222),
        ):
            self.assertAlmostEqual(
                harmonics(profile(image, CENTER, 160, ratio))[1], expected, places=6
            )
