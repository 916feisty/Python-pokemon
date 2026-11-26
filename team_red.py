from http_game import RED_PORT
from pokemon import Pokemon
from team_server import Team, serve_team


class Sparkpaw(Pokemon):
    name = "Искролап"
    element = "Огонь"
    max_hp = 64
    power = 17

    def attack(self, target_element):
        return "Огненная искра", self.elemental_damage(target_element, "Трава")


class Riverhop(Pokemon):
    name = "Речной Скок"
    element = "Вода"
    max_hp = 70
    power = 15

    def attack(self, target_element):
        return "Водная струя", self.elemental_damage(target_element, "Огонь")


class Mosskin(Pokemon):
    name = "Моховик"
    element = "Трава"
    max_hp = 76
    power = 13

    def attack(self, target_element):
        return "Листовой вихрь", self.elemental_damage(target_element, "Вода")


if __name__ == "__main__":
    serve_team(RED_PORT, Team("Красные", (Sparkpaw(), Riverhop(), Mosskin())))
