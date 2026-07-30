import sys
import logging

# Ensure logs go to stdout so we can see them
logging.basicConfig(level=logging.INFO, stream=sys.stdout)

sys.path.insert(0, ".")

from app.core.config import settings
print("=" * 60)
print(f"Total keys configured in .env: {len(settings.groq_api_keys)}")
print(f"Keys: {[k[:12] + '...' for k in settings.groq_api_keys]}")
print("=" * 60)

from app.main import app
from fastapi.testclient import TestClient
from app.services.llm import _manager

client = TestClient(app)

print("\n--- Starting Live Load Test ---")
req_body = {"product_text": "A revolutionary new coffee maker with built in grinder and smart app."}

for i in range(1, 4):
    print(f"\n[Run {i}] Initiating pipeline run...")
    res = client.post("/api/v1/pipeline/run", json=req_body)
    print(f"[Run {i}] Status: {res.status_code}")
    if res.status_code != 200:
        print(f"[Run {i}] Error Payload: {res.text}")
    print(f"[Run {i}] Key Manager Status: {_manager.status()}")

print("\n--- Final Status ---")
print(_manager.status())
