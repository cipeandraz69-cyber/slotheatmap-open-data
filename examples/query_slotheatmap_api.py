"""Query SlotHeatMap's free static CC BY 4.0 Open Data API (no auth required)."""
import json
import urllib.request

UA = "SlotHeatMap-Example/1.0 (+https://slotheatmap.com/openapi.json)"

def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read().decode("utf-8"))

if __name__ == "__main__":
    slot = fetch_json("https://slotheatmap.com/data/slots/blood-suckers.json")
    print(slot["quotable_summary"])
    for row in slot["listings"]:
        print(f"  - {row['operator']:22s} ({row['market']}): {row['display_rtp']} -> {row['source_url']}")
