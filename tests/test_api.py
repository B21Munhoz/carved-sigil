from fastapi.testclient import TestClient

from carved_sigil.api.app import create_app
from carved_sigil.catalog.repository import CatalogRepository


def test_catalog_and_recognition_flow(tmp_path):
    client = TestClient(create_app(CatalogRepository(tmp_path / "test.sqlite3")))

    symbol_response = client.post("/symbols", json={"name": "Proteção"})
    assert symbol_response.status_code == 201
    symbol_id = symbol_response.json()["id"]

    vector = {"format_version": 1, "strokes": [[
        {"x": 0, "y": 0}, {"x": 1, "y": 0}, {"x": 1, "y": 1}
    ]]}
    variant_response = client.post(
        f"/symbols/{symbol_id}/variants",
        json={"name": "Variante A", "vector": vector},
    )
    assert variant_response.status_code == 201

    recognition_response = client.post("/recognitions", json={"vector": vector})
    assert recognition_response.status_code == 200
    body = recognition_response.json()
    assert body["status"] == "candidates_found"
    assert body["candidates"][0]["variant_name"] == "Variante A"
