import pandas as pd
import pytest

from app.etl.scd2_logic import SCDType2Engine


@pytest.mark.asyncio
async def test_health_endpoint(client):
    resp = await client.get("/api/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "healthy"
    assert body["database"] == "connected"


@pytest.mark.asyncio
async def test_portfolio_stats_securities_history_and_export(client, db_session):
    engine = SCDType2Engine(db_session)
    sample = pd.DataFrame([
        {
            "SecurityId": "AM93THG",
            "VendorCode": "Moody's",
            "RatingType": "Long Term",
            "ExchangeCode": "NSE",
            "RatingDate": "2024-11-01",
            "RatingCode": "Aaa",
        },
        {
            "SecurityId": "AM93THG",
            "VendorCode": "S&P",
            "RatingType": "Long Term",
            "ExchangeCode": "NSE",
            "RatingDate": "2024-11-01",
            "RatingCode": "B-",
        },
        {
            "SecurityId": "AM93THG",
            "VendorCode": "Fitch",
            "RatingType": "Long Term",
            "ExchangeCode": "NSE",
            "RatingDate": "2024-11-01",
            "RatingCode": "C",
        },
    ])
    await engine.run_etl_batch(sample)

    stats_resp = await client.get("/api/stats")
    assert stats_resp.status_code == 200
    stats = stats_resp.json()
    assert stats["total_securities"] == 1
    assert stats["active_ratings"] == 3
    assert stats["avg_divergence_score"] == 20.0
    assert stats["anomalous_securities_count"] == 1

    sec_resp = await client.get("/api/securities?search=AM93")
    assert sec_resp.status_code == 200
    secs = sec_resp.json()
    assert len(secs) == 1
    assert secs[0]["divergence_score"] == 20
    assert len(secs[0]["current_ratings"]) == 3

    hist_resp = await client.get("/api/securities/AM93THG/history")
    assert hist_resp.status_code == 200
    assert len(hist_resp.json()) == 3

    missing_resp = await client.get("/api/securities/DOES_NOT_EXIST/history")
    assert missing_resp.status_code == 404

    analytics_resp = await client.get("/api/analytics")
    assert analytics_resp.status_code == 200
    assert analytics_resp.json()["initial_loads"] == 3

    logs_resp = await client.get("/api/logs")
    assert logs_resp.status_code == 200
    assert len(logs_resp.json()) == 3

    export_resp = await client.get("/api/export")
    assert export_resp.status_code == 200
    assert (
        export_resp.headers["content-type"]
        == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    assert len(export_resp.content) > 0
