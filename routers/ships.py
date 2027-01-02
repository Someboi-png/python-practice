import logging
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from auth import get_current_user
from db import get_db
from models import Port, User
from models import Ship as ShipModel
from schemas import ShipByCountryResponse, ShipCreate, ShipResponse, ShipUpdate

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/ships", tags=["Ships"])

@router.get("", response_model=list[ShipResponse])
async def get_ships(
    ship_type: Literal["ordinary", "cargo", "passenger"] | None = None,
    flag: str | None = None,
    db: AsyncSession = Depends(get_db),
    sort_by: Literal["name", "speed", "year"] = "name",
    descending: bool = False,
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user)
):
    query = select(ShipModel)

    if ship_type is not None:
        query = query.where(ShipModel.type == ship_type)

    if flag is not None:
        query = query.where(ShipModel.flag == flag)

    sort_column = getattr(ShipModel, sort_by)

    if descending:
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())

    query = query.offset(offset).limit(limit)

    try:
        result = await db.execute(query)
        ships = result.scalars().all()

    except SQLAlchemyError:
        logger.exception("Ошибка базы данных при получении списка судов")
        raise HTTPException(
            status_code=500,
            detail="Ошибка базы данных при получении списка судов"
        )

    return ships

@router.get("/{ship_name}", response_model=ShipResponse)
async def get_ship(
    ship_name: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        result = await db.execute(
            select(ShipModel).where(
                ShipModel.name.ilike(ship_name)
            )
        )
        ship = result.scalars().first()

    except SQLAlchemyError:
        logger.exception("Ошибка базы данных при поиске судна")
        raise HTTPException(
            status_code=500,
            detail="Ошибка базы данных при поиске судна"
        )

    if ship is None:
        raise HTTPException(status_code=404, detail="Судно не найдено")

    return ship

@router.post("", response_model=ShipResponse, status_code=201)
async def add_ship(
    ship: ShipCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not ship.name.strip():
        raise HTTPException(
            status_code=400,
            detail="Название судна не может быть пустым"
        )

    result = await db.execute(
        select(ShipModel).where(
            ShipModel.name.ilike(ship.name)
        )
    )
    existing_ship = result.scalars().first()

    if existing_ship:
        raise HTTPException(
            status_code=409,
            detail="Судно с таким названием уже существует"
        )

    if ship.ship_type == "ordinary":
        new_ship = ShipModel(
            type="ordinary",
            name=ship.name,
            speed=ship.speed,
            year=ship.year,
            flag=ship.flag
        )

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

    try:
        db.add(new_ship)
        await db.commit()
        await db.refresh(new_ship)
        logger.info("Создано новое судно: %s", new_ship.name)

    except SQLAlchemyError:
        logger.exception("Ошибка базы данных при добавлении судна")
        await db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Ошибка базы данных при добавлении судна"
        )

    return new_ship

@router.delete("/{ship_name}")
async def delete_ship(
    ship_name: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(
        select(ShipModel).where(
            ShipModel.name.ilike(ship_name)
        )
    )
    ship = result.scalars().first()

    if ship is None:
        raise HTTPException(status_code=404, detail="Судно не найдено")

    try:
        await db.delete(ship)
        await db.commit()
        logger.info("Удалено судно: %s", ship.name)

    except SQLAlchemyError:
        logger.exception("Ошибка базы данных при удалении судна")
        await db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Ошибка базы данных при удалении судна"
        )

    return {"message": "Судно удалено"}

@router.patch("/{ship_name}", response_model=ShipResponse)
async def update_ship(
    ship_name: str,
    ship_update: ShipUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(
        select(ShipModel).where(
            ShipModel.name.ilike(ship_name)
        )
    )
    ship = result.scalars().first()

    if ship is None:
        raise HTTPException(status_code=404, detail="Судно не найдено")

    if "speed" in ship_update.model_fields_set:
        ship.speed = ship_update.speed

    if "flag" in ship_update.model_fields_set:
        ship.flag = ship_update.flag

    try:
        await db.commit()
        await db.refresh(ship)
        logger.info("Обновлено судно: %s", ship.name)

    except SQLAlchemyError:
        logger.exception("Ошибка базы данных при обновлении судна")
        await db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Ошибка базы данных при обновлении судна"
        )

    return ship

@router.get("/by-country/{country}", response_model=list[ShipByCountryResponse])
async def get_ships_by_country(
    country: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        query = (
            select(ShipModel)
            .options(selectinload(ShipModel.port))
            .join(Port)
            .where(Port.country.ilike(country))
        )

        result = await db.execute(query)
        ships = result.scalars().all()

    except SQLAlchemyError:
        logger.exception("Ошибка базы данных при поиске судов по стране")
        raise HTTPException(
            status_code=500,
            detail="Ошибка базы данных при поиске судов по стране"
        )

    return [
        {
            "id": ship.id,
            "name": ship.name,
            "type": ship.type,
            "speed": ship.speed,
            "year": ship.year,
            "flag": ship.flag,
            "port": ship.port.name,
            "country": ship.port.country
        }
        for ship in ships
    ]