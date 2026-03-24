from google import genai
from google.genai import types
import requests
from bs4 import BeautifulSoup
import csv
import re
from datetime import datetime

GEMINI_API_KEY = "PASTE_YOUR_GEMINI_KEY_HERE"
SERPAPI_KEY = "PASTE_YOUR_SERPAPI_KEY_HERE"

client = genai.Client(api_key=GEMINI_API_KEY)

saved_marathons = []

def clean_fee(fee: str) -> str:
    if not fee:
        return "Not found"
    fee = fee.strip()
    if fee.lower() in ["not found", "n/a", ""]:
        return "Not found"
    return fee

def clean_date(date: str) -> str:
    date = date.strip()
    formats = ["%d-%b-%y", "%d-%b-%Y", "%B %d, %Y", "%b %d, %Y",
               "%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y"]
    for fmt in formats:
        try:
            return datetime.strptime(date, fmt).strftime("%B %d, %Y")
        except:
            continue
    return date

def clean_country(country: str) -> str:
    mappings = {
        "USA": "United States", "US": "United States", "U.S.": "United States",
        "UK": "United Kingdom", "U.K.": "United Kingdom",
        "Czech Republic": "Czechia", "The Netherlands": "Netherlands",
    }
    return mappings.get(country.strip(), country.strip())

def search_web(query: str) -> str:
    print(f"\n[SEARCHING]: {query}")
    from serpapi import GoogleSearch
    search = GoogleSearch({
        "q": query,
        "api_key": SERPAPI_KEY,
        "num": 5
    })
    results = search.get_dict()
    output = []
    for r in results.get("organic_results", []):
        output.append(f"Title: {r.get('title')}")
        output.append(f"URL: {r.get('link')}")
        output.append(f"Snippet: {r.get('snippet')}")
        output.append("---")
    return "\n".join(output)[:3000]

def fetch_page(url: str) -> str:
    print(f"\n[FETCHING]: {url}")
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(url.strip(), headers=headers, timeout=10)
        soup = BeautifulSoup(response.text, "html.parser")
        return soup.get_text(separator="\n", strip=True)[:5000]
    except Exception as e:
        return f"Error: {e}"

def save_marathon(race_name: str, date: str, city: str, country: str, region: str,
                  registration_fee: str, registration_deadline: str, url: str) -> str:
    date = clean_date(date)
    country = clean_country(country)
    registration_fee = clean_fee(registration_fee)
    registration_deadline = clean_fee(registration_deadline)
    print(f"\n[SAVING]: {race_name} — {date} — {city}, {country} — {region}")
    saved_marathons.append([race_name, date, city, country, region,
                            registration_fee, registration_deadline, url])
    return f"Saved {race_name}. Total saved: {len(saved_marathons)}"

tools = types.Tool(function_declarations=[
    types.FunctionDeclaration(
        name="search_web",
        description="Search Google for 2026 marathon information.",
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "query": types.Schema(type=types.Type.STRING,
                                      description="The search query")
            },
            required=["query"]
        )
    ),
    types.FunctionDeclaration(
        name="fetch_page",
        description="Fetch a webpage to get marathon details.",
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "url": types.Schema(type=types.Type.STRING,
                                    description="The URL to fetch")
            },
            required=["url"]
        )
    ),
    types.FunctionDeclaration(
        name="save_marathon",
        description="Save a marathon to the database. Only save RUNNING marathons (42.195km road races). Do NOT save triathlons, ultra marathons, or other events.",
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "race_name": types.Schema(type=types.Type.STRING),
                "date": types.Schema(type=types.Type.STRING,
                                     description="Exact date in format: Month DD, YYYY e.g. January 11, 2026"),
                "city": types.Schema(type=types.Type.STRING,
                                     description="City where the marathon takes place"),
                "country": types.Schema(type=types.Type.STRING,
                                        description="Full country name e.g. United States, United Kingdom, Netherlands"),
                "region": types.Schema(
                    type=types.Type.STRING,
                    description="One of: Europe, North America, South America, Asia, Africa, Oceania, Middle East"
                ),
                "registration_fee": types.Schema(type=types.Type.STRING,
                                                  description="Clean fee amount e.g. $160 or €55 or Not found"),
                "registration_deadline": types.Schema(type=types.Type.STRING,
                                                       description="Deadline date or Closed or Not found"),
                "url": types.Schema(type=types.Type.STRING)
            },
            required=["race_name", "date", "city", "country", "region",
                      "registration_fee", "registration_deadline", "url"]
        )
    )
])

config = types.GenerateContentConfig(tools=[tools])

months = ["January", "February", "March", "April", "May", "June",
          "July", "August", "September", "October", "November", "December"]

print("Starting marathon agent...")
print("=" * 50)

for month in months:
    print(f"\n{'='*50}")
    print(f"Searching {month} 2026 marathons...")
    print(f"{'='*50}")

    messages = [
        types.Content(role="user", parts=[types.Part(text=f"""
You are a marathon research agent. Find marathons happening in {month} 2026 worldwide.

Rules:
- ONLY save road marathons (42.195km running races). Do NOT save triathlons, ultras, or other events.
- ONLY save marathons with an EXACT date like "January 11, 2026" — never vague dates
- ONLY save marathons with a real official URL found in search results
- Date format: always "Month DD, YYYY" e.g. "January 11, 2026"
- City: specific city only, never country name as city (e.g. "Valletta" not "Malta")
- Country: full name e.g. "United States" not "USA", "United Kingdom" not "UK"
- Region: ONLY one of: Europe, North America, South America, Asia, Africa, Oceania, Middle East
- Registration fee: clean amount only e.g. "$160" or "€55" — no trailing spaces
- If registration deadline is in the past or closed, write "Closed"
- Registration fee: fetch the race page and look for price/fee info. Write "Not found" only if genuinely absent.

Steps:
1. Search for "{month} 2026 marathons worldwide"
2. Search for "{month} 2026 marathons Europe"
3. Search for "{month} 2026 marathons USA"
4. Search for "{month} 2026 marathons Asia Australia Africa South America"
5. For EACH marathon found: fetch its official page to confirm exact date, fee, and deadline
6. Save every road marathon with a confirmed exact date and real URL

Focus only on {month} 2026. Find as many as possible.
""")])
    ]

    while True:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages,
            config=config
        )

        candidate = response.candidates[0]

        if not candidate.content.parts:
            print(f"Agent stopped for {month}.")
            break

        messages.append(types.Content(role="model", parts=candidate.content.parts))

        tool_calls = [p for p in candidate.content.parts if p.function_call]

        if not tool_calls:
            try:
                print(candidate.content.parts[0].text)
            except:
                pass
            break

        tool_results = []
        for part in tool_calls:
            fn = part.function_call
            name = fn.name
            args = dict(fn.args)

            if name == "search_web":
                result = search_web(**args)
            elif name == "fetch_page":
                result = fetch_page(**args)
            elif name == "save_marathon":
                result = save_marathon(**args)
            else:
                result = "Unknown tool"

            tool_results.append(types.Part(
                function_response=types.FunctionResponse(
                    name=name,
                    response={"result": result}
                )
            ))

        messages.append(types.Content(role="user", parts=tool_results))

    print(f"Total saved so far: {len(saved_marathons)}")

if saved_marathons:
    month_order = ["January", "February", "March", "April", "May", "June",
                   "July", "August", "September", "October", "November", "December"]

    def get_month(row):
        date = row[1]
        for i, month in enumerate(month_order):
            if month.lower() in date.lower():
                return i
        return 99

    saved_marathons.sort(key=get_month)

    with open("/Users/georgikardzhaliyski/Desktop/marathons.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Race name", "Date", "City", "Country", "Region",
                        "Registration fee", "Registration deadline", "URL"])
        for row in saved_marathons:
            writer.writerow(row)

    print(f"\nDone! {len(saved_marathons)} marathons saved to your Desktop.")
else:
    print("\nNo marathons were saved.")
