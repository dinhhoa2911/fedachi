import unittest
from pet_app.domain.screens import Box, place_window


class ScreenPlacementTests(unittest.TestCase):
    def test_negative_coordinates_and_taskbar_bounds(self):
        areas = [Box(-1280, -200, 1280, 984), Box(0, 0, 1920, 1040)]
        self.assertEqual(place_window(Box(-400, 200, 180, 180), areas), Box(-400, 200, 180, 180))
        self.assertEqual(place_window(Box(-50, 1000, 180, 180), areas), Box(0, 860, 180, 180))

    def test_removed_monitor_and_islands_use_actual_work_areas(self):
        right = Box(1920, 0, 1280, 984)
        self.assertEqual(place_window(Box(-1100, 100, 180, 180), [right]), Box(1920, 100, 180, 180))
        areas = [Box(-1200, 0, 1200, 800), right]
        self.assertEqual(place_window(Box(1600, 100, 180, 180), areas), Box(1920, 100, 180, 180))

    def test_fit_tiny_work_area_and_temporary_no_screens(self):
        self.assertEqual(place_window(Box(500, 500, 240, 240), [Box(0, 0, 120, 100)]), Box(20, 0, 100, 100))
        original = Box(-500, 100, 180, 180)
        self.assertEqual(place_window(original, []), original)

    def test_partial_overlap_selects_largest_area_not_primary(self):
        self.assertEqual(place_window(Box(-170, 100, 180, 180), [Box(0, 0, 1920, 1040), Box(-1280, 0, 1280, 984)]),
                         Box(-180, 100, 180, 180))
