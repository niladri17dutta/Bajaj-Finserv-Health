import sys
import time
import json
import requests
from collections import defaultdict

sys.stdout.reconfigure(encoding="utf-8")

BASE_URL   = "https://devapigw.vidalhealthtpa.com/srm-quiz-task"
REG_NO     = "RA2311003010278"
POLL_COUNT = 10
POLL_DELAY = 5

seen_events = set()
scores = defaultdict(int)

for poll in range(POLL_COUNT):
    url = f"{BASE_URL}/quiz/messages?regNo={REG_NO}&poll={poll}"
    response = requests.get(url, timeout=15)
    response.raise_for_status()
    data = response.json()

    for event in data.get("events", []):
        key = (event["roundId"], event["participant"])
        if key not in seen_events:
            seen_events.add(key)
            scores[event["participant"]] += event["score"]

    if poll < POLL_COUNT - 1:
        time.sleep(POLL_DELAY)

leaderboard = sorted(
    [{"participant": p, "totalScore": s} for p, s in scores.items()],
    key=lambda x: x["totalScore"],
    reverse=True
)

payload = {"regNo": REG_NO, "leaderboard": leaderboard}
result = requests.post(f"{BASE_URL}/quiz/submit", json=payload, timeout=15)
print(json.dumps(result.json(), indent=2))
