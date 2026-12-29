import json
from dataclasses import asdict, dataclass
from datetime import date


@dataclass
class Expense:
    id: int
    date: str
    category: str
    note: str
    cents: int


class Store:
    def __init__(self, path):
        self.path = path

    def load(self):
        try:
            with open(self.path, encoding="utf-8") as handle:
                return [Expense(**item) for item in json.load(handle)]
        except FileNotFoundError:
            return []

    def save(self, expenses):
        with open(self.path, "w", encoding="utf-8") as handle:
            json.dump([asdict(item) for item in expenses], handle, indent=2, ensure_ascii=False)
            handle.write("\n")

    def add(self, day, category, note, cents):
        date.fromisoformat(day)
        expenses = self.load()
        new = Expense(max((e.id for e in expenses), default=0) + 1, day, category, note, cents)
        self.save(expenses + [new])
        return new
