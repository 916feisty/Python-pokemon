from abc import ABC, abstractmethod


class Pokemon(ABC):
    name: str
    element: str
    max_hp: int
    power: int

    @abstractmethod
    def attack(self, target_element: str) -> tuple[str, int]:
        """Вернуть название приёма и силу атаки по заданной стихии."""

    def elemental_damage(self, target_element: str, effective_against: str) -> int:
        bonus = 8 if target_element == effective_against else 0
        return self.power + bonus

    def profile(self) -> dict:
        return {"name": self.name, "element": self.element, "max_hp": self.max_hp}
