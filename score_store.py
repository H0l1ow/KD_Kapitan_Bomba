from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass
class ScoreEntry:
    name: str
    value: int


class ScoreStore:
    def __init__(self, path: Path) -> None:
        self.path = path

    def load(self) -> list[ScoreEntry]:
        if not self.path.exists():
            return []

        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return []

        result: list[ScoreEntry] = []
        for item in raw:
            try:
                result.append(
                    ScoreEntry(
                        name=str(item["name"])[:5].upper(),
                        value=int(item["value"]),
                    )
                )
            except (KeyError, TypeError, ValueError):
                continue

        return sorted(result, key=lambda score: score.value, reverse=True)

    def save(self, scores: list[ScoreEntry]) -> None:
        raw = [{"name": score.name, "value": score.value} for score in scores]
        self.path.write_text(
            json.dumps(raw, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def add_score(self, name: str, value: int) -> None:
        name = name.strip().upper()[:5]
        if not name:
            return

        scores = self.load()
        scores.append(ScoreEntry(name=name, value=value))
        self.save(sorted(scores, key=lambda score: score.value, reverse=True)[:10])

    def best_value(self) -> int:
        scores = self.load()
        return scores[0].value if scores else 0
