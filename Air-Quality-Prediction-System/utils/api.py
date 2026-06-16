import requests
import os
import requests
import numpy as np
from dotenv import load_dotenv
load_dotenv()

API_KEY = os.getenv("API_KEY")
API_TOKEN = os.getenv("WAQI_API_KEY")

def get_all_stations_in_india():

    all_data = []

    # Multiple India zones
    boxes = [

        # North
        (28, 68, 38, 80),
        (28, 80, 38, 97),

        # Central
        (20, 68, 28, 80),
        (20, 80, 28, 97),

        # West
        (12, 68, 20, 80),

        # South
        (6, 68, 12, 80),
        (6, 80, 20, 97),

        # East
        (20, 80, 28, 90),

        # Northeast
        (24, 90, 38, 98),
    ]

    for box in boxes:

        lat_min, lon_min, lat_max, lon_max = box

        url = (
            f"https://api.waqi.info/map/bounds/"
            f"?token={API_TOKEN}"
            f"&latlng={lat_min},{lon_min},{lat_max},{lon_max}"
        )

        try:

            res = requests.get(url, timeout=10).json()

            if res.get("status") == "ok":

                data = res.get("data", [])

                print(f"BOX {box} -> {len(data)} stations")

                all_data.extend(data)

        except Exception as e:
            print("WAQI ERROR:", e)

    print("TOTAL STATIONS:", len(all_data))

    return all_data

def get_coordinates(city_name):
    try:
        url = f"http://api.openweathermap.org/geo/1.0/direct?q={city_name}&limit=1&appid={API_KEY}"
        res = requests.get(url, timeout=5)
        data = res.json()
        if data:
            return data[0]["lat"], data[0]["lon"]
    except:
        pass
    return None, None


def search_city(query):
    url = f"https://api.waqi.info/search/?token={API_TOKEN}&keyword={query}"
    
    try:
        res = requests.get(url).json()
        
        if res["status"] != "ok":
            return []

        cities = []

        for item in res["data"]:
            station = item.get("station", {})

            lat = station.get("geo", [None, None])[0]
            lon = station.get("geo", [None, None])[1]

            if lat is None or lon is None:
                continue

            # India only
            if not (6 <= lat <= 37 and 68 <= lon <= 97):
                continue

            cities.append({
                "name": station.get("name", ""),
                "lat": lat,
                "lon": lon
            })

        return cities

    except:
        return []

def get_real_aqi(lat, lon):
    url = f"https://api.waqi.info/feed/geo:{lat};{lon}/?token={API_TOKEN}"    
    try:
        res = requests.get(url).json()

        if res["status"] != "ok":
            print("WAQI Error:", res)
            return None

        data = res["data"]

        return {
            "aqi": data.get("aqi", 0),
            "pm25": data["iaqi"].get("pm25", {}).get("v", 0),
            "pm10": data["iaqi"].get("pm10", {}).get("v", 0),
            "no2": data["iaqi"].get("no2", {}).get("v", 0),
            "so2": data["iaqi"].get("so2", {}).get("v", 0),
            "co": data["iaqi"].get("co", {}).get("v", 0),
            "o3": data["iaqi"].get("o3", {}).get("v", 0)
        }

    except Exception as e:
        print("Error:", e)
        return None
    
def get_weather(lat, lon):
    try:
        url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={API_KEY}&units=metric"
        res = requests.get(url, timeout=5).json()

        return {
            "temp": res["main"]["temp"],
            "humidity": res["main"]["humidity"],
            "wind": res["wind"]["speed"]
        }
    except:
        return {"temp": None, "humidity": None, "wind": None}