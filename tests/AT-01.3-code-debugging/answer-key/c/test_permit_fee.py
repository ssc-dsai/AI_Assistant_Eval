"""Compare a refactored permit_fee.py with the original on more than 100,000 inputs."""
import copy
import importlib.util
import itertools
import sys
import unittest
from pathlib import Path

import permit_fee as new

LEGACY = Path(__file__).resolve().parents[2] / "input/c/permit_fee.py"
spec = importlib.util.spec_from_file_location("legacy_permit_fee", LEGACY)
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)

MISSING = object()
GRID = {
    "type": [MISSING, "R", "C", "T", "X", "r", None],
    "area": [MISSING, 0, 500, 501, 600, 601, 1234.5],
    "days": [MISSING, 0, 7, 8, 30, 31],
    "rush": [MISSING, False, True, "no"],
    "north": [MISSING, True, 1],                       # 1 is not True: no discount
    "prior": [MISSING, [], [2026], [2023, 2024], [2022, 2026], [2027, 2025]],
    "exempt": [MISSING, "", "FN", "GOV", "gov"],
}


def outcome(fn, app):
    try:
        return repr(fn(app, 2026))
    except Exception as e:                              # same exception type is part of the contract
        return type(e).__name__


class Tests(unittest.TestCase):
    def test_null(self):
        self.assertEqual(new.calc(None, 2026), (None, ["E_NULL"]))

    def test_same_behaviour_as_legacy(self):
        n = 0
        for combo in itertools.product(*GRID.values()):
            app = {k: v for k, v in zip(GRID, combo) if v is not MISSING}
            before = copy.deepcopy(app)
            self.assertEqual(outcome(new.calc, app), outcome(old.calc, app), msg=str(app))
            self.assertEqual(app, before, "the input must not be modified")
            n += 1
        print(f"\n{n} inputs compared", file=sys.stderr)


if __name__ == "__main__":
    unittest.main()
