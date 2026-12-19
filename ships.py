# ========== Классы судов ==========

class Ship:
    def __init__(self, name, speed, year):
        self.name = name
        self.speed = speed
        self.year = year

    def show_info(self):
        print(f"Тип: Обычное судно | Название: {self.name} | Скорость: {self.speed} уз. | Год: {self.year}")


class CargoShip(Ship):
    def __init__(self, name, speed, year, cargo):
        super().__init__(name, speed, year)
        self.cargo = cargo

    def show_info(self):
        print(f"Тип: Грузовое судно | Название: {self.name} | Скорость: {self.speed} уз. | Год: {self.year} | Груз: {self.cargo}")


class PassengerShip(Ship):
    def __init__(self, name, speed, year, passengers):
        super().__init__(name, speed, year)
        self.passengers = passengers

    def show_info(self):
        print(f"Тип: Пассажирское судно | Название: {self.name} | Скорость: {self.speed} уз. | Год: {self.year} | Пассажиров: {self.passengers}")