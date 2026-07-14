# health router через TestClient, без внешних сервисов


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
