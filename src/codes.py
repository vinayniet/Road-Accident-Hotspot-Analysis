# STATS19 code -> label lookups.
# Source: UK DfT STATS19 reference (the same coding scheme is used by the
# Indian-coordinate dataset shipped with this project). Anything we do not
# explicitly know is mapped to "Unknown" so plots stay readable.

SEVERITY = {
    1: "Fatal",
    2: "Serious",
    3: "Slight",
}

DAY_OF_WEEK = {
    1: "Sunday",
    2: "Monday",
    3: "Tuesday",
    4: "Wednesday",
    5: "Thursday",
    6: "Friday",
    7: "Saturday",
}

WEATHER = {
    1: "Fine",
    2: "Rain",
    3: "Snow",
    4: "Fine + High Winds",
    5: "Rain + High Winds",
    6: "Snow + High Winds",
    7: "Fog/Mist",
    8: "Other",
    9: "Unknown",
}

ROAD_SURFACE = {
    1: "Dry",
    2: "Wet/Damp",
    3: "Snow",
    4: "Frost/Ice",
    5: "Flood",
    6: "Oil/Diesel",
    7: "Mud",
}

LIGHT = {
    1: "Daylight",
    4: "Dark - Lit",
    5: "Dark - Unlit",
    6: "Dark - No Lighting",
    7: "Dark - Unknown",
}

ROAD_TYPE = {
    1: "Roundabout",
    2: "One way street",
    3: "Dual carriageway",
    6: "Single carriageway",
    7: "Slip road",
    9: "Unknown",
    12: "One way / Slip road",
}

JUNCTION_DETAIL = {
    0: "Not at junction",
    1: "Roundabout",
    2: "Mini-roundabout",
    3: "T or staggered",
    5: "Slip road",
    6: "Crossroads",
    7: "More than 4 arms",
    8: "Private drive/entrance",
    9: "Other junction",
}

URBAN_RURAL = {
    1: "Urban",
    2: "Rural",
    3: "Unallocated",
}

# Vehicle_Type. We collapse the long STATS19 list into broad buckets that
# are actually useful for hotspot analysis.
VEHICLE_TYPE = {
    1: "Pedal Cycle",
    2: "Motorcycle", 3: "Motorcycle", 4: "Motorcycle", 5: "Motorcycle",
    23: "Motorcycle", 97: "Motorcycle",
    8: "Taxi", 9: "Car",
    10: "Minibus", 11: "Bus/Coach",
    16: "Other", 17: "Agricultural", 18: "Tram",
    19: "Van", 20: "Goods 3.5-7.5t", 21: "Goods 7.5t+", 98: "Goods (Unknown)",
    22: "Other", 90: "Other",
}

SEX_OF_DRIVER = {
    1: "Male",
    2: "Female",
    3: "Not known",
}


def decode(series, mapping, default="Unknown"):
    """Map a numeric Series via a dict, falling back to `default`."""
    return series.map(mapping).fillna(default)
