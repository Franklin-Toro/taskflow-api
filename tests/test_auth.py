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

def registrar(client, email="test@correo.com", password="ClaveDePrueba123"):
        return client.post("/usuarios", json={
            "nombre": "Test",
            "email": email,
            "password": password,
        })

def test_login_con_clave_incorrecta(client):
        registrar(client)
        r = client.post("/login", data={
            "username": "test@correo.com",
            "password": "otra-clave",
        })
        assert r.status_code == 401

def test_correo_repetido(client):
        r1 = registrar(client)
        r2 = registrar(client)
        assert r1.status_code == 200
        assert r2.status_code == 409

def test_tareas_sin_token(client):
        r = client.get("/tareas")
        assert r.status_code == 401