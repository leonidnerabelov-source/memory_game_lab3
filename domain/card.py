from dataclasses import dataclass
@dataclass
class Card:
    pair_id: int
    symbol: str
    is_open: bool = False
    is_matched: bool = False
