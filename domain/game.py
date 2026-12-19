import random

from domain.card import Card

SYMBOLS = [
    "🍎", "🚀", "🐱", "⚽", "🌟", "🍀", "🎈", "🚗", "🎵",
    "🐼", "🍕", "🌈", "🦊", "⚓", "🎲", "🌻", "🐸", "💎",
]

class MemoryGame:

    def __init__(self, rows: int = 4, columns: int = 4) -> None:
        self.rows = rows
        self.columns = columns
        self.moves = 0
        self.cards: list[Card] = []
        self.pending_pair: tuple[int, int] | None = None
        self.reset()

    def reset(self) -> None:
        pair_count = self.rows * self.columns // 2
        if self.rows < 2 or self.columns < 2 or pair_count > len(SYMBOLS):
            raise ValueError("Недопустимый размер игрового поля")

        selected = SYMBOLS[:pair_count]
        deck = [
            Card(pair_id=pair_id, symbol=symbol)
            for pair_id, symbol in enumerate(selected)
            for _ in range(2)
        ]
        random.shuffle(deck)
        self.cards = deck
        self.moves = 0
        self.pending_pair = None

    def open_card(self, index: int) -> str:

        if index < 0 or index >= len(self.cards):
            raise IndexError("Карточка не найдена")
        if self.pending_pair is not None:
            return "ignored"

        card = self.cards[index]
        if card.is_open or card.is_matched:
            return "ignored"

        card.is_open = True
        opened = [
            card_index
            for card_index, current in enumerate(self.cards)
            if current.is_open and not current.is_matched
        ]

        if len(opened) == 1:
            return "first"

        self.moves += 1
        first_index, second_index = opened
        first_card = self.cards[first_index]
        second_card = self.cards[second_index]

        if first_card.pair_id == second_card.pair_id:
            first_card.is_matched = True
            second_card.is_matched = True
            return "match"

        self.pending_pair = (first_index, second_index)
        return "mismatch"

    def close_pending_pair(self) -> None:

        if self.pending_pair is None:
            return
        for index in self.pending_pair:
            self.cards[index].is_open = False
        self.pending_pair = None

    @property
    def matched_pairs(self) -> int:

        return sum(card.is_matched for card in self.cards) // 2

    @property
    def total_pairs(self) -> int:
        return len(self.cards) // 2

    @property
    def is_finished(self) -> bool:
        return self.matched_pairs == self.total_pairs
