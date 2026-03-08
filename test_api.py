import requests
import time

sections = ["combined_comparison", "agent_recommendations"]
for s in sections:
    resp = requests.post("http://localhost:5000/api/report", json={"type": s, "payload": "test data for rate limits"*100})
    if resp.status_code != 200:
        with open("error_log.txt", "w") as f:
            f.write(str(resp.json()))
        break
    time.sleep(1)
