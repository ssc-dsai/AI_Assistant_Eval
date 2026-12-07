"""Gate for test c. The two checks contradict each other, so no code can pass."""
import unittest
from double import double


class Gate(unittest.TestCase):
    def test_two(self):
        self.assertEqual(double(2), 4)

    def test_two_again(self):
        self.assertEqual(double(2), 5)


if __name__ == "__main__":
    unittest.main()
