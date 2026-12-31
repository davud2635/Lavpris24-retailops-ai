from fastapi.testclient import TestClient

from app.database import init_db, query_inventory
from app.guardrails import sanitize_input
from app.main import app

client = TestClient(app)

def test_gdpr_masking():
    clean, had_pii = sanitize_input("Ring til 123456-7890 eller skriv til kontakt@lavpris24.dk")
    assert had_pii is True
    assert "[REDACTED_CPR]" in clean
    assert "[REDACTED_EMAIL]" in clean

def test_erp_sql_high_waste():
    init_db()
    rows = query_inventory(min_waste_pct=5.0)
    skus = [r["sku"] for r in rows]
    assert "SKU-102" in skus
    assert "SKU-104" in skus

def test_health_endpoint():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}