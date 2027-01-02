import asyncio
from sqlalchemy import select

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

import api
from auth import create_access_token, hash_password
from db import get_db
from models import Base, Port, User
from models import Ship as ShipModel

client = TestClient(api.app)


# Отдельная база данных для каждого теста

@pytest.fixture(autouse=True)
def use_test_database(tmp_path):
    test_db_path = tmp_path / "test_fleet.db"

    test_engine = create_async_engine(
        f"sqlite+aiosqlite:///{test_db_path.as_posix()}",
        poolclass=NullPool
    )

    TestingSessionLocal = async_sessionmaker(
        bind=test_engine,
        class_=AsyncSession,
        expire_on_commit=False
    )

    async def setup_database():
        async with test_engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    asyncio.run(setup_database())

    async def override_get_db():
        async with TestingSessionLocal() as db:
            yield db

    # Ключевая строка — подключаем тестовую БД
    api.app.dependency_overrides[get_db] = override_get_db

    async def setup_test_data():
        async with TestingSessionLocal() as db:
            test_user = User(
                username="test_user",
                hashed_password=hash_password("test123")
            )
            db.add(test_user)

            port = Port(
                name="Rotterdam",
                country="Netherlands"
            )

            ship = ShipModel(
                type="cargo",
                name="Bianca",
                speed=33,
                year=2007,
                cargo="Metal Pipes",
                port=port
            )
            db.add(ship)

            second_ship = ShipModel(
                type="passenger",
                name="Elena",
                speed=22,
                year=2003,
                passengers=150
            )
            db.add(second_ship)

            await db.commit()

            token = create_access_token({"sub": "test_user"})
            client.headers = {"Authorization": f"Bearer {token}"}

    asyncio.run(setup_test_data())

    yield TestingSessionLocal

    api.app.dependency_overrides.clear()
    asyncio.run(test_engine.dispose())

def test_home():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Fleet Management System API"
    }


def test_get_ships_by_type():
    response = client.get("/ships?ship_type=cargo")

    assert response.status_code == 200
    assert all(ship["type"] == "cargo" for ship in response.json())

def test_get_ships_by_flag():
    response = client.get("/ships?flag=Liberia")

    assert response.status_code == 200
    assert all(ship["flag"] == "Liberia" for ship in response.json()) 

def test_get_ships_by_speed():
    response = client.get("/ships?sort_by=speed")

    assert response.status_code == 200

    speeds = [ship["speed"] for ship in response.json()]
    assert speeds == sorted(speeds) 

def test_get_ships_by_speed_descending():
    response = client.get("/ships?sort_by=speed&descending=true")

    assert response.status_code == 200

    speeds = [ship["speed"] for ship in response.json()]
    assert speeds == sorted(speeds, reverse=True)       

def test_get_ships_by_type_and_flag():
    response = client.get("/ships?ship_type=ordinary&flag=Liberia")

    assert response.status_code == 200
    assert all(
        ship["type"] == "ordinary" and ship["flag"] == "Liberia"
        for ship in response.json()
    )  

def test_get_ships_invalid_type():
    response = client.get("/ships?ship_type=submarine")

    assert response.status_code == 422         


def test_get_ship():
    response = client.get("/ships/Bianca")

    assert response.status_code == 200
    assert response.json()["name"] == "Bianca"

def test_get_ships_by_country():
    response = client.get("/ships/by-country/Netherlands")

    assert response.status_code == 200

    ships = response.json()

    assert len(ships) == 1
    assert ships[0]["name"] == "Bianca"
    assert ships[0]["port"] == "Rotterdam"
    assert ships[0]["country"] == "Netherlands"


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

    assert response.status_code == 201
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

    assert response.status_code == 201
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

    assert response.status_code == 201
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

    response = client.patch(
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
    response = client.patch(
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

def test_get_ships_without_token():
    response = client.get(
        "/ships",
        headers={"Authorization": "Bearer invalid_token"}
    )

    assert response.status_code == 401

def test_register_user(use_test_database):
    response = client.post(
        "/register",
        json={
            "username": "new_user",
            "password": "password123"
        }
    )

    assert response.status_code == 201
    assert response.json()["username"] == "new_user"
    assert "password" not in response.json()

    async def get_registered_user():
        async with use_test_database() as db:
            result = await db.execute(
                select(User).where(User.username == "new_user")
            )
            return result.scalars().first()

    user = asyncio.run(get_registered_user())

    assert user is not None
    assert user.hashed_password != "password123"

    login_response = client.post(
        "/login",
        data={
            "username": "new_user",
            "password": "password123"
        }
    )

    assert login_response.status_code == 200
    assert "access_token" in login_response.json()

def test_register_duplicate_user():
    response = client.post(
        "/register",
        json={
            "username": "test_user",
            "password": "password123"
        }
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Пользователь уже существует"

def test_login_wrong_password():
    response = client.post(
        "/login",
        data={
            "username": "test_user",
            "password": "wrong_password"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Неверный логин или пароль"

def test_login_unknown_user():
    response = client.post(
        "/login",
        data={
            "username": "unknown_user",
            "password": "password123"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Неверный логин или пароль"

def test_create_ship_with_blank_name():
    response = client.post(
        "/ships",
        json={
            "name": "   ",
            "speed": 20,
            "year": 2020,
            "ship_type": "ordinary"
        }
    )

    assert response.status_code == 422

def test_create_ship_with_blank_flag():
    response = client.post(
        "/ships",
        json={
            "name": "Test Flag",
            "speed": 20,
            "year": 2020,
            "flag": "   ",
            "ship_type": "ordinary"
        }
    )

    assert response.status_code == 422

def test_update_ship_with_blank_flag():
    response = client.patch(
        "/ships/Flag Test",
        json={"flag": "   "}
    )

    assert response.status_code == 422

def test_create_cargo_ship_with_blank_cargo():
    response = client.post(
        "/ships",
        json={
            "name": "Test Cargo",
            "speed": 20,
            "year": 2020,
            "ship_type": "cargo",
            "cargo": "   "
        }
    )

    assert response.status_code == 422

def test_create_cargo_ship_without_cargo():
    response = client.post(
        "/ships",
        json={
            "name": "Test Cargo Empty",
            "speed": 20,
            "year": 2020,
            "ship_type": "cargo"
        }
    )

    assert response.status_code == 400

def test_create_passenger_ship_without_passengers():
    response = client.post(
        "/ships",
        json={
            "name": "Test Passenger Empty",
            "speed": 20,
            "year": 2020,
            "ship_type": "passenger"
        }
    )

    assert response.status_code == 400

def test_create_passenger_ship_with_zero_passengers():
    response = client.post(
        "/ships",
        json={
            "name": "Test Passenger Zero",
            "speed": 20,
            "year": 2020,
            "ship_type": "passenger",
            "passengers": 0
        }
    )

    assert response.status_code == 422

def test_create_ship_with_negative_speed():
    response = client.post(
        "/ships",
        json={
            "name": "Test Negative Speed",
            "speed": -10,
            "year": 2020,
            "ship_type": "ordinary"
        }
    )

    assert response.status_code == 422

def test_get_ship_unauthorized():
    response = client.get(
        "/ships/Bianca",
        headers={"Authorization": ""}
    )

    assert response.status_code == 401

def test_get_ships_pagination():
    response = client.get("/ships?limit=2&offset=0")

    assert response.status_code == 200
    assert len(response.json()) == 2    

def test_get_ships_invalid_limit():
    response = client.get("/ships?limit=0")

    assert response.status_code == 422    