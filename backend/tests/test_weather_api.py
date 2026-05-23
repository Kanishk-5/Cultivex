import requests
import json

def test_weather():
    url = "http://localhost:8000/api/v1/weather"
    params = {"lat": 18.5204, "lon": 73.8567} # Pune, India
    try:
        resp = requests.get(url, params=params)
        if resp.status_code == 200:
            data = resp.json()
            # Remove emojis for console printing
            clean_data = json.dumps(data).encode('ascii', 'ignore').decode('ascii')
            print(f"Status OK")
            
            if "note" in data and "OPENWEATHER_API_KEY" in data["note"]:
                print("FAILURE: Still using SIMULATED data.")
            else:
                print("SUCCESS: Live weather data received!")
                print(f"Location: {data.get('location')}")
                print(f"Temperature: {data.get('current', {}).get('temperature')} C")
        else:
            print(f"Error Status: {resp.status_code}")
            print(f"Body: {resp.text}")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_weather()
