"""Block Party regression tests for Steps 1–4.

Place beside main.py, board.py, and player.py. Run:
    python -m unittest -v test_block_party

Uses the game's installed Pygame dependency. The dummy SDL drivers let the
game loop and drawing code run without opening a window or playing audio.
"""

import os
import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pygame

import main as game
from board import Board
from player import Player


class BoardTests(unittest.TestCase):
    def test_board_has_requested_number_of_rows_and_columns(self):
        for size in (2, 5, 8, 32):
            with self.subTest(size=size):
                board = Board(size)
                self.assertEqual(len(board.tiles), size)
                self.assertEqual([len(row) for row in board.tiles], [size] * size)

    def test_grid_smaller_than_two_is_rejected(self):
        for size in (-1, 0, 1):
            with self.subTest(size=size), self.assertRaises(ValueError):
                Board(size)

    def test_checkerboard_alternates_in_both_directions(self):
        tiles = Board(5).tiles
        first, second = tiles[0][:2]
        self.assertNotEqual(first, second)
        for row in range(5):
            for col in range(5):
                with self.subTest(row=row, col=col):
                    self.assertEqual(tiles[row][col], (first, second)[(row + col) % 2])

    def test_draw_uses_the_board_stored_colors(self):
        board = Board(4)
        # A non-checkerboard corner catches drawing that ignores board.tiles.
        board.tiles[0][3] = (231, 80, 119)
        surface = pygame.Surface((640, 640))
        board.draw(surface)
        for row in range(4):
            for col in range(4):
                center = (80 + 160 * col, 80 + 160 * row)
                with self.subTest(row=row, col=col):
                    self.assertEqual(tuple(surface.get_at(center))[:3], tuple(board.tiles[row][col])[:3])


class PlayerTests(unittest.TestCase):
    def test_all_four_one_based_corners_are_valid_starts(self):
        for row, col in ((1, 1), (1, 5), (5, 1), (5, 5)):
            with self.subTest(row=row, col=col):
                player = Player(row=row, col=col, grid_size=5)
                self.assertEqual((player.row, player.col), (row, col))

    def test_starting_outside_any_edge_is_rejected(self):
        for row, col in ((0, 2), (6, 2), (2, 0), (2, 6)):
            with self.subTest(row=row, col=col), self.assertRaises(ValueError):
                Player(row=row, col=col, grid_size=5)

    def test_move_changes_the_correct_coordinate(self):
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            with self.subTest(dy=dy, dx=dx):
                player = Player(row=3, col=3, grid_size=5)
                player.move(dy, dx, 5)
                self.assertEqual((player.row, player.col), (3 + dy, 3 + dx))

    def test_pushing_against_each_edge_preserves_position(self):
        cases = ((1, 2, -1, 0), (5, 2, 1, 0), (2, 1, 0, -1), (2, 5, 0, 1))
        for row, col, dy, dx in cases:
            with self.subTest(row=row, col=col):
                player = Player(row=row, col=col, grid_size=5)
                for _ in range(3):
                    player.move(dy, dx, 5)
                self.assertEqual((player.row, player.col), (row, col))

    def test_player_can_move_back_in_after_hitting_an_edge(self):
        player = Player(row=1, col=2, grid_size=5)
        player.move(-1, 0, 5)
        player.move(1, 0, 5)
        self.assertEqual((player.row, player.col), (2, 2))

    def test_draw_places_marker_in_the_correct_cell_after_moving(self):
        surface = pygame.Surface((640, 640))
        background = (2, 3, 5)
        surface.fill(background)
        player = Player(row=2, col=3, grid_size=4)
        player.move(0, 1, 4)
        player.draw(surface, 4)
        self.assertNotEqual(tuple(surface.get_at((560, 240)))[:3], background)
        self.assertEqual(tuple(surface.get_at((400, 240)))[:3], background)
        self.assertEqual(tuple(surface.get_at((240, 560)))[:3], background)


class SetupTests(unittest.TestCase):
    def read_answers(self, *answers):
        with patch("builtins.input", side_effect=answers), redirect_stdout(StringIO()):
            return game.read_setup()

    def test_valid_setup_returns_selected_board_and_player(self):
        board, player = self.read_answers("8", "7", "2")
        self.assertIsInstance(board, Board)
        self.assertIsInstance(player, Player)
        self.assertEqual(len(board.tiles), 8)
        self.assertEqual((player.row, player.col), (7, 2))

    def test_setup_retries_non_numeric_and_too_small_grid(self):
        board, player = self.read_answers("abc", "1", "4", "2", "3")
        self.assertEqual(len(board.tiles), 4)
        self.assertEqual((player.row, player.col), (2, 3))

    def test_invalid_start_retries_position_on_the_selected_board(self):
        board, player = self.read_answers("4", "2", "5", "4", "1")
        self.assertEqual(len(board.tiles), 4)
        self.assertEqual((player.row, player.col), (4, 1))


class GameLoopTests(unittest.TestCase):
    def run_keys(self, *keys):
        board = Board(5)
        player = Player(row=3, col=3, grid_size=5)
        # One poll per frame, then a window-close event. An extra poll fails
        # the test immediately if main() ignores QUIT.
        frames = [[pygame.event.Event(pygame.KEYDOWN, key=key)] for key in keys]
        frames.append([pygame.event.Event(pygame.QUIT)])
        with patch.object(game, "read_setup", return_value=(board, player)), \
             patch.object(pygame.event, "get", side_effect=frames):
            try:
                game.main()
            except SystemExit as exc:
                self.assertIn(exc.code, (None, 0))
            finally:
                pygame.quit()
        return player.row, player.col

    def test_arrow_key_events_reach_the_player(self):
        cases = ((pygame.K_UP, (2, 3)), (pygame.K_DOWN, (4, 3)),
                 (pygame.K_LEFT, (3, 2)), (pygame.K_RIGHT, (3, 4)))
        for key, expected in cases:
            with self.subTest(key=key):
                self.assertEqual(self.run_keys(key), expected)

    def test_unmapped_key_leaves_player_in_place(self):
        self.assertEqual(self.run_keys(pygame.K_z), (3, 3))

    def test_quit_before_moving_ends_the_loop(self):
        self.assertEqual(self.run_keys(), (3, 3))

    def test_safe_player(self):
        board = Board(4)
        player = Player(row=2, col=4, grid_size=4)
        target_color = board.tiles[1][3]

        self.assertTrue(board.is_safe(player.row, player.col, target_color))

    def test_unsafe_player(self):
        board = Board(4)
        player = Player(row=2, col=4, grid_size=4)
        target_color = board.tiles[1][2]

        self.assertFalse(board.is_safe(player.row, player.col, target_color))

if __name__ == "__main__":
    unittest.main(verbosity=2)
