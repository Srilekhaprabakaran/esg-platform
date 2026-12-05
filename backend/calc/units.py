import re


class UnitError(ValueError):
    pass


_ALIAS = {
    "megajoule": "MJ", "megajoules": "MJ", "mj": "MJ", "gigajoule": "GJ", "gj": "GJ",
    "kwh": "kWh", "mwh": "MWh", "kilolitre": "kL", "kilolitres": "kL", "kiloliter": "kL",
    "kiloliters": "kL", "kl": "kL", "m3": "m3", "tonne": "tonne", "tonnes": "tonne",
    "metrictonne": "tonne", "metrictonnes": "tonne", "kg": "kg",
    "tco2e": "tCO2e", "tcoe": "tCO2e", "kgco2e": "kgCO2e",
}

_F = {
    ("MJ", "kWh"): 1 / 3.6, ("kWh", "MJ"): 3.6,
    ("MJ", "MWh"): 1 / 3600.0, ("MWh", "MJ"): 3600.0,
    ("GJ", "MJ"): 1000.0, ("MJ", "GJ"): 0.001,
    ("kWh", "MWh"): 0.001, ("MWh", "kWh"): 1000.0,
    ("GJ", "kWh"): 1000 / 3.6, ("GJ", "MWh"): 1000 / 3600.0,
    ("kL", "m3"): 1.0, ("m3", "kL"): 1.0,
    ("tonne", "kg"): 1000.0, ("kg", "tonne"): 0.001,
    ("tCO2e", "kgCO2e"): 1000.0, ("kgCO2e", "tCO2e"): 0.001,
}


def canon(u):
    if u is None:
        return None
    return _ALIAS.get(re.sub(r"[^a-z0-9]", "", str(u).lower()))


def convert(value, from_unit, to_unit):
    a, b = canon(from_unit), canon(to_unit)
    if a is None or b is None:
        raise UnitError("unknown unit: %r -> %r" % (from_unit, to_unit))
    if a == b:
        return value
    if (a, b) in _F:
        return value * _F[(a, b)]
    raise UnitError("no conversion %s -> %s" % (a, b))
