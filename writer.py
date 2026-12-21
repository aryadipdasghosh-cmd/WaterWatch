"""
Person 2 - Writes computed results into area_risk_status, road_status,
and route_recommendations. These are the tables Person 3's frontend reads.
"""


def upsert_area_risk(cursor, area_name, risk_level, precip, drain, water_level, report_count):
    cursor.execute(
        """
        INSERT INTO area_risk_status
            (area_name, risk_level, precipitation_probability, drain_consumption_percent, water_level, report_count, updated_at)
        VALUES (%s, %s, %s, %s, %s, %s, NOW())
        ON DUPLICATE KEY UPDATE
            risk_level = VALUES(risk_level),
            precipitation_probability = VALUES(precipitation_probability),
            drain_consumption_percent = VALUES(drain_consumption_percent),
            water_level = VALUES(water_level),
            report_count = VALUES(report_count),
            updated_at = NOW()
        """,
        (area_name, risk_level, precip, drain, water_level, report_count),
    )


def upsert_road_status(cursor, road_id, road_name, area_name, risk_level, status):
    cursor.execute(
        """
        INSERT INTO road_status
            (road_id, road_name, area_name, risk_level, status, updated_at)
        VALUES (%s, %s, %s, %s, %s, NOW())
        ON DUPLICATE KEY UPDATE
            risk_level = VALUES(risk_level),
            status = VALUES(status),
            updated_at = NOW()
        """,
        (road_id, road_name, area_name, risk_level, status),
    )


def upsert_route(cursor, blocked_road_id, recommended_road_id, recommended_road_name, reason):
    cursor.execute(
        """
        INSERT INTO route_recommendations
            (blocked_road_id, recommended_road_id, recommended_road_name, reason, updated_at)
        VALUES (%s, %s, %s, %s, NOW())
        ON DUPLICATE KEY UPDATE
            recommended_road_id = VALUES(recommended_road_id),
            recommended_road_name = VALUES(recommended_road_name),
            reason = VALUES(reason),
            updated_at = NOW()
        """,
        (blocked_road_id, recommended_road_id, recommended_road_name, reason),
    )
