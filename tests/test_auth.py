def test_registro_y_login(client):
    r = client.post("/usuarios", json={
        "nombre": "Test",
        "email": "test@correo.com",
        "password": "ClaveDePrueba123",
    })
    assert r.status_code == 200
    assert "password_hash" not in r.json()

    r = client.post("/login", data={
        "username": "test@correo.com",
        "password": "ClaveDePrueba123",
    })
    assert r.status_code == 200
    assert "access_token" in r.json()