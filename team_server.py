from http_game import GameHandler, serve
from pokemon import Pokemon


class Team:
    def __init__(self, name: str, members: tuple[Pokemon, Pokemon, Pokemon]):
        if len(members) != 3:
            raise ValueError("В команде должно быть три покемона.")
        self.name = name
        self.members = members

    def roster(self):
        return {"name": self.name, "members": [member.profile() for member in self.members]}

    def attack(self, attacker, target_element):
        if type(attacker) is not int or not 0 <= attacker < len(self.members):
            raise ValueError("Некорректный номер атакующего.")
        if not isinstance(target_element, str) or not target_element:
            raise ValueError("Укажите стихию цели.")
        move, damage = self.members[attacker].attack(target_element)
        return {"move": move, "damage": damage}


def serve_team(port, team):
    class TeamHandler(GameHandler):
        def do_GET(self):
            if self.path in ("/", "/team"):
                self.reply_json(team.roster())
            else:
                self.reply_json({"error": "Страница не найдена."}, 404)

        def do_POST(self):
            if self.path != "/attack":
                self.reply_json({"error": "Страница не найдена."}, 404)
                return
            try:
                action = self.read_json()
                result = team.attack(action.get("attacker"), action.get("target_element"))
            except ValueError as error:
                self.reply_json({"error": str(error)}, 400)
            else:
                self.reply_json(result)

    serve(port, TeamHandler, team.name)
