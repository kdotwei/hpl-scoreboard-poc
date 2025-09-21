import json
import time
import hmac
import hashlib
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models import hpl as models

# --- 測試用的假資料 ---
CLUSTER_ID = "nycu-hpc"
# 從設定檔讀取測試用的 secret
CLUSTER_SECRET = settings.CLUSTER_SECRET_NYCU_HPC

def get_valid_payload() -> dict:
    """產生一個有效的測試用 payload"""
    return {
        "job": {
            "job_id": "987654",
            "user": "testuser",
            "partition": "testing",
            "nodelist": "test-node01",
            "start_time": "2025-09-21T10:00:00Z",
            "end_time": "2025-09-21T10:05:00Z"
        },
        "env": {"binary_sha256": "sha256-hash-value"},
        "hpl": {
            "N": 1000, "NB": 256, "P": 2, "Q": 2,
            "time_sec": 123.45, "gflops": 543.21
        },
        "nonce": "some-random-nonce-string",
        "ts": int(time.time())
    }

def calculate_hmac(payload: dict, secret: str) -> str:
    """計算 payload 的 HMAC-SHA256 簽名"""
    payload_bytes = json.dumps(payload, separators=(',', ':')).encode('utf-8')
    secret_bytes = secret.encode('utf-8')
    return hmac.new(secret_bytes, payload_bytes, hashlib.sha256).hexdigest()

# --- 測試案例 ---

def test_ingest_hpl_success(client: TestClient, db_session: Session):
    """
    測試案例 1: 成功的請求
    - 檢查 API 是否回傳 200 OK
    - 檢查資料是否正確寫入資料庫
    """
    payload = get_valid_payload()
    signature = calculate_hmac(payload, CLUSTER_SECRET)
    headers = {
        'X-Cluster-ID': CLUSTER_ID,
        'Authorization': f'HMAC {signature}'
    }

    # 1. 發送請求
    response = client.post("/api/v1/ingest/hpl", json=payload, headers=headers)

    # 2. 驗證回應
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert data["job_id"] == payload["job"]["job_id"]

    # 3. 驗證資料庫
    db_job = db_session.query(models.Job).filter(models.Job.job_id == "987654").first()
    assert db_job is not None
    assert db_job.username == "testuser"
    assert db_job.run is not None
    assert db_job.run.hpl_metric is not None
    assert db_job.run.hpl_metric.gflops == 543.21

def test_ingest_hpl_invalid_signature(client: TestClient):
    """
    測試案例 2: 無效的 HMAC 簽名
    - 檢查 API 是否回傳 403 Forbidden
    """
    payload = get_valid_payload()
    # 使用錯誤的 secret 計算簽名
    wrong_signature = calculate_hmac(payload, "this-is-a-wrong-secret")
    headers = {
        'X-Cluster-ID': CLUSTER_ID,
        'Authorization': f'HMAC {wrong_signature}'
    }

    response = client.post("/api/v1/ingest/hpl", json=payload, headers=headers)

    assert response.status_code == 403
    assert response.json()["detail"] == "Signature mismatch"

def test_ingest_hpl_invalid_cluster_id(client: TestClient):
    """
    測試案例 3: 無效的叢集 ID
    - 檢查 API 是否回傳 401 Unauthorized
    """
    payload = get_valid_payload()
    signature = calculate_hmac(payload, CLUSTER_SECRET)
    headers = {
        # 使用一個未註冊的 Cluster ID
        'X-Cluster-ID': "unknown-cluster",
        'Authorization': f'HMAC {signature}'
    }
    
    response = client.post("/api/v1/ingest/hpl", json=payload, headers=headers)

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid Cluster ID"

def test_ingest_hpl_replay_attack(client: TestClient):
    """
    測試案例 4: 重放攻擊 (使用過期的 timestamp)
    - 檢查 API 是否回傳 400 Bad Request
    """
    payload = get_valid_payload()
    # 將 timestamp 設定為 10 分鐘前
    payload["ts"] = int(time.time()) - 600
    
    signature = calculate_hmac(payload, CLUSTER_SECRET)
    headers = {
        'X-Cluster-ID': CLUSTER_ID,
        'Authorization': f'HMAC {signature}'
    }

    response = client.post("/api/v1/ingest/hpl", json=payload, headers=headers)

    assert response.status_code == 400
    assert "Timestamp out of valid time window" in response.json()["detail"]