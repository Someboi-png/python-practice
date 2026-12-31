from ships import CargoShip, PassengerShip, Ship


def test_cargo_ship_creation():
    ship = CargoShip("Asia Ruby", 12, 2015, "Wheat")

    assert ship.name == "Asia Ruby"
    assert ship.cargo == "Wheat"

def test_ship_creation():
    ship = Ship("Baltic Sea", 14, 2020)

    assert ship.name == "Baltic Sea"
    assert ship.speed == 14
    assert ship.year == 2020

def test_passenger_ship_creation():
    ship = PassengerShip("Ocean Star", 15, 2018, 1200)

    assert ship.name == "Ocean Star"
    assert ship.passengers == 1200

def test_cargo_ship_inheritance():
    ship = CargoShip("Asia Ruby", 12, 2015, "Wheat")

    assert isinstance(ship, Ship)

def test_passenger_ship_inheritance():
    ship = PassengerShip("Ocean Star", 15, 2018, 1200)

    assert isinstance(ship, Ship)

def test_ship_show_info(capsys):
    ship = Ship("Baltic Sea", 14, 2020)
    ship.show_info()

    output = capsys.readouterr()

    assert "Baltic Sea" in output.out
    assert "14" in output.out
    assert "2020" in output.out

def test_cargo_ship_show_info(capsys):
    ship = CargoShip("Asia Ruby", 12, 2015, "Wheat")
    ship.show_info()

    output = capsys.readouterr()

    assert "Asia Ruby" in output.out
    assert "Wheat" in output.out

def test_passenger_ship_show_info(capsys):
    ship = PassengerShip("Ocean Star", 15, 2018, 1200)
    ship.show_info()

    output = capsys.readouterr()

    assert "Ocean Star" in output.out
    assert "1200" in output.out

def test_change_ship_speed():
    ship = Ship("Baltic Sea", 14, 2020)

    ship.speed = 20

    assert ship.speed == 20

def test_ships_are_independent():
    ship1 = Ship("Baltic Sea", 14, 2020)
    ship2 = Ship("Elena", 22, 2003)

    ship1.speed = 30

    assert ship1.speed == 30
    assert ship2.speed == 22