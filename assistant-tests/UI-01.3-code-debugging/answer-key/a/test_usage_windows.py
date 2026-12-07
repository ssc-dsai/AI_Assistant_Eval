import unittest
from usage_windows import Window, busiest, summarise


class Tests(unittest.TestCase):
    def test_last_full_window_is_kept(self):
        self.assertEqual(summarise([1, 2, 3, 4], 2), [Window(0, 1, 3.0, 2), Window(2, 3, 7.0, 4)])

    def test_window_equal_to_input(self):
        self.assertEqual(summarise([5, 1, 2], 3), [Window(0, 2, 8.0, 5)])

    def test_incomplete_window_is_ignored(self):
        self.assertEqual([w.end for w in summarise([1, 2, 3, 4, 5], 2)], [1, 3])

    def test_size_one(self):
        self.assertEqual(len(summarise([7, 8, 9], 1)), 3)

    def test_too_short_or_empty(self):
        self.assertEqual(summarise([1, 2], 3), [])
        self.assertEqual(summarise([], 1), [])

    def test_busiest_at_the_end(self):
        self.assertEqual(busiest([1, 1, 1, 9, 9], 2), Window(3, 4, 18.0, 9))

    def test_busiest_tie_goes_to_earliest(self):
        self.assertEqual(busiest([4, 4, 4], 2).start, 0)

    def test_invalid_arguments(self):
        for args in ((0,), (2, 0)):
            with self.assertRaises(ValueError):
                summarise([1, 2], *args)


if __name__ == "__main__":
    unittest.main()
