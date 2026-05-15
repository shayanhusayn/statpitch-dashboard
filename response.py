import requests
import json

API_TOKEN = ""

#Endpoint 
url = "https://api.football-data.org/v4/competitions/CL/matches?season=2025"

headers = {
    "X-Auth-Token": API_TOKEN
}

print("Fetching from football-data.org...")

try:
    response = requests.get(url, headers=headers)
    response.raise_for_status() 
    
    data = response.json()

    # save
    filename = "response.json"
    with open(filename, 'w') as f:
        json.dump(data, f, indent=4)
        
    print(f"Success! Open '{filename}'.")

except requests.exceptions.RequestException as e:
    print(f"An error occurred: {e}")