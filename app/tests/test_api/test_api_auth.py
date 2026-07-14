"""API tests that run without any external services.

These replace the copied boilerplate that imported a non-existent
``fastapi_skeleton.core`` module and hit a non-existent
``/api/model/predict`` endpoint. They exercise the real health router
through a FastAPI TestClient.
"""


def test_ping_endpoint(test_client) -> None:
    response = test_client.get('/')
    assert response.status_code == 200
    assert response.json() == {'ping': 'pong'}


def test_healthcheck_endpoint(test_client) -> None:
    response = test_client.get('/health')
    assert response.status_code == 200
    assert response.json() == {'status': 'ok'}


def test_unknown_endpoint_returns_404(test_client) -> None:
    response = test_client.get('/this-route-does-not-exist')
    assert response.status_code == 404
