from http_game import BLUE_PORT
from pokemon import Pokemon
from team_server import Team, serve_team


class Coaltooth(Pokemon):
    name = "Углозуб"
    element = "Огонь"
    max_hp = 68
    power = 16

    def attack(self, target_element):
        return "Угольный залп", self.elemental_damage(target_element, "Трава")


class Dropback(Pokemon):
    name = "Каплоспин"
    element = "Вода"
    max_hp = 74
    power = 14

    def attack(self, target_element):
        return "Водяной толчок", self.elemental_damage(target_element, "Огонь")


class Branchtail(Pokemon):
    name = "Ветвехвост"
    element = "Трава"
    max_hp = 68
    power = 16

    def attack(self, target_element):
        return "Удар лозой", self.elemental_damage(target_element, "Вода")


if __name__ == "__main__":
    serve_team(BLUE_PORT, Team("Синие", (Coaltooth(), Dropback(), Branchtail())))
