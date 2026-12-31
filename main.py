from database import (
    add_ship,
    create_table,
    delete_ship,
    find_ship,
    get_fleet_stats,
    get_sorted_fleet,
    load_fleet_from_db,
    update_ship_speed,
)
from ships import CargoShip, PassengerShip, Ship

create_table()
fleet = load_fleet_from_db()

print("Флот успешно загружен из SQLite.")

# ========== Начальный флот и загрузка ==========

initial_fleet = [
    Ship("Baltic Sea", 14, 2020),
    CargoShip("Asia Ruby", 12, 2015, "Wheat"),
    PassengerShip("Ocean Star", 15, 2018, 1200)
]

create_table()
fleet = load_fleet_from_db()

print("Флот успешно загружен из SQLite.")


# ========== Система управления флотом ==========

print("\n== СИСТЕМА УПРАВЛЕНИЯ ФЛОТОМ ==")

while True:
    print("\n1 - Показать весь флот")
    print("2 - Добавить обычное судно")
    print("3 - Добавить грузовое судно")
    print("4 - Добавить пассажирское судно")
    print("5 - Найти судно")
    print("6 - Удалить судно")
    print("7 - Изменить скорость")
    print("8 - Статистика флота")
    print("9 - Выход")

    choice = input("Какой пункт Вам необходимо выбрать?: ").strip()

    if choice == "1":
        fleet = get_sorted_fleet()

        if not fleet:
            print("Флот пуст.")
        else:
            print("\n--- Весь флот ---")
            for ship in fleet:
                ship.show_info()


    elif choice == "2":
        name = input("Название судна: ").strip()
        speed = int(input("Скорость: "))
        year = int(input("Год постройки: "))

        new_ship = Ship(name, speed, year)

        fleet.append(new_ship)
        add_ship(new_ship)

        print("Обычное судно добавлено и сохранено в SQLite.")

    elif choice == "3":
        name = input("Название судна: ").strip()
        speed = int(input("Скорость: "))
        year = int(input("Год постройки: "))
        cargo = input("Тип груза: ").strip()

        new_ship = CargoShip(name, speed, year, cargo)

        fleet.append(new_ship)
        add_ship(new_ship)

        print("Грузовое судно добавлено и сохранено в SQLite.")

    elif choice == "4":
        name = input("Название судна: ").strip()
        speed = int(input("Скорость: "))
        year = int(input("Год постройки: "))
        passengers = int(input("Количество пассажиров: "))

        new_ship = PassengerShip(name, speed, year, passengers)

        fleet.append(new_ship)
        add_ship(new_ship)

        print("Пассажирское судно добавлено и сохранено в SQLite.")

    elif choice == "5":
        name = input("Введите название судна для поиска: ").strip()
        ship = find_ship(name)

        if ship:
            ship.show_info()
        else:
            print("Судно не найдено.")


    elif choice == "6":
        name = input("Введите название судна для удаления: ").strip()
        found = False

        for ship in fleet[:]:
            if ship.name.lower() == name.lower():
                fleet.remove(ship)
                delete_ship(ship.name)
                found = True
                print(f"Судно «{ship.name}» удалено.")
                break

        if not found:
            print("Судно не найдено")

    elif choice == "7":
        name = input("Введите название судна: ").strip()
        new_speed = int(input("Введите новую скорость: "))

        if new_speed <= 0:
            print("Скорость должна быть больше нуля")
        else:
            found = False

            for ship in fleet:
                if ship.name.lower() == name.lower():
                    ship.speed = new_speed
                    update_ship_speed(ship.name, new_speed)
                    found = True
                    print(f"Скорость судна «{ship.name}» изменена на {new_speed} узлов.")
                    break

            if not found:
                print("Судно не найдено")

    elif choice == "8":
        total, cargo_count, passenger_count = get_fleet_stats()

        print("\n--- Статистика флота ---")
        print(f"Всего судов: {total}")
        print(f"Грузовых судов: {cargo_count}")
        print(f"Пассажирских судов: {passenger_count}")

    elif choice == "9":
        print("Выход из системы управления флотом.")
        break
