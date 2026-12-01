from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_api_starts():
    response = client.get("/docs")
    assert response.status_code == 200


def test_invalid_journey_date():
    response = client.get(
        "/trains/search",
        params={
            "source_station_id": 1,
            "destination_station_id": 2,
            "journey_date": "invalid-date"
        }
    )

    assert response.status_code == 400
    assert "Invalid journey date" in response.json()["detail"]


def test_same_source_and_destination():
    response = client.get(
        "/trains/search",
        params={
            "source_station_id": 1,
            "destination_station_id": 1,
            "journey_date": "2026-12-20"
        }
    )

    assert response.status_code == 400
    assert "cannot be the same" in response.json()["detail"]
def test_source_station_not_found():
    response = client.get(
        "/trains/search",
        params={
            "source_station_id": 999,
            "destination_station_id": 2,
            "journey_date": "2026-12-20"
        }
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Source station not found"


def test_destination_station_not_found():
    response = client.get(
        "/trains/search",
        params={
            "source_station_id": 1,
            "destination_station_id": 999,
            "journey_date": "2026-12-20"
        }
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Destination station not found"    