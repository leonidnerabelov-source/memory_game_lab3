"""Проверки основных правил игры."""
import unittest

from domain.game import MemoryGame


class MemoryGameTests(unittest.TestCase):
    def test_board_contains_pairs(self):
        game = MemoryGame(2, 2)
        self.assertEqual(len(game.cards), 4)
        self.assertEqual(game.total_pairs, 2)

    def test_open_matching_cards(self):
        game = MemoryGame(2, 2)
        first = 0
        second = next(
            index for index, card in enumerate(game.cards)
            if index != first and card.pair_id == game.cards[first].pair_id
        )
        self.assertEqual(game.open_card(first), "first")
        self.assertEqual(game.open_card(second), "match")
        self.assertEqual(game.matched_pairs, 1)
        self.assertEqual(game.moves, 1)

    def test_mismatch_can_be_closed(self):
        game = MemoryGame(2, 2)
        first = 0
        second = next(
            index for index, card in enumerate(game.cards)
            if card.pair_id != game.cards[first].pair_id
        )
        game.open_card(first)
        self.assertEqual(game.open_card(second), "mismatch")
        game.close_pending_pair()
        self.assertFalse(game.cards[first].is_open)
        self.assertFalse(game.cards[second].is_open)

    def test_invalid_board_size(self):
        with self.assertRaises(ValueError):
            MemoryGame(1, 1)


if __name__ == "__main__":
    unittest.main()
# python -m unittest discover -s tests -v

