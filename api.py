from typing import Literal
from sqlalchemy.orm import Session
from fastapi import Depends, Query
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.exc import SQLAlchemyError

from db import get_db
from models import Ship as ShipModel, Port, User

from fastapi import FastAPI, HTTPException
from schemas import ShipCreate, ShipUpdate, ShipResponse, ShipByCountryResponse, UserCreate, UserResponse, UserLogin
from auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user
)

app = FastAPI(title="Fleet Management System")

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

@app.get("/ships", response_model=list[ShipResponse])
def get_ships(
    ship_type: Literal["ordinary", "cargo", "passenger"] | None = None,
    flag: str | None = None,
    db: Session = Depends(get_db),
    sort_by: Literal["name", "speed", "year"] = "name",
    descending: bool = False,
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user)
):
    query = db.query(ShipModel)

    if ship_type is not None:
        query = query.filter(ShipModel.type == ship_type)

    if flag is not None:
        query = query.filter(ShipModel.flag == flag)    

    sort_column = getattr(ShipModel, sort_by)

    if descending:
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())

    ships = query.offset(offset).limit(limit).all()

    return ships


# Найти судно

@app.get("/ships/{ship_name}", response_model=ShipResponse)
def get_ship(
    ship_name: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    ship = db.query(ShipModel).filter(
        ShipModel.name.ilike(ship_name)
    ).first()

    if ship is None:
        raise HTTPException(status_code=404, detail="Судно не найдено")

    return ship


# Добавить судно

@app.post("/ships", response_model=ShipResponse, status_code=201)
def add_ship(
    ship: ShipCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Проверяем название
    if not ship.name.strip():
        raise HTTPException(
            status_code=400,
            detail="Название судна не может быть пустым"
        )

    # Проверяем, нет ли судна с таким названием
    existing_ship = db.query(ShipModel).filter(
        ShipModel.name.ilike(ship.name)
    ).first()

    if existing_ship:
        raise HTTPException(
            status_code=409,
            detail="Судно с таким названием уже существует"
        )

    # Создаём обычное судно
    if ship.ship_type == "ordinary":
        new_ship = ShipModel(
            type="ordinary",
            name=ship.name,
            speed=ship.speed,
            year=ship.year,
            flag=ship.flag
        )

    # Создаём грузовое судно
    elif ship.ship_type == "cargo":
        if not ship.cargo or not ship.cargo.strip():
            raise HTTPException(
                status_code=400,
                detail="Для грузового судна необходимо указать cargo"
            )

        new_ship = ShipModel(
            type="cargo",
            name=ship.name,
            speed=ship.speed,
            year=ship.year,
            cargo=ship.cargo,
            flag=ship.flag
        )

    # Создаём пассажирское судно
    elif ship.ship_type == "passenger":
        if ship.passengers is None:
            raise HTTPException(
                status_code=400,
                detail="Необходимо указать количество пассажиров"
            )

        new_ship = ShipModel(
            type="passenger",
            name=ship.name,
            speed=ship.speed,
            year=ship.year,
            passengers=ship.passengers,
            flag=ship.flag
        )

    # Сохраняем судно в базе данных
    try:
        db.add(new_ship)
        db.commit()
        db.refresh(new_ship)

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Ошибка базы данных при добавлении судна"
        )

    return new_ship


# Удалить судно

@app.delete("/ships/{ship_name}")
def delete_ship(
    ship_name: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    ship = db.query(ShipModel).filter(
        ShipModel.name.ilike(ship_name)
    ).first()

    if ship is None:
        raise HTTPException(status_code=404, detail="Судно не найдено")

    db.delete(ship)
    db.commit()

    return {"message": "Судно удалено"}


# Изменить скорость судна

@app.patch("/ships/{ship_name}", response_model=ShipResponse)
def update_ship(
    ship_name: str,
    ship: ShipUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    existing_ship = db.query(ShipModel).filter(
        ShipModel.name.ilike(ship_name)
    ).first()

    if existing_ship is None:
        raise HTTPException(status_code=404, detail="Судно не найдено")

    if ship.speed is not None:
        existing_ship.speed = ship.speed

    if "flag" in ship.model_fields_set:
        existing_ship.flag = ship.flag

    db.commit()
    db.refresh(existing_ship)

    return existing_ship


# Найти суда по стране порта

@app.get("/ships/by-country/{country}", response_model=list[ShipByCountryResponse])
def get_ships_by_country(
    country: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    ships = db.query(ShipModel).join(Port).filter(
        Port.country.ilike(country)
    ).all()

    return [
        {
            "id": ship.id,
            "name": ship.name,
            "type": ship.type,
            "speed": ship.speed,
            "year": ship.year,
            "cargo": ship.cargo,
            "passengers": ship.passengers,
            "flag": ship.flag,
            "port": ship.port.name,
            "country": ship.port.country
        }
        for ship in ships
    ]

@app.post("/register", response_model=UserResponse, status_code=201)
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(
        User.username == user.username
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Пользователь уже существует"
        )

    new_user = User(
        username=user.username,
        hashed_password=hash_password(user.password)
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

@app.post("/login")
def login_user(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    existing_user = db.query(User).filter(
        User.username == form_data.username
    ).first()

    if not existing_user or not verify_password(
        form_data.password,
        existing_user.hashed_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Неверный логин или пароль"
        )

    token = create_access_token({"sub": existing_user.username})

    return {
        "access_token": token,
        "token_type": "bearer"
    }

