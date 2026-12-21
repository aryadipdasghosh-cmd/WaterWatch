"""
this just reflects whatever main_loop.py has most recently
written to MySQL. Run main_loop.py and api_server.py at the same time,
in two separate terminals.
"""
from flask import Flask, jsonify
from flask_cors import CORS
from db import get_connection

app = Flask(__name__)
CORS(app)


@app.route("/api/areas", methods=["GET"])
def get_area_status():
    """Dashboard data: risk per area, plus the weather/drain/report numbers behind it."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM area_risk_status ORDER BY area_name")
    data = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(data)


@app.route("/api/roads", methods=["GET"])
def get_road_status():
    """Road status list, for the road-selection dropdown."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM road_status ORDER BY road_name")
    data = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(data)


@app.route("/api/route/<int:road_id>", methods=["GET"])
def get_route(road_id):
    """
    What the frontend calls when a user selects a road.
    Returns the alert + recommended alternative, or a simple "safe" message.
    """
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM road_status WHERE road_id = %s", (road_id,))
    road = cursor.fetchone()

    if not road:
        cursor.close()
        conn.close()
        return jsonify({"error": "road not found"}), 404

    if road["risk_level"] == "LOW":
        cursor.close()
        conn.close()
        return jsonify({
            "road": road,
            "message": f"{road['road_name']} is currently safe.",
        })

    cursor.execute(
        "SELECT * FROM route_recommendations WHERE blocked_road_id = %s",
        (road_id,),
    )
    recommendation = cursor.fetchone()
    cursor.close()
    conn.close()

    response = {
        "road": road,
        "alert": f"Road {road['road_name']} is currently in a {road['risk_level']} risk flood zone.",
        "recommended_alternative": None,
        "reason": "No safe alternative found right now.",
    }
    if recommendation and recommendation["recommended_road_id"]:
        response["recommended_alternative"] = recommendation["recommended_road_name"]
        response["reason"] = recommendation["reason"]

    return jsonify(response)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
