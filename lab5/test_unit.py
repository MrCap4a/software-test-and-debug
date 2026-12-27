import math
import unittest

from app import Trajectory


class TestTrajectory(unittest.TestCase):
    def test_initial_height_is_zero(self):
        self.assertEqual(Trajectory(20).height(0), 0)

    def test_height_after_two_seconds(self):
        self.assertAlmostEqual(Trajectory(20).height(2), 20.38, places=2)

    def test_duration(self):
        self.assertAlmostEqual(Trajectory(20).duration(), 40 / 9.81, places=7)

    def test_height_after_landing_is_zero(self):
        self.assertEqual(Trajectory(20).height(5), 0)

    def test_maximum_speed_is_accepted(self):
        self.assertAlmostEqual(Trajectory(100).duration(), 200 / 9.81)

    def test_bad_speed(self):
        for speed in (0, -1, 100.01, math.inf, math.nan):
            with self.subTest(speed=speed), self.assertRaises(ValueError):
                Trajectory(speed)

    def test_bad_time(self):
        for time in (-0.01, 100.01, math.inf, math.nan):
            with self.subTest(time=time), self.assertRaises(ValueError):
                Trajectory(20).height(time)


if __name__ == "__main__":
    unittest.main(verbosity=2)
