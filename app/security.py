import hmac
import hashlib
import time
import json
from fastapi import Request, Header, HTTPException
from app.core.config import settings

# This can be expanded to fetch secrets from a DB or vault
CLUSTER_SECRETS = {
    "nycu-hpc": settings.CLUSTER_SECRET_NYCU_HPC
}
REPLAY_ATTACK_WINDOW = 300

async def verify_hmac(
    request: Request,
    x_cluster_id: str = Header(...),
    authorization: str = Header(...)
):
    if x_cluster_id not in CLUSTER_SECRETS:
        raise HTTPException(status_code=401, detail="Invalid Cluster ID")

    if not authorization.startswith("HMAC "):
        raise HTTPException(status_code=401, detail="Invalid Authorization scheme")
    
    provided_signature = authorization.split(" ")[1]
    body = await request.body()
    secret = CLUSTER_SECRETS[x_cluster_id].encode('utf-8')
    expected_signature = hmac.new(secret, body, hashlib.sha256).hexdigest()

    if not hmac.compare_digest(provided_signature, expected_signature):
        raise HTTPException(status_code=403, detail="Signature mismatch")
    
    payload_data = json.loads(body)
    timestamp = payload_data.get('ts')
    if not timestamp:
        raise HTTPException(status_code=400, detail="Timestamp 'ts' missing from payload")
    
    current_time = int(time.time())
    if not (current_time - REPLAY_ATTACK_WINDOW <= timestamp <= current_time + REPLAY_ATTACK_WINDOW):
        raise HTTPException(status_code=400, detail="Timestamp out of valid time window")

    return x_cluster_id