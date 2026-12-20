
import pytest
import api

from fastapi.testclient import TestClient

from database import (
    create_table,
    add_ship,
    delete_ship,
    update_ship_speed,
    find_ship,
    get_sorted_fleet
)

from ships import CargoShip


client = TestClient(api.app)


# Отдельная база данных для каждого теста

@pytest.fixture(autouse=True)
def use_test_database(tmp_path, monkeypatch):
    db_name = str(tmp_path / "test_fleet.db")

    create_table(db_name)

    # Добавляем судно для теста поиска
    add_ship(
        CargoShip("Bianca", 33, 2007, "Metal Pipes"),
        db_name
    )

    # Подключаем API к тестовой базе
    monkeypatch.setattr(
        api,
        "find_ship",
        lambda name: find_ship(name, db_name)
    )

    monkeypatch.setattr(
        api,
        "get_sorted_fleet",
        lambda: get_sorted_fleet(db_name)
    )

    monkeypatch.setattr(
        api,
        "db_add_ship",
        lambda ship: add_ship(ship, db_name)
    )

    monkeypatch.setattr(
        api,
        "db_delete_ship",
        lambda name: delete_ship(name, db_name)
    )

    monkeypatch.setattr(
        api,
        "update_ship_speed",
        lambda name, speed: update_ship_speed(name, speed, db_name)
    )


def test_home():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Fleet Management System API"
    }


def test_get_ships():
    response = client.get("/ships")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_ship():
    response = client.get("/ships/Bianca")

    assert response.status_code == 200
    assert response.json()["name"] == "Bianca"


def test_get_ship_not_found():
    response = client.get("/ships/UnknownShip")

    assert response.status_code == 404
    assert response.json()["detail"] == "Судно не найдено"


def test_add_ship():
    response = client.post(
        "/ships",
        json={
            "name": "Test Ship",
            "speed": 20,
            "year": 2020,
            "ship_type": "ordinary"
        }
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Test Ship"


def test_add_cargo_ship():
    response = client.post(
        "/ships",
        json={
            "name": "Test Cargo",
            "speed": 18,
            "year": 2020,
            "ship_type": "cargo",
            "cargo": "Containers"
        }
    )

    assert response.status_code == 200
    assert response.json()["cargo"] == "Containers"


def test_add_passenger_ship():
    response = client.post(
        "/ships",
        json={
            "name": "Test Passenger",
            "speed": 25,
            "year": 2020,
            "ship_type": "passenger",
            "passengers": 1800
        }
    )

    assert response.status_code == 200
    assert response.json()["passengers"] == 1800


def test_add_duplicate_ship():
    client.post(
        "/ships",
        json={
            "name": "Test Duplicate",
            "speed": 20,
            "year": 2020,
            "ship_type": "ordinary"
        }
    )

    response = client.post(
        "/ships",
        json={
            "name": "Test Duplicate",
            "speed": 25,
            "year": 2021,
            "ship_type": "ordinary"
        }
    )

    assert response.status_code == 409


def test_update_ship():
    client.post(
        "/ships",
        json={
            "name": "Test Update",
            "speed": 20,
            "year": 2020,
            "ship_type": "ordinary"
        }
    )

    response = client.put(
        "/ships/Test Update",
        json={"speed": 35}
    )

    assert response.status_code == 200
    assert response.json()["speed"] == 35


def test_delete_ship():
    client.post(
        "/ships",
        json={
            "name": "Test Delete",
            "speed": 20,
            "year": 2020,
            "ship_type": "ordinary"
        }
    )

    response = client.delete("/ships/Test Delete")

    assert response.status_code == 200
    assert response.json()["message"] == "Судно удалено"

    check = client.get("/ships/Test Delete")
    assert check.status_code == 404


def test_update_ship_not_found():
    response = client.put(
        "/ships/UnknownShip",
        json={"speed": 25}
    )

    assert response.status_code == 404


def test_delete_ship_not_found():
    response = client.delete("/ships/UnknownShip")

    assert response.status_code == 404


def test_add_ship_invalid_speed():
    response = client.post(
        "/ships",
        json={
            "name": "Invalid Ship",
            "speed": 100,
            "year": 2020,
            "ship_type": "ordinary"
        }
    )

    assert response.status_code == 422


def test_add_ship_invalid_type():
    response = client.post(
        "/ships",
        json={
            "name": "Invalid Type",
            "speed": 20,
            "year": 2020,
            "ship_type": "submarine"
        }
    )

    assert response.status_code == 422


def test_add_ship_invalid_passengers():
    response = client.post(
        "/ships",
        json={
            "name": "Invalid Passenger",
            "speed": 20,
            "year": 2020,
            "ship_type": "passenger",
            "passengers": -100
        }
    )

    assert response.status_code == 422
