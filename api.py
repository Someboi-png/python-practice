
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

logger = logging.getLogger(__name__)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    force=True,
)

from routers.auth import router as auth_router
from routers.ships import router as ships_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Fleet Management System API запущен")
    yield
    logger.info("Fleet Management System API остановлен")

app = FastAPI(
    title="Fleet Management System",
    lifespan=lifespan
)
app.include_router(auth_router)
app.include_router(ships_router)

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
    logger.info("Fleet Management System API запущен")
    return {"message": "Fleet Management System API"}


