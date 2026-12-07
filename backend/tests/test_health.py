def test_health(client):
    response = client.get("/api/health")
    expected = {"status": "ok"}
    assert response.status_code == 200
    assert response.get_json() == expected


def test_health_foo_results_in_404(client):
    response = client.get("/api/health/foo")
    assert response.status_code == 404
    assert response.get_json() is not None


def test_boom_results_in_500(client_no_propagation):
    response = client_no_propagation.get("/boom")
    expected = {"error": "Internal server error", "message": "An error has occurred."}
    assert response.status_code == 500
    assert response.get_json() == expected
