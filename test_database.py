from database import create_table, add_ship, load_fleet_from_db, delete_ship, update_ship_speed, get_sorted_fleet
from ships import Ship, CargoShip, PassengerShip
from database import find_ship
from database import get_fleet_stats

def test_delete_ship(tmp_path):
    db_name = str(tmp_path / "test_fleet.db")

    create_table(db_name)  # Добавь эту строку

    ship = Ship("Elena", 22, 2003)
    add_ship(ship, db_name)

    from database import delete_ship
    delete_ship("Elena", db_name)

    fleet = load_fleet_from_db(db_name)

    assert len(fleet) == 0


def test_update_ship_speed(tmp_path):
    db_name = str(tmp_path / "test_fleet.db")
    create_table(db_name)

    ship = Ship("Baltic Sea", 14, 2020)
    add_ship(ship, db_name)

    update_ship_speed("Baltic Sea", 25, db_name)

    fleet = load_fleet_from_db(db_name)

    assert fleet[0].speed == 25

def test_find_ship(tmp_path):
    db_name = str(tmp_path / "test_fleet.db")
    create_table(db_name)

    ship = Ship("Baltic Sea", 14, 2020)
    add_ship(ship, db_name)

    assert ship is not None
    assert ship.name == "Baltic Sea"
    assert ship.speed == 14

def test_fleet_stats(tmp_path):
    db_name = str(tmp_path / "test_fleet.db")
    create_table(db_name)

    add_ship(Ship("Elena", 22, 2003), db_name)
    add_ship(CargoShip("Bianca", 33, 2007, "Metal"), db_name)
    add_ship(PassengerShip("Titanic", 32, 1999, 2650), db_name)

    stats = get_fleet_stats(db_name)

    assert stats[0] == 3
    assert stats[1] == 1
    assert stats[2] == 1

def test_add_ship(tmp_path):
    db_name = str(tmp_path / "test_fleet.db")
    create_table(db_name)

    ship = Ship("Baltic Sea", 14, 2020)
    add_ship(ship, db_name)

    fleet = load_fleet_from_db(db_name)

    assert len(fleet) == 1
    assert fleet[0].name == "Baltic Sea"
    assert fleet[0].speed == 14

def test_find_ship_not_found(tmp_path):
    db_name = str(tmp_path / "test_fleet.db")
    create_table(db_name)

    ship = find_ship("Unknown Ship", db_name)

    assert ship is None

def test_delete_ship_not_found(tmp_path):
    db_name = str(tmp_path / "test_fleet.db")
    create_table(db_name)

    delete_ship("Unknown Ship", db_name)

    fleet = load_fleet_from_db(db_name)

    assert len(fleet) == 0

def test_update_ship_speed_not_found(tmp_path):
    db_name = str(tmp_path / "test_fleet.db")
    create_table(db_name)

    update_ship_speed("Unknown Ship", 25, db_name)

    fleet = load_fleet_from_db(db_name)

    assert len(fleet) == 0

def test_find_ship_case_insensitive(tmp_path):
    db_name = str(tmp_path / "test_fleet.db")
    create_table(db_name)

    add_ship(Ship("Baltic Sea", 14, 2020), db_name)

    ship = find_ship("baltic sea", db_name)

    assert ship is not None
    assert ship.name == "Baltic Sea"

def test_delete_ship_case_insensitive(tmp_path):
    db_name = str(tmp_path / "test_fleet.db")
    create_table(db_name)

    add_ship(Ship("Baltic Sea", 14, 2020), db_name)

    delete_ship("baltic sea", db_name)

    fleet = load_fleet_from_db(db_name)

    assert len(fleet) == 0

def test_update_speed_case_insensitive(tmp_path):
    db_name = str(tmp_path / "test_fleet.db")
    create_table(db_name)

    add_ship(Ship("Baltic Sea", 14, 2020), db_name)

    update_ship_speed("baltic sea", 25, db_name)

    ship = find_ship("Baltic Sea", db_name)

    assert ship is not None
    assert ship.speed == 25

def test_load_all_ship_types(tmp_path):
    db_name = str(tmp_path / "test_fleet.db")
    create_table(db_name)

    add_ship(Ship("Elena", 22, 2003), db_name)
    add_ship(CargoShip("Bianca", 33, 2007, "Metal"), db_name)
    add_ship(PassengerShip("Titanic", 32, 1999, 2650), db_name)

    fleet = load_fleet_from_db(db_name)

    assert len(fleet) == 3
    assert isinstance(fleet[0], Ship)
    assert isinstance(fleet[1], CargoShip)
    assert isinstance(fleet[2], PassengerShip)

def test_sorted_fleet(tmp_path):
    db_name = str(tmp_path / "test_fleet.db")
    create_table(db_name)

    add_ship(Ship("Titanic", 20, 1999), db_name)
    add_ship(Ship("Aurora", 25, 2005), db_name)
    add_ship(Ship("Baltic", 18, 2010), db_name)

    fleet = get_sorted_fleet(db_name)

    assert fleet[0].name == "Aurora"
    assert fleet[1].name == "Baltic"
    assert fleet[2].name == "Titanic"