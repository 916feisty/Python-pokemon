from dataclasses import dataclass
import json
from pathlib import Path
from urllib.request import Request, urlopen

from http_game import ARENA_PORT, BLUE_PORT, HOST, RED_PORT, GameHandler, serve


@dataclass
class Fighter:
    name: str
    element: str
    max_hp: int
    hp: int

    def take_damage(self, damage):
        applied = min(self.hp, damage)
        self.hp -= applied
        return applied


class RemoteTeam:
    def __init__(self, port):
        self.port = port
        roster = self.request("/team")
        self.name = roster["name"]
        self.members = [
            Fighter(member["name"], member["element"], member["max_hp"], member["max_hp"])
            for member in roster["members"]
        ]
        if len(self.members) != 3:
            raise ConnectionError(f"На порту {port} должен быть состав из трёх бойцов.")

    def request(self, path, payload=None):
        request = Request(f"http://{HOST}:{self.port}{path}")
        if payload is not None:
            request.data = json.dumps(payload).encode("utf-8")
            request.add_header("Content-Type", "application/json")
        try:
            with urlopen(request, timeout=2) as response:
                return json.load(response)
        except (OSError, ValueError) as error:
            raise ConnectionError(f"Проверьте сервер команды на порту {self.port}.") from error

    def snapshot(self):
        return {"name": self.name, "members": [vars(member) for member in self.members]}


class Battle:
    def __init__(self, first_team, second_team):
        self.teams = (first_team, second_team)
        self.active_team = 0
        self.log = []
        self.winner = None

    def attack(self, attacker_index, target_index):
        if self.winner is not None:
            raise ValueError("Бой уже завершён.")
        for index in (attacker_index, target_index):
            if type(index) is not int or not 0 <= index < 3:
                raise ValueError("Выберите атакующего и цель.")

        attacking = self.teams[self.active_team]
        defending = self.teams[1 - self.active_team]
        attacker = attacking.members[attacker_index]
        target = defending.members[target_index]
        if attacker.hp == 0 or target.hp == 0:
            raise ValueError("Выберите бойцов, у которых осталось здоровье.")

        result = attacking.request("/attack", {
            "attacker": attacker_index,
            "target_element": target.element,
        })
        move, damage = result.get("move"), result.get("damage")
        if not isinstance(move, str) or not move or type(damage) is not int or damage <= 0:
            raise ConnectionError(f"Сервер команды на порту {attacking.port} вернул некорректный приём.")

        applied = target.take_damage(damage)
        event = f"{attacker.name} применяет «{move}» против {target.name}. −{applied} HP."
        if target.hp == 0:
            event += f" {target.name} выбывает."
        self.log.append(event)

        if any(member.hp > 0 for member in defending.members):
            self.active_team = 1 - self.active_team
        else:
            self.winner = attacking.name

    def snapshot(self):
        return {
            "teams": [team.snapshot() for team in self.teams],
            "active_team": self.active_team,
            "log": self.log,
            "winner": self.winner,
        }


class Arena:
    def __init__(self):
        self.battle = None
        self.revision = 0

    def start(self):
        self.battle = Battle(RemoteTeam(RED_PORT), RemoteTeam(BLUE_PORT))
        self.revision += 1

    def attack(self, action):
        if self.battle is None:
            raise ValueError("Сначала начните бой.")
        if action.get("revision") != self.revision:
            raise ValueError("Состояние боя изменилось. Выберите ход заново.")
        self.battle.attack(action.get("attacker"), action.get("target"))
        self.revision += 1

    def snapshot(self):
        return {
            "revision": self.revision,
            "battle": self.battle.snapshot() if self.battle else None,
        }


class ArenaHandler(GameHandler):
    arena = Arena()

    def do_GET(self):
        if self.path == "/":
            self.reply(Path(__file__).with_name("arena.html").read_bytes())
        elif self.path == "/api/battle":
            self.reply_json(self.arena.snapshot())
        else:
            self.reply_json({"error": "Страница не найдена."}, 404)

    def do_POST(self):
        try:
            if self.path == "/api/start":
                self.arena.start()
            elif self.path == "/api/attack":
                self.arena.attack(self.read_json())
            else:
                self.reply_json({"error": "Страница не найдена."}, 404)
                return
        except ConnectionError as error:
            self.reply_json({"error": str(error), **self.arena.snapshot()}, 503)
        except ValueError as error:
            self.reply_json({"error": str(error), **self.arena.snapshot()}, 400)
        else:
            self.reply_json(self.arena.snapshot())


if __name__ == "__main__":
    serve(ARENA_PORT, ArenaHandler, "Арена")
