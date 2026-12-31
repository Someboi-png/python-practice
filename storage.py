import json

from ships import CargoShip, PassengerShip, Ship

# ========== Преобразование объектов ==========

def ship_to_dict(ship):
    if isinstance(ship, CargoShip):
        return {
            "type": "cargo",
            "name": ship.name,
            "speed": ship.speed,
            "year": ship.year,
            "cargo": ship.cargo
        }

    elif isinstance(ship, PassengerShip):
        return {
            "type": "passenger",
            "name": ship.name,
            "speed": ship.speed,
            "year": ship.year,
            "passengers": ship.passengers
        }

    else:
        return {
            "type": "ship",
            "name": ship.name,
            "speed": ship.speed,
            "year": ship.year
        }


def dict_to_ship(data):
    if data["type"] == "ship":
        return Ship(data["name"], data["speed"], data["year"])

    elif data["type"] == "cargo":
        return CargoShip(
            data["name"], data["speed"], data["year"], data["cargo"]
        )

    elif data["type"] == "passenger":
        return PassengerShip(
            data["name"], data["speed"], data["year"], data["passengers"]
        )


def data_to_objects(fleet_data):
    fleet = []

    for data in fleet_data:
        ship = dict_to_ship(data)
        fleet.append(ship)

    return fleet

# ========== Сохранение и загрузка JSON ==========

def save_fleet(fleet):
    fleet_data = []

    for ship in fleet:
        fleet_data.append(ship_to_dict(ship))

    with open("fleet.json", "w", encoding="utf-8") as file:
        json.dump(fleet_data, file, ensure_ascii=False, indent=4)


def load_fleet():
    with open("fleet.json", "r", encoding="utf-8") as file:
        fleet_data = json.load(file)

    return data_to_objects(fleet_data)