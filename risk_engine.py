"""
Person 2 - Part A: Flood Risk Classification

Pure functions, no DB access here, so this is easy to unit test
and easy to tune the thresholds without touching the rest of the pipeline.
"""

RISK_HIGH = "HIGH"
RISK_MEDIUM = "MEDIUM"
RISK_LOW = "LOW"

# Any of these counts as "water on the ground" for the HIGH-risk rule
WATER_PRESENT_LEVELS = {"ankle", "knee", "waist"}

# Tunable thresholds for the MEDIUM tier (not strictly specified in the brief)
MEDIUM_PRECIP_THRESHOLD = 60
MEDIUM_DRAIN_THRESHOLD = 60


def classify_risk(precipitation_probability, water_level, drain_consumption_percent):
    """
    HIGH   : precipitation > 80% AND water_level in (Ankle/Knee/Waist) AND drain > 80%
    MEDIUM : concerning but doesn't meet all three HIGH conditions
    LOW    : otherwise

    Returns one of RISK_HIGH / RISK_MEDIUM / RISK_LOW.
    """
    precipitation_probability = precipitation_probability or 0
    drain_consumption_percent = drain_consumption_percent or 0
    water_level_norm = (water_level or "").strip().lower()

    is_high_precip = precipitation_probability > 80
    is_high_drain = drain_consumption_percent > 80
    is_water_present = water_level_norm in WATER_PRESENT_LEVELS

    if is_high_precip and is_water_present and is_high_drain:
        return RISK_HIGH

    medium_signals = 0
    if precipitation_probability > MEDIUM_PRECIP_THRESHOLD:
        medium_signals += 1
    if drain_consumption_percent > MEDIUM_DRAIN_THRESHOLD:
        medium_signals += 1
    if is_water_present:
        medium_signals += 1

    if medium_signals >= 1:
        return RISK_MEDIUM

    return RISK_LOW


def road_status_from_risk(risk_level):
    """Part B: map an area's risk onto a human-readable road status."""
    return {
        RISK_HIGH: "UNSAFE",
        RISK_MEDIUM: "CAUTION",
        RISK_LOW: "SAFE",
    }.get(risk_level, "SAFE")
