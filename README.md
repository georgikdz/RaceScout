# RaceScout Marathon Agent 2026 🏃

An AI agent that automatically finds marathons happening worldwide in 2026 and saves them to a spreadsheet — organized by month, with dates, fees, deadlines, and official URLs.

Built with no coding background, using Claude as a coding assistant.

---

## How It Works

The agent runs a loop across all 12 months of 2026. For each month it:

1. **Searches Google** for marathons worldwide, in Europe, USA, and Asia/Africa/Australia
2. **Fetches each race website** to extract date, registration fee, and deadline
3. **Saves the results** to a CSV file, sorted by month

Three tools power the agent:

| Tool | Role | Why |
|------|------|-----|
| **Gemini API** | The brain | Makes all decisions — what to search, what to read, what to save |
| **SerpAPI** | The eyes | Gives the agent real Google search results |
| **Python requests + BeautifulSoup** | The hands | Fetches each race page and strips the raw HTML into clean readable text that Gemini can understand |

The agent is not a simple script. It decides autonomously what to do at each step based on what it finds — retrying, skipping, and moving on as needed.

---

## Output

A CSV file saved to your Desktop with these columns:

| Race name | Date | City | Country | Region | Registration fee | Registration deadline | URL |
|-----------|------|------|---------|--------|-----------------|----------------------|-----|

Regions: `Europe`, `North America`, `South America`, `Asia`, `Africa`, `Oceania`, `Middle East`

---

## Requirements

- Python 3.10+
- A [Gemini API key](https://aistudio.google.com) (free)
- A [SerpAPI key](https://serpapi.com) (100 free searches/month)

---

## Installation

**1. Clone the repository**
```bash
git clone https://github.com/YOUR_USERNAME/marathon-agent-2026.git
cd marathon-agent-2026
```

**2. Install dependencies**
```bash
pip3 install google-genai requests beautifulsoup4 google-search-results
```

**3. Add your API keys**

Open `marathon_agent.py` and replace:
```python
GEMINI_API_KEY = "PASTE_YOUR_GEMINI_KEY_HERE"
SERPAPI_KEY = "PASTE_YOUR_SERPAPI_KEY_HERE"
```

---

## Usage

```bash
python3 marathon_agent.py
```

The agent will run for approximately 10-15 minutes, searching month by month. You will see live output in the terminal:

```
[SEARCHING]: January 2026 marathons worldwide
[FETCHING]: https://www.chevronhoustonmarathon.com/
[SAVING]: Chevron Houston Marathon — January 11, 2026 — Houston, United States
```

When complete, `marathons.csv` will appear on your Desktop.

---

## Notes

- Only road marathons (42.195km) are saved — triathlons and ultras are excluded
- Vague dates like "Early January" are skipped — exact dates only
- Registration fees marked `Not found` means the fee was not publicly listed on the race page
- SerpAPI free tier allows 100 searches/month — running all 12 months uses approximately 50-60 searches

---

## Built With

- [Google Gemini API](https://aistudio.google.com)
- [SerpAPI](https://serpapi.com)
- [BeautifulSoup4](https://www.crummy.com/software/BeautifulSoup/)
- [Claude](https://claude.ai) — as coding assistant

---

## Author

Georgi Kardzhaliyski — [LinkedIn](https://linkedin.com/in/georgikdz)
