"""
Live end-to-end pipeline test.
Run from backend/: python pipeline_test.py
"""
import http.client
import json
import time

PRODUCT_TEXT = (
    "TaskFlow Pro is a project management SaaS for remote engineering teams. "
    "It features AI-powered sprint planning, real-time Kanban boards, GitHub and Jira "
    "integrations, automated standup summaries, and burndown chart analytics. "
    "Available on web and mobile. Pricing: Free tier for up to 5 users, "
    "Pro at 12 USD per user per month, Enterprise with custom pricing. "
    "Built on React, Node.js, and PostgreSQL."
)

body = json.dumps({"product_text": PRODUCT_TEXT}).encode()

print("Sending POST /api/v1/pipeline/run ...")
print(f"Payload size: {len(body)} bytes\n")
start = time.time()

conn = http.client.HTTPConnection("127.0.0.1", 8000, timeout=180)
conn.request(
    "POST",
    "/api/v1/pipeline/run",
    body=body,
    headers={"Content-Type": "application/json", "Content-Length": str(len(body))},
)
r = conn.getresponse()
elapsed = round(time.time() - start, 2)
raw = r.read().decode()

print(f"HTTP status : {r.status}")
print(f"Elapsed     : {elapsed}s\n")

try:
    d = json.loads(raw)
except Exception as exc:
    print(f"JSON parse error: {exc}")
    print("Raw response (first 800 chars):")
    print(raw[:800])
    raise SystemExit(1)

print(f"success      : {d['success']}")
print(f"top-level err: {d.get('error')}\n")

print("=" * 60)
print("STAGE RESULTS")
print("=" * 60)
for name, stage in d.get("stages", {}).items():
    ok  = stage["success"]
    t   = stage["execution_time"]
    err = stage.get("error")
    mark = "PASS" if ok else "FAIL"
    line = f"  [{mark}] {name:<32} {t:>7.3f}s"
    if not ok:
        line += f"\n         ERROR: {err}"
    print(line)

print()
print("=" * 60)
print("CONTEXT KEYS RETURNED")
print("=" * 60)
ctx = d.get("context", {})
for k, v in ctx.items():
    size = len(json.dumps(v))
    print(f"  {k:<32} ({size} chars)")

if d["success"]:
    print("\nPIPELINE PASSED — all 7 agents completed successfully.")
else:
    print("\nPIPELINE FAILED — see FAIL stages above.")

# Dump full JSON for inspection
with open("pipeline_result.json", "w", encoding="utf-8") as f:
    json.dump(d, f, indent=2, ensure_ascii=False)
print("\nFull response saved to: pipeline_result.json")
