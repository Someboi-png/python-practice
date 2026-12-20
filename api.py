
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Literal

from ships import Ship, CargoShip, PassengerShip

from database import (
    create_table,
    add_ship as db_add_ship,
    delete_ship as db_delete_ship,
    update_ship_speed,
    find_ship,
    get_sorted_fleet
)

app = FastAPI(title="Fleet Management System")

create_table()


# Модели данных

class ShipCreate(BaseModel):
    name: str = Field(min_length=1)
    speed: int = Field(gt=0, le=60)
    year: int = Field(ge=1900, le=2026)

    ship_type: Literal["ordinary", "cargo", "passenger"] = "ordinary"
    cargo: str | None = None
    passengers: int | None = Field(default=None, gt=0)


class ShipUpdate(BaseModel):
    speed: int = Field(gt=0, le=60)


# Преобразование судна в словарь

def ship_to_dict(ship):
    result = {
        "name": ship.name,
        "speed": ship.speed,
        "year": ship.year
    }

    if hasattr(ship, "cargo"):
        result["cargo"] = ship.cargo

    if hasattr(ship, "passengers"):
        result["passengers"] = ship.passengers

    return result


# Главная страница

@app.get("/")
def home():
    return {"message": "Fleet Management System API"}


# Получить весь флот

@app.get("/ships")
def get_ships():
    ships = get_sorted_fleet()

    result = []

    for ship in ships:
        result.append(ship_to_dict(ship))

    return result


# Найти судно

@app.get("/ships/{ship_name}")
def get_ship(ship_name: str):
    ship = find_ship(ship_name)

    if ship is None:
        raise HTTPException(
            status_code=404,
            detail="Судно не найдено"
        )

    return ship_to_dict(ship)


# Добавить судно

@app.post("/ships")
def add_ship(ship: ShipCreate):
    existing_ship = find_ship(ship.name)

    if not ship.name.strip():
        raise HTTPException(
            status_code=400,
            detail="Название судна не может быть пустым"
        )

    if existing_ship is not None:
        raise HTTPException(
            status_code=409,
            detail="Судно с таким названием уже существует"
        )

    if ship.ship_type == "ordinary":
        new_ship = Ship(
            ship.name,
            ship.speed,
            ship.year
        )

    elif ship.ship_type == "cargo":
        if not ship.cargo or not ship.cargo.strip():
            raise HTTPException(
                status_code=400,
                detail="Для грузового судна необходимо указать cargo"
            )

        new_ship = CargoShip(
            ship.name,
            ship.speed,
            ship.year,
            ship.cargo
        )

    elif ship.ship_type == "passenger":
        if ship.passengers is None:
            raise HTTPException(
                status_code=400,
                detail="Необходимо указать количество пассажиров"
            )

        new_ship = PassengerShip(
            ship.name,
            ship.speed,
            ship.year,
            ship.passengers
        )

    else:
        raise HTTPException(
            status_code=400,
            detail="Неизвестный тип судна"
        )

    db_add_ship(new_ship)

    return ship_to_dict(new_ship)


# Удалить судно

@app.delete("/ships/{ship_name}")
def delete_ship(ship_name: str):
    ship = find_ship(ship_name)

    if ship is None:
        raise HTTPException(
            status_code=404,
            detail="Судно не найдено"
        )

    db_delete_ship(ship_name)

    return {"message": "Судно удалено"}


# Изменить скорость судна

@app.put("/ships/{ship_name}")
def update_ship(ship_name: str, ship: ShipUpdate):
    existing_ship = find_ship(ship_name)

    if existing_ship is None:
        raise HTTPException(
            status_code=404,
            detail="Судно не найдено"
        )

    update_ship_speed(ship_name, ship.speed)

    updated_ship = find_ship(ship_name)

    return ship_to_dict(updated_ship)
