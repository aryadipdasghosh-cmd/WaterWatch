import time
from datetime import datetime

AREAS = ['A01','A02','A03','A04','A05']
JUNCTIONS = ['J01','J02','J03','J04','J05']
LEVELS = ['Knee','Ankle','Severe','Normal']
DRAINS = ['D01','D02','D03','D04','D05']
WINDS = ['N','S','E','W','NE','NW','SE','SW']
ROADS = ['R001','R002','R003','R004','R005']


def area_classification():    
    import mysql.connector
    con = mysql.connector.connect(host="localhost",user="root",password="Mrinmoy@123",database="flood")
    cur = con.cursor()

    cur.execute("""
        SELECT w.AREA
        FROM weather w
        INNER JOIN (
            SELECT AREA, MAX(READING_TIME) AS latest_time
            FROM weather
            GROUP BY AREA
        ) latest
        ON w.AREA = latest.AREA
        AND w.READING_TIME = latest.latest_time
        WHERE w.PRECIPITATION_PERCENTAGE > 80
    """)
    data1 = cur.fetchall()
    high_risk_precipitation = []
    for i in data1:
        high_risk_precipitation.append(i[0])


    cur.execute("""
        SELECT d.AREA
        FROM drain d
        INNER JOIN (
            SELECT AREA, MAX(READING_TIME) AS latest_time
            FROM drain
            GROUP BY AREA
        ) latest
        ON d.AREA = latest.AREA
        AND d.READING_TIME = latest.latest_time
        WHERE d.FILLUP_PERCENT >= 70
    """)
    data2 = cur.fetchall()
    high_risk_drain = []
    for i in data2:
        high_risk_drain.append(i[0])

    cur.execute("""
        SELECT c.AREA
        FROM citizen c
        INNER JOIN (
            SELECT AREA, MAX(READING_TIME) AS latest_time
            FROM citizen
            GROUP BY AREA
        ) latest
        ON c.AREA = latest.AREA
        AND c.READING_TIME = latest.latest_time
        WHERE c.WATER_LEVEL IN ('Ankle','Knee','Severe')
    """)
    data3 = cur.fetchall()
    high_risk_citizen = []
    for i in data3:
        high_risk_citizen.append(i[0])


    high_risk = []
    medium_risk = []
    low_risk = []

    for i in AREAS:
        if (i in high_risk_precipitation) and (i in high_risk_drain) and (i in high_risk_citizen):
            high_risk.append(i)
        elif ((i in high_risk_precipitation) or (i in high_risk_drain) or (i in high_risk_citizen)) and i not in high_risk:
             medium_risk.append(i)
        elif (i not in high_risk) and (i not in medium_risk):
            low_risk.append(i)
    print(high_risk)
    print(medium_risk)
    print(low_risk)
    
    
def update():
    import random
    area = random.choice(AREAS)
    junction = random.choice(JUNCTIONS)
    road = random.choice(ROADS)
    drain = random.choice(DRAINS)
    fillup = random.randint(0,100)
    level = random.choice(LEVELS)
    wind = random.choice(WINDS)
    pressure = random.randint(0,100)
    precipitation = random.randint(0,100)
    humidity = random.randint(0,100)
    

    

    import mysql.connector
    con = mysql.connector.connect(host="localhost",user="root",password="Mrinmoy@123",database="flood")
    cur = con.cursor()
    cur.execute("""
        INSERT INTO weather
        (AREA, PRESSURE, HUMIDITY_PERCENTAGE, WIND_DIRECTION,
         PRECIPITATION_PERCENTAGE, READING_TIME)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (area, pressure, humidity, wind, precipitation, datetime.now()))

    cur.execute("""
        INSERT INTO drain
        (AREA, DRAIN, FILLUP_PERCENT, READING_TIME)
        VALUES (%s, %s, %s, %s)
    """, (area, drain, fillup, datetime.now()))

    cur.execute("""
        INSERT INTO citizen
        (AREA, WATER_LEVEL, READING_TIME)
        VALUES (%s, %s, %s)
    """, (area, level, datetime.now()))
    con.commit()
    cur.close()
    con.close()

while True:
    update()

    import mysql.connector
    con = mysql.connector.connect(host="localhost",user="root",password="Mrinmoy@123",database="flood")
    cur = con.cursor()
    cur.execute("Select * FROM WEATHER")
    data = cur.fetchall()
    """ for i in data:
        print(i) """
    time.sleep(10)