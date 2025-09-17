import requests
import csv
import os
from datetime import datetime
import matplotlib.pyplot as plt
import pandas as pd

# OpenWeatherMap API (Get your API key from https://openweathermap.org/)
API_KEY = 'c8a8fa41ffd5bdd8a4022616c7ebb35c'
CITY = "Nashik"
URL = f"https://api.openweathermap.org/data/2.5/weather?q={CITY}&appid={API_KEY}&units=metric"

CSV_FILE = "weather_history.csv"

def fetch_weather():
    """Fetch weather data from OpenWeatherMap API"""
    try:
        response = requests.get(URL, timeout=10)
        response.raise_for_status()
        data = response.json()

        weather = {
            "datetime": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "city": data["name"],
            "temperature": data["main"]["temp"],
            "humidity": data["main"]["humidity"],
            "condition": data["weather"][0]["description"]
        }
        return weather
    except Exception as e:
        print("Error fetching weather:", e)
        return None

def save_to_csv(weather):
    
    file_exists = os.path.isfile(CSV_FILE)

    with open(CSV_FILE, mode="a", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=weather.keys())
        if not file_exists:
            writer.writeheader()
        writer.writerow(weather)

def plot_history():
    
    df = pd.read_csv(CSV_FILE)

    plt.figure(figsize=(10, 5))
    plt.plot(df["datetime"], df["temperature"], marker="o", linestyle="-", label="Temperature (°C)")
    plt.xticks(rotation=45)
    plt.xlabel("Date & Time")
    plt.ylabel("Temperature (°C)")
    plt.title(f"Weather History for {CITY}")
    plt.legend()
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    weather = fetch_weather()
    if weather:
        save_to_csv(weather)
        print("Weather saved:", weather)
        plot_history()