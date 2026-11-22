stock = {"Rice": 50, "Flour": 30, "Sugar": 8, "Banana": 44}

while True:
    print("\n---Запасы на судне---")
    print("1 - Показать продукты. ")
    print("2 - Списать продукты. ")
    print("3 - Выход. ")

    choise = input("Какой пункт Вас интересует? ").strip()

    if choise == "1":
        print("\n--Текущие запасы--")
        for product, amount in stock.items():
            print(f"{product}: {amount} кг. ")

    elif choise == "2":
        name = input("Название продукта: ").strip().capitalize()

        if name not in stock:
            print(f"Продукта {name}, нету в списке. ")
            continue

        try:
            qty = float(input("Сколько нужно списать кг?: "))
        except ValueError:
            print("Нужно ввести число. кг. ")
            continue

        if qty < 0:
            print("Количество дожно быть больше 0. ")
            continue

        if qty > stock[name]:
            print(f"Нельзя списисть {qty} кг.На складе только {stock[name]} кг.")
            continue

        stock[name] -= qty
        print(f"Cписано {qty}. Остаток {name}: {stock[name]} кг. ")

        if stock[name] < 10:
            print(f"Запас {name} меньше 10 кг. ")

    elif choise == "3":
        print("Выход")
        break
    else:
        print("Неверный пункт меню.Введите 1,2 или 3 пункт. ")


           