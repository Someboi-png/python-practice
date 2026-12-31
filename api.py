
from fastapi import FastAPI

from routers.auth import router as auth_router
from routers.ships import router as ships_router

app = FastAPI(title="Fleet Management System")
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
    return {"message": "Fleet Management System API"}


