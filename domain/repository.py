from abc import ABC, abstractmethod

class ScoreRepository(ABC):

    @abstractmethod
    def get_best_score(self, difficulty: str) -> int | None:
        pass

    @abstractmethod
    def save_best_score(self, difficulty: str, moves: int) -> None:
        pass
