import requests
import json
import hmac
import hashlib
import time

# --- Configuration ---
# This should point to your running FastAPI server
API_URL = "http://127.0.0.1:8000/api/v1/ingest/hpl"

# These credentials must match what's in your backend's .env file
CLUSTER_ID = "nycu-hpc"
CLUSTER_SECRET = "a_very_secret_and_strong_key_for_nycu_hpc"

# --- 1. Prepare the Payload (as defined in Section 9.1) ---
payload = {
  "job": {
    "job_id": "1234567",
    "step_id": "0",
    "user": "s1234567",
    "partition": "teaching",
    "nodelist": "node[001-004]",
    "start_time": "2025-03-01T10:02:33Z",
    "end_time":   "2025-03-01T10:05:41Z"
  },
  "env": {
    "modules": ["gcc/13.2", "openmpi/5.0.5", "openblas/0.3.24"],
    "vars": {"OMP_NUM_THREADS": "16"},
    "binary_sha256": "a1b2c3d4e5f6...",
    "hpl_dat_sha256": "e5f6g7h8i9j0..."
  },
  "hpl": {
    "N": 120000,
    "NB": 384,
    "P": 2,
    "Q": 4,
    "time_sec": 165.32,
    "gflops": 22500.7,
    "version": "HPL 2.3"
  },
  "stdout_tail": "HPLinpack 2.3  --  High-Performance Linpack benchmark...",
  # Add nonce and timestamp for security (Section 7)
  "nonce": "f5c2a1b9d3e8f7a6b3c2d1e0",
  "ts": int(time.time())
}

# --- 2. Calculate HMAC Signature ---
# The signature must be computed on the raw, un-encoded JSON string.
# Ensure no extra spaces are added by using separators=(',', ':').
payload_bytes = json.dumps(payload, separators=(',', ':')).encode('utf-8')
secret_bytes = CLUSTER_SECRET.encode('utf-8')

signature = hmac.new(secret_bytes, payload_bytes, hashlib.sha256).hexdigest()

# --- 3. Prepare Headers ---
headers = {
    'Content-Type': 'application/json',
    'X-Cluster-ID': CLUSTER_ID,
    'Authorization': f'HMAC {signature}'
}

# --- 4. Send Request ---
print("Sending request to HPL Scoreboard API...")
print(f"Payload: {json.dumps(payload, indent=2)}")
print(f"Signature: {signature}")

try:
    response = requests.post(API_URL, data=payload_bytes, headers=headers)
    response.raise_for_status()  # Raise an exception for bad status codes (4xx or 5xx)
    
    print("\n✅ Success!")
    print(f"Status Code: {response.status_code}")
    print(f"Response JSON: {response.json()}")

except requests.exceptions.HTTPError as err:
    print(f"\n❌ Error: Request failed with status code {err.response.status_code}")
    print(f"Response: {err.response.text}")
except requests.exceptions.RequestException as e:
    print(f"\n❌ Error: Could not connect to the API. Is the server running? \n{e}")