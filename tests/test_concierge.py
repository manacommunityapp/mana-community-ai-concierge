import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "UP"
    assert data["service"] == "mana-community-ai-concierge"

def test_chat_rag_swimming_pool_query():
    payload = {
        "resident_id": 101,
        "unit_number": "A-402",
        "community_id": 1,
        "message": "What are the swimming pool timings and is it open on Monday?"
    }
    response = client.post("/api/v1/ai/chat", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["intent_detected"] == "COMMUNITY_KNOWLEDGE_QUERY"
    assert "Swimming Pool" in data["reply"]
    assert "Clubhouse & Amenities Timings" in data["sources_referenced"]

def test_chat_file_plumbing_ticket_action():
    payload = {
        "resident_id": 102,
        "unit_number": "B-205",
        "community_id": 1,
        "message": "There is a severe tap leak in master bathroom, please send a plumber"
    }
    response = client.post("/api/v1/ai/chat", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["intent_detected"] == "FILE_MAINTENANCE_TICKET"
    assert data["action_taken"] is not None
    assert data["action_taken"]["action_name"] == "CREATE_WORK_ORDER"
    assert data["action_taken"]["status"] == "SUCCESS"
    assert "B-205" in data["reply"]

def test_chat_query_maintenance_dues():
    payload = {
        "resident_id": 103,
        "unit_number": "C-101",
        "community_id": 1,
        "message": "How much is my pending maintenance bill?"
    }
    response = client.post("/api/v1/ai/chat", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["intent_detected"] == "QUERY_DUES"
    assert data["action_taken"] is not None
    assert "₹4,250.00" in data["reply"]

def test_chat_book_badminton_court():
    payload = {
        "resident_id": 104,
        "unit_number": "D-304",
        "community_id": 1,
        "message": "Can I reserve a badminton court slot for tomorrow evening?"
    }
    response = client.post("/api/v1/ai/chat", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["intent_detected"] == "BOOK_AMENITY"
    assert data["action_taken"]["action_name"] == "RESERVE_AMENITY_SLOT"
    assert "Badminton Court" in data["reply"]


def test_chat_requires_service_auth_when_configured_or_in_prod(monkeypatch):
    from app.config import settings

    payload = {
        "resident_id": 104,
        "unit_number": "D-304",
        "community_id": 1,
        "message": "What are swimming pool timings?"
    }
    monkeypatch.setattr(settings, "environment", "production")
    monkeypatch.setattr(settings, "service_auth_secret", "top-secret")
    assert client.post("/api/v1/ai/chat", json=payload).status_code == 401
    assert client.post("/api/v1/ai/chat", json=payload, headers={"X-Service-Secret": "top-secret"}).status_code == 200


def test_health_intelligence_assist_requires_consent_and_cites_sources():
    denied_payload = {
        "resident_id": 104,
        "patient_id": "p-1",
        "patient_name": "Ananya",
        "ai_consent_acked": False,
        "question": "Explain my Vitamin D",
    }
    assert client.post("/api/v1/ai/health/assist", json=denied_payload).status_code == 403

    ok_payload = {
        "resident_id": 104,
        "patient_id": "p-1",
        "patient_name": "Ananya",
        "ai_consent_acked": True,
        "question": "Explain my Vitamin D change",
        "biomarkers": [
            {
                "biomarker_code": "VITAMIN_D",
                "biomarker_name": "25-Hydroxy Vitamin D",
                "numeric_value": 32,
                "unit": "ng/mL",
                "observed_date": "2026-12-20",
                "lab_name": "Metro Diagnostics",
                "reference_text": "30 - 100 ng/mL",
                "status_flag": "NORMAL",
            },
            {
                "biomarker_code": "VITAMIN_D",
                "biomarker_name": "25-Hydroxy Vitamin D",
                "numeric_value": 24,
                "unit": "ng/mL",
                "observed_date": "2026-09-15",
                "lab_name": "Metro Diagnostics",
                "reference_text": "30 - 100 ng/mL",
                "status_flag": "LOW",
            },
        ],
    }
    res = client.post("/api/v1/ai/health/assist", json=ok_payload)
    assert res.status_code == 200
    body = res.json()
    assert "32 ng/mL" in body["reply"]
    assert "Increased by 8 ng/mL" in body["reply"]
    assert len(body["sources"]) == 2
    assert "does not diagnose" in body["safety_notice"]
