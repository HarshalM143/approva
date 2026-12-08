from fastapi.testclient import TestClient
from sqlalchemy import select
from app.main import app
from app.db import Session, Base, eng
from app.models import User
from app.security import hash_pwd

Base.metadata.drop_all(bind=eng)
Base.metadata.create_all(bind=eng)
with Session() as db:
    db.add_all([
        User(username="maya", email="maya@example.com", pwd=hash_pwd("Maya-pass-12345"), role="requester"),
        User(username="arun", email="arun@example.com", pwd=hash_pwd("Arun-pass-12345"), role="approver"),
        User(username="admin", email="admin@example.com", pwd=hash_pwd("Admin-pass-12345"), role="admin"),
        User(username="nina", email="nina@example.com", pwd=hash_pwd("Nina-pass-12345"), role="approver"),
    ])
    db.commit()

cli = TestClient(app)

def token(name, pwd):
    res = cli.post("/auth/login", json={"username": name, "password": pwd})
    assert res.status_code == 200, res.text
    return {"Authorization": f"Bearer {res.json()['access_token']}"}

def test_login_and_me():
    hdr = token("maya", "Maya-pass-12345")
    assert cli.get("/auth/me", headers=hdr).json()["role"] == "requester"
    assert cli.get("/ready").status_code == 200

def test_approval_flow_and_audit():
    hdr = token("maya", "Maya-pass-12345")
    res = cli.post("/requests", headers=hdr, json={
        "title": "Laptop reimbursement", "kind": "expense", "amount": 4000, "steps": ["arun", "nina"]})
    assert res.status_code == 201, res.text
    rid = res.json()["id"]
    arun = token("arun", "Arun-pass-12345")
    assert cli.post(f"/requests/{rid}/decision", headers=arun, json={"action": "approve"}).json()["status"] == "pending"
    nina = token("nina", "Nina-pass-12345")
    done = cli.post(f"/requests/{rid}/decision", headers=nina, json={"action": "approve", "note": "Verified"})
    assert done.status_code == 200 and done.json()["status"] == "approved"
    assert len(cli.get(f"/requests/{rid}/audit", headers=hdr).json()) == 3

def test_authorization_and_bad_chain():
    maya = token("maya", "Maya-pass-12345")
    arun = token("arun", "Arun-pass-12345")
    res = cli.post("/requests", headers=maya, json={"title": "Travel claim", "kind": "expense", "steps": ["arun"]})
    rid = res.json()["id"]
    assert cli.post(f"/requests/{rid}/decision", headers=maya, json={"action": "approve"}).status_code == 403
    assert cli.post("/requests", headers=maya, json={"title": "Self approval", "kind": "leave", "steps": ["maya"]}).status_code == 422
    assert cli.get(f"/requests/{rid}", headers=token("nina", "Nina-pass-12345")).status_code == 403
    assert cli.post(f"/requests/{rid}/decision", headers=arun, json={"action": "reject"}).json()["status"] == "rejected"

def test_invalid_login():
    assert cli.post("/auth/login", json={"username": "maya", "password": "wrong-password"}).status_code == 401
    assert cli.get("/requests").status_code == 403 or cli.get("/requests").status_code == 401


def test_password_hash_is_not_plaintext():
    from app.security import hash_pwd, check_pwd
    saved = hash_pwd("Long-test-password-123")
    assert saved != "Long-test-password-123"
    assert saved.startswith("scrypt$")
    assert check_pwd("Long-test-password-123", saved)
    assert not check_pwd("wrong-password", saved)


def test_production_rejects_example_secret():
    from app.config import Settings
    cfg = Settings(app_env="production", secret_key="GENERATE_A_UNIQUE_RANDOM_SECRET_OF_AT_LEAST_32_CHARACTERS")
    try:
        cfg.validate_runtime()
        assert False, "Expected weak example secret to be rejected"
    except RuntimeError:
        pass
