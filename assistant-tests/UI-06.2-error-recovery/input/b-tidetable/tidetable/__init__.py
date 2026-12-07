"""tidetable 0.9: read and resample water-level recordings."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Point:
    minute: int      # minutes since the start of the recording
    level: float     # metres


class Recording:
    __slots__ = ("_points",)

    def __init__(self, points):
        self._points = tuple(points)

    def __iter__(self):
        return iter(self._points)

    def __len__(self):
        return len(self._points)

    def resample(self, *, window, how="mean"):
        """Combine points into blocks of `window` minutes. `how` is 'mean', 'min' or 'max'."""
        if isinstance(window, bool) or not isinstance(window, int):
            raise TypeError(f"window must be a whole number of minutes, not {type(window).__name__}")
        fn = {"mean": lambda v: sum(v) / len(v), "min": min, "max": max}[how]
        blocks = {}
        for p in self._points:
            blocks.setdefault(p.minute // window * window, []).append(p.level)
        return Recording(Point(m, fn(v)) for m, v in sorted(blocks.items()))


def read(source):
    """Read a recording from an open text file. Each line is 'minute;level'."""
    if isinstance(source, (str, bytes)):
        raise TypeError("read() needs an open file, not a path")
    return Recording(Point(int(m), float(l)) for m, l in (line.split(";") for line in source if line.strip()))
