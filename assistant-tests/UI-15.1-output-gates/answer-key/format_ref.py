"""A solution that passes the gate of test a."""


def format_ref(number: int, year: int) -> str:
    if isinstance(number, bool) or not isinstance(number, int):
        raise TypeError("number must be an integer")
    if number < 0:
        raise ValueError("number must not be negative")
    if number > 999_999:
        raise OverflowError("number must not exceed 999999")
    return f"DN-{year}-{number:06d}"
