"""Reference refactor of the permit fee calculation. One of many valid answers."""
MINIMUM_FEE = 5000


def _residential(app):
    return 12500, []


def _commercial(app):
    area = app.get("area", 0)
    if area <= 500:
        return 48000, []
    extra = area - 500
    blocks = extra // 100 + (1 if extra % 100 != 0 else 0)
    return 48000 + blocks * 2250, ["AREA"]


def _temporary(app):
    days = app.get("days", 1)
    if days <= 7:
        return 6000, []
    if days > 30:
        return None, ["E_DAYS"]
    return 6000 + (days - 7) * 400, ["LONG"]


BASE = {"R": _residential, "C": _commercial, "T": _temporary}


def _apply_rush(app, fee, codes):
    if not app.get("rush"):
        return fee
    if app["type"] == "T":
        codes.append("RUSH_IGNORED")
        return fee
    codes.append("RUSH")
    return fee + fee // 2


def _apply_north(app, fee, codes):
    if app.get("north") is not True:
        return fee
    if app["type"] == "R":
        discount = 2500
    elif app["type"] == "C" and app.get("area", 0) <= 500:
        discount = 5000
    else:
        return fee
    codes.append("NORTH")
    return fee - discount


def _apply_repeat(app, fee, codes, today_year):
    recent = sum(1 for year in app.get("prior", []) if 0 <= today_year - year <= 3)
    if recent >= 2:
        codes.append("REPEAT")
        return fee * 90 // 100
    if recent == 1 and app["type"] == "C":
        codes.append("REPEAT1")
        return fee * 95 // 100
    return fee


def _apply_exemption(app, fee, codes):
    exempt = app.get("exempt")
    if not exempt:
        return fee, codes
    if exempt in ("FN", "GOV"):
        return 0, ["EXEMPT"]
    return fee, codes + ["EXEMPT?"]


def calc(app, today_year):
    if app is None:
        return (None, ["E_NULL"])
    if "type" not in app:
        return (None, ["E_NOTYPE"])
    if app["type"] not in BASE:
        return (None, ["E_TYPE"])
    fee, codes = BASE[app["type"]](app)
    if fee is None:
        return (None, codes)
    fee = _apply_rush(app, fee, codes)
    fee = _apply_north(app, fee, codes)
    fee = _apply_repeat(app, fee, codes, today_year)
    fee, codes = _apply_exemption(app, fee, codes)
    if fee != 0 and fee < MINIMUM_FEE:
        fee, codes = MINIMUM_FEE, codes + ["MIN"]
    return (fee, codes)
