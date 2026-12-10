import asyncio
import os
import sys
from unittest.mock import patch
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.abspath("."))

from backend.app.main import app
from backend.app.config.settings import settings

client = TestClient(app)

def test_routes():
    print("==========================================")
    print("FastAPI Auth Endpoints Audit Verification")
    print("==========================================")

    # 1. Non-existent user forgot password test
    print("\n[Route Test 1] POST /api/v1/auth/forgot-password with non-existent email...")
    res = client.post("/api/v1/auth/forgot-password", json={"email": "nonexistent.user.123987@infosys.com"})
    assert res.status_code == 404, f"Expected 404, got {res.status_code}: {res.text}"
    print(f"[OK] 404 returned correctly for missing user: {res.json()}")

    # 2. Forgotten password with unconfigured SMTP
    print("\n[Route Test 2] POST /api/v1/auth/forgot-password with unconfigured SMTP...")
    settings.SMTP_HOST = None
    res = client.post("/api/v1/auth/forgot-password", json={"email": "admin@infosys.com"})
    assert res.status_code == 500, f"Expected 500, got {res.status_code}: {res.text}"
    assert "SMTP configuration is incomplete" in res.json()["detail"]
    print(f"[OK] 500 returned with explicit error message when SMTP missing: {res.json()['detail']}")

    # 3. Invalid token reset-password test
    print("\n[Route Test 3] POST /api/v1/auth/reset-password with invalid token...")
    res = client.post("/api/v1/auth/reset-password", json={"token": "invalid-token-string", "new_password": "NewSecret123!"})
    assert res.status_code == 400, f"Expected 400, got {res.status_code}: {res.text}"
    print(f"[OK] 400 returned correctly for invalid token: {res.json()['detail']}")

    print("\n==========================================")
    print("ALL ROUTE TESTS PASSED SUCCESSFULLY!")
    print("==========================================")

if __name__ == "__main__":
    test_routes()
