import requests

response = requests.get(
    'https://api.restcountries.com/countries/v5?q=stan&limit=5',
    # Authorization
    headers={'Authorization': 'Bearer rc_live_be3585c9bbd14922925d9efe8f18ef75'}
)

if response.status_code != 200:
    print(f"API Error ({response.status_code}):", response.text)
    # status_code = 200 means the server received, understood and processed the request 
    # The above block checks "If the server doesn't receive or understand or process the request, raise an API error"
else:
    payload = response.json()
    # payload is a user-defined variable, not an API keyword or anything
    
    # Drill into data -> objects to get the actual list of countries
    data = payload.get("data", {})
        # Safety looks up the "data" key inside 'payload' and if the key is not found, returns an empty dictionary
    
    
    # Now we are in the 'data' key-value pair 
    # Presumably, 'data' key has a nested dictionary as its value 
    countries = data.get("objects", []) if isinstance(data, dict) else data

    print(f"Found {len(countries)} countries:\n")

    for c in countries:
        name = c.get("names", {}).get("common", "Unknown")
            # Looks inside c for the "names" dictionary, then looks inside that for "common" 
            # If either is missing, it falls back to "Unknown"
        
        region = c.get("region", "N/A")
        population = c.get("population", 0)
        
        cap_list = [cap.get("name", "N/A") for cap in c.get("capitals", [])]
        capitals = ", ".join(cap_list) if cap_list else "N/A"

        print(f"Country:    {name}")
        print(f"Capital:    {capitals}")
        print(f"Region:     {region}")
        print(f"Population: {population:,}")
        print("-" * 30)
