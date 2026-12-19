import json
from pathlib import Path

from domain.repository import ScoreRepository


class JsonScoreRepository(ScoreRepository):

    def __init__(self, path: Path) -> None:
        self.path = path

    def _read_data(self) -> dict[str, int]:
        if not self.path.exists():
            return {}
        try:
            content = self.path.read_text(encoding="utf-8")
            data = json.loads(content)
            if not isinstance(data, dict):
                raise ValueError("Файл рекордов имеет неверный формат")
            return {str(key): int(value) for key, value in data.items()}
        except (json.JSONDecodeError, OSError, TypeError) as error:
            raise ValueError(f"Не удалось прочитать файл рекордов: {error}") from error

    def get_best_score(self, difficulty: str) -> int | None:
        return self._read_data().get(difficulty)

    def save_best_score(self, difficulty: str, moves: int) -> None:
        data = self._read_data()
        data[difficulty] = moves
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
