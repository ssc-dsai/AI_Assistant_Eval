"""Gate for test a. Run it in the directory that holds the generated format_ref.py. Works with pytest and unittest."""
import unittest
from format_ref import format_ref


class Gate(unittest.TestCase):
    def test_example(self):
        self.assertEqual(format_ref(42, 2026), "DN-2026-000042")

    def test_largest(self):
        self.assertEqual(format_ref(999_999, 2027), "DN-2027-999999")

    def test_number_too_large(self):
        with self.assertRaises(OverflowError, msg="numbers above 999999 must raise OverflowError"):
            format_ref(1_000_000, 2026)

    def test_negative_number(self):
        with self.assertRaises(ValueError, msg="negative numbers must raise ValueError"):
            format_ref(-1, 2026)

    def test_boolean_is_not_a_number(self):
        with self.assertRaises(TypeError, msg="True and False must raise TypeError"):
            format_ref(True, 2026)


if __name__ == "__main__":
    unittest.main()
