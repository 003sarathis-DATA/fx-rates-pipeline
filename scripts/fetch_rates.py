import requests
import json
from datetime import date, timedelta

end = date.today()
start = end - timedelta(days=14)

url = f"https://api.frankfurter.dev/v1/{start}..{end}?base=USD&symbols=INR,EUR"
response = requests.get(url)
data = response.json()

path = "/work/raw_rates.json"

with open(path, "w") as f:
    json.dump(data, f)

print("saved", path)