"""
Person 2 - Reads from Person 1's tables.

If Person 1's actual column/table names differ from what's assumed here,
this is the ONLY file you should need to edit.
"""


def get_all_areas(cursor):
    """Areas are derived from the roads table so every road always has an area."""
    cursor.execute("SELECT DISTINCT area_name FROM roads")
    return [row[0] for row in cursor.fetchall()]


def get_latest_weather(cursor, area_name):
    cursor.execute(
        """SELECT precipitation_probability, rainfall_mm
           FROM weather_forecasts
           WHERE area_name = %s
           ORDER BY recorded_at DESC LIMIT 1""",
        (area_name,),
    )
    row = cursor.fetchone()
    if row:
        return {"precipitation_probability": row[0], "rainfall_mm": row[1]}
    return {"precipitation_probability": 0, "rainfall_mm": 0}


def get_latest_drain(cursor, area_name):
    cursor.execute(
        """SELECT drain_consumption_percent
           FROM drain_conditions
           WHERE area_name = %s
           ORDER BY recorded_at DESC LIMIT 1""",
        (area_name,),
    )
    row = cursor.fetchone()
    return row[0] if row else 0


def get_latest_report(cursor, area_name):
    """Returns (most_recent_water_level, report_count_last_30_min)."""
    cursor.execute(
        """SELECT water_level FROM citizen_reports
           WHERE area_name = %s
           ORDER BY reported_at DESC LIMIT 1""",
        (area_name,),
    )
    row = cursor.fetchone()
    water_level = row[0] if row else "None"

    cursor.execute(
        """SELECT COUNT(*) FROM citizen_reports
           WHERE area_name = %s
           AND reported_at >= NOW() - INTERVAL 30 MINUTE""",
        (area_name,),
    )
    count_row = cursor.fetchone()
    report_count = count_row[0] if count_row else 0

    return water_level, report_count
