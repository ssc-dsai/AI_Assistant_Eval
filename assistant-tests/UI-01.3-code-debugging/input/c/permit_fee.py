"""Legacy permit fee calculation. In production since 2011."""


def calc(app, today_year):
    # returns (fee_in_cents, list_of_codes) or (None, [error_code])
    codes = []
    if app is not None:
        if "type" in app:
            t = app["type"]
            if t == "R" or t == "C" or t == "T":
                if t == "R":
                    fee = 12500
                else:
                    if t == "C":
                        fee = 48000
                        if app.get("area", 0) > 500:
                            extra = app["area"] - 500
                            blocks = extra // 100
                            if extra % 100 != 0:
                                blocks = blocks + 1
                            fee = fee + blocks * 2250
                            codes.append("AREA")
                    else:
                        fee = 6000
                        if app.get("days", 1) > 7:
                            if app["days"] > 30:
                                return (None, ["E_DAYS"])
                            else:
                                fee = fee + (app["days"] - 7) * 400
                                codes.append("LONG")
                if app.get("rush"):
                    if t != "T":
                        fee = fee + fee // 2
                        codes.append("RUSH")
                    else:
                        codes.append("RUSH_IGNORED")
                if app.get("north") is True:
                    if t == "R":
                        fee = fee - 2500
                        codes.append("NORTH")
                    else:
                        if t == "C":
                            if app.get("area", 0) <= 500:
                                fee = fee - 5000
                                codes.append("NORTH")
                prior = app.get("prior", [])
                if len(prior) > 0:
                    n = 0
                    for y in prior:
                        if today_year - y <= 3:
                            if today_year - y >= 0:
                                n = n + 1
                    if n >= 2:
                        fee = fee * 90 // 100
                        codes.append("REPEAT")
                    else:
                        if n == 1:
                            if t == "C":
                                fee = fee * 95 // 100
                                codes.append("REPEAT1")
                if app.get("exempt"):
                    if app["exempt"] == "FN" or app["exempt"] == "GOV":
                        fee = 0
                        codes = ["EXEMPT"]
                    else:
                        codes.append("EXEMPT?")
                if fee < 5000:
                    if fee != 0:
                        fee = 5000
                        codes.append("MIN")
                return (fee, codes)
            else:
                return (None, ["E_TYPE"])
        else:
            return (None, ["E_NOTYPE"])
    else:
        return (None, ["E_NULL"])
