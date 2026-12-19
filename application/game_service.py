from domain.game import MemoryGame
from domain.repository import ScoreRepository


class GameService:
    DIFFICULTIES = {
        "Лёгкая (2×2)": (2, 2),
        "Средняя (4×4)": (4, 4),
        "Сложная (6×6)": (6, 6),
    }

    def __init__(self, score_repository: ScoreRepository) -> None:
        self.score_repository = score_repository
        self.difficulty = "Средняя (4×4)"
        self.game = MemoryGame(4, 4)

    def new_game(self, difficulty: str | None = None) -> None:
        if difficulty is not None:
            if difficulty not in self.DIFFICULTIES:
                raise ValueError("Неизвестный уровень сложности")
            self.difficulty = difficulty
        rows, columns = self.DIFFICULTIES[self.difficulty]
        self.game = MemoryGame(rows, columns)

    def open_card(self, index: int) -> str:
        return self.game.open_card(index)

    def close_pending_pair(self) -> None:
        self.game.close_pending_pair()

    def get_best_score(self) -> int | None:
        return self.score_repository.get_best_score(self.difficulty)

    def save_result_if_best(self) -> bool:
        previous = self.get_best_score()
        if previous is None or self.game.moves < previous:
            self.score_repository.save_best_score(
                self.difficulty, self.game.moves
            )
            return True
        return False
