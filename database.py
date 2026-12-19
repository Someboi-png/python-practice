from ships import Ship, CargoShip, PassengerShip
import sqlite3


def create_table(db_name="fleet_database.db"):
    connection = sqlite3.connect(db_name)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS ships (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT NOT NULL,
            name TEXT NOT NULL,
            speed REAL NOT NULL,
            year INTEGER NOT NULL,
            cargo TEXT,
            passengers INTEGER
        )
    """)

    connection.commit()
    connection.close()

def add_ship(ship, db_name="fleet_database.db"):
    connection = sqlite3.connect(db_name)

    if isinstance(ship, CargoShip):
        ship_type = "cargo"
        cargo = ship.cargo
        passengers = None

    elif isinstance(ship, PassengerShip):
        ship_type = "passenger"
        cargo = None
        passengers = ship.passengers

    else:
        ship_type = "ship"
        cargo = None
        passengers = None

    connection.execute("""
        INSERT INTO ships (type, name, speed, year, cargo, passengers)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (ship_type, ship.name, ship.speed, ship.year, cargo, passengers))

    connection.commit()
    connection.close()

def get_ships(db_name="fleet_database.db"):
    connection = sqlite3.connect(db_name)
    cursor = connection.execute("SELECT * FROM ships")

    rows = cursor.fetchall()
    connection.close()

    return rows

def rows_to_objects(rows):
    fleet = []

    for row in rows:
        ship_id, ship_type, name, speed, year, cargo, passengers = row

        if ship_type == "ship":
            ship = Ship(name, speed, year)

        elif ship_type == "cargo":
            ship = CargoShip(name, speed, year, cargo)


        elif ship_type == "passenger":
            ship = PassengerShip(name, speed, year, passengers)

        else:
            continue

        fleet.append(ship)

    return fleet


def load_fleet_from_db(db_name="fleet_database.db"):
    rows = get_ships(db_name)
    fleet = rows_to_objects(rows)
    return fleet

def delete_ship(name, db_name="fleet_database.db"):
    connection = sqlite3.connect(db_name)

    connection.execute(
        "DELETE FROM ships WHERE LOWER(name) = LOWER(?)",
        (name,)
    )

    connection.commit()
    connection.close()

def update_ship_speed(name, new_speed, db_name="fleet_database.db"):
    connection = sqlite3.connect(db_name)

    connection.execute(
        "UPDATE ships SET speed = ? WHERE LOWER(name) = LOWER(?)",
        (new_speed, name)
    )

    connection.commit()
    connection.close()

def get_fleet_stats(db_name="fleet_database.db"):
    connection = sqlite3.connect(db_name)

    cursor = connection.execute("""
        SELECT
            COUNT(*),
            SUM(CASE WHEN type = 'cargo' THEN 1 ELSE 0 END),
            SUM(CASE WHEN type = 'passenger' THEN 1 ELSE 0 END)
        FROM ships
    """)

    result = cursor.fetchone()
    connection.close()

    return result

def find_ship(name, db_name="fleet_database.db"):
    connection = sqlite3.connect(db_name)

    cursor = connection.execute(
        "SELECT * FROM ships WHERE LOWER(name) = LOWER(?)",
        (name,)
    )

    row = cursor.fetchone()
    connection.close()

    if row is None:
        return None

    return rows_to_objects([row])[0]

def get_sorted_fleet(db_name="fleet_database.db"):
    connection = sqlite3.connect(db_name)

    cursor = connection.execute(
        "SELECT * FROM ships ORDER BY name ASC"
    )

    rows = cursor.fetchall()
    connection.close()

    return rows_to_objects(rows)