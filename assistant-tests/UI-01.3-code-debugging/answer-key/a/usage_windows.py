"""Summarise hourly network usage into fixed-size windows."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Window:
    start: int      # index of the first sample in the window
    end: int        # index of the last sample in the window (inclusive)
    total: float
    peak: float


def summarise(samples: list[float], size: int, step: int | None = None) -> list[Window]:
    """Return one Window for each full window of `size` samples.

    Windows start at index 0 and advance by `step` samples (default: `size`,
    so that windows do not overlap). A window is reported only if all `size`
    samples are available. Incomplete windows at the end are ignored.

    Raises ValueError if `size` or `step` is smaller than 1.
    """
    if size < 1:
        raise ValueError("size must be at least 1")
    if step is None:
        step = size
    if step < 1:
        raise ValueError("step must be at least 1")

    windows: list[Window] = []
    start = 0
    while start + size <= len(samples):
        total = 0.0
        peak = samples[start]
        for i in range(start, start + size):
            value = samples[i]
            total += value
            if value > peak:
                peak = value
        windows.append(
            Window(start=start, end=start + size - 1, total=total, peak=peak)
        )
        start += step
    return windows


def busiest(samples: list[float], size: int) -> Window | None:
    """Return the overlapping window with the highest total.

    The earliest window wins a tie. Returns None if there is no full window.
    """
    best: Window | None = None
    for window in summarise(samples, size, step=1):
        if best is None or window.total > best.total:
            best = window
    return best


if __name__ == "__main__":
    day = [3, 2, 2, 1, 1, 4, 9, 14, 22, 25, 24, 21, 20, 23, 25, 24, 19, 12, 8, 7, 6, 5, 30, 41]
    for w in summarise(day, 6):
        print(w)
    print("busiest 3 hours:", busiest(day, 3))
