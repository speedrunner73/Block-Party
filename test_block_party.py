"""Block Party regression tests through Step 9C.

Run from the project folder:
    python -m unittest -v test_block_party
"""

import os
import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

# Configure SDL before importing Pygame so tests run without a game window.
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pygame

import main as game
from board import Board
from bot import Bot
from constants import (
    BOARD_SIZE,
    MOVE_INTERVAL_MS,
    PADDING_X,
    PADDING_Y,
    TILE_COLORS,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)
from player import Player


CYAN = TILE_COLORS["Cyan"]
PINK = TILE_COLORS["Pink"]
BACKGROUND = (25, 30, 45)


# Create a predictable floor using the game's 1-based coordinates.
# Cyan marks the safe tiles for the test. All other tiles are Pink.
def make_board(size, cyan_tiles=()):
    board = Board(size)
    board.tiles = [[PINK] * size for _ in range(size)]

    for row, col in cyan_tiles:
        board.tiles[row - 1][col - 1] = CYAN

    return board


# Read the displayed RGB color at the center of a 1-based board position.
def cell_color(surface, size, row, col):
    tile_size = BOARD_SIZE // size
    x = PADDING_X + (col - 1) * tile_size + tile_size // 2
    y = PADDING_Y + (row - 1) * tile_size + tile_size // 2
    return tuple(surface.get_at((x, y)))[:3]


class BoardTests(unittest.TestCase):
    def test_floor_generates_two_by_two_blocks_and_clips_odd_edges(self):
        colors = list(TILE_COLORS.values())[:9]
        a, b, c, d, e, f, g, h, i = colors

        with patch("board.random.choice", side_effect=colors):
            board = Board(5)

        expected = [
            [a, a, b, b, c],
            [a, a, b, b, c],
            [d, d, e, e, f],
            [d, d, e, e, f],
            [g, g, h, h, i],
        ]
        self.assertEqual(board.tiles, expected)

    def test_grid_smaller_than_two_is_rejected(self):
        with self.assertRaises(ValueError):
            Board(1)

    def test_target_selection_uses_a_color_present_on_the_floor(self):
        board = make_board(4, cyan_tiles=[(1, 2)])
        name, color = board.choose_target_color()

        self.assertIn(color, (CYAN, PINK))
        self.assertEqual(TILE_COLORS[name], color)

        # A one-color floor has exactly one valid target.
        board = make_board(2)
        self.assertEqual(board.choose_target_color(), ("Pink", PINK))

    def test_draw_displays_the_floor_then_hides_unsafe_tiles(self):
        board = make_board(2, cyan_tiles=[(1, 2), (2, 1)])
        surface = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))

        def displayed_floor():
            return [
                [cell_color(surface, 2, row, col) for col in (1, 2)]
                for row in (1, 2)
            ]

        surface.fill(BACKGROUND)
        board.draw(surface)
        self.assertEqual(displayed_floor(), [[PINK, CYAN], [CYAN, PINK]])

        # The game clears the surface before drawing the surviving tiles.
        surface.fill(BACKGROUND)
        board.draw(surface, visible_color=CYAN)
        self.assertEqual(
            displayed_floor(),
            [[BACKGROUND, CYAN], [CYAN, BACKGROUND]],
        )

        # Hiding tiles should preserve the underlying board data.
        self.assertEqual(board.tiles, [[PINK, CYAN], [CYAN, PINK]])


class PlayerAndSetupTests(unittest.TestCase):
    def test_setup_retries_bad_input_and_returns_the_selected_position(self):
        answers = [
            "abc", "1", "4",   # Invalid input, undersized grid, valid grid
            "2", "5",          # Invalid starting column
            "4", "1",          # Valid starting position
        ]
        with patch("builtins.input", side_effect=answers), redirect_stdout(StringIO()):
            board, player = game.read_setup()

        self.assertEqual(board.grid_size, 4)
        self.assertEqual((player.row, player.col), (4, 1))

    def test_player_rejects_starting_positions_outside_each_edge(self):
        for row, col in ((0, 2), (5, 2), (2, 0), (2, 5)):
            with self.subTest(row=row, col=col), self.assertRaises(ValueError):
                Player(row=row, col=col, grid_size=4)

    def test_player_can_reach_each_corner_and_stays_within_bounds(self):
        player = Player(row=1, col=1, grid_size=4)

        for dy, dx, expected in (
            (0, 1, (1, 4)),
            (1, 0, (4, 4)),
            (0, -1, (4, 1)),
            (-1, 0, (1, 1)),
        ):
            with self.subTest(direction=(dy, dx)):
                for _ in range(5):
                    player.move(dy, dx, 4)
                self.assertEqual((player.row, player.col), expected)

    def test_player_marker_is_centered_on_the_new_tile_after_moving(self):
        surface = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        surface.fill(BACKGROUND)

        player = Player(row=2, col=3, grid_size=4)
        player.move(0, 1, 4)
        player.draw(surface, 4)

        self.assertNotEqual(cell_color(surface, 4, 2, 4), BACKGROUND)
        self.assertEqual(cell_color(surface, 4, 2, 3), BACKGROUND)
        self.assertEqual(cell_color(surface, 4, 4, 2), BACKGROUND)


class BotTests(unittest.TestCase):
    def test_bot_walks_to_the_nearest_safe_tile_and_stops(self):
        board = make_board(7, cyan_tiles=[(3, 5), (6, 7)])
        bot = Bot(row=1, col=4, grid_size=7)

        target = bot.choose_target(board, CYAN)
        self.assertEqual(target, (3, 5))

        # The starting Manhattan distance is three. Each call moves one tile.
        distances = []
        for _ in range(4):
            old_row, old_col = bot.row, bot.col
            bot.step_toward(target, board.grid_size)
            step_length = abs(bot.row - old_row) + abs(bot.col - old_col)
            self.assertLessEqual(step_length, 1)
            distances.append(abs(bot.row - 3) + abs(bot.col - 5))

        self.assertEqual(distances, [2, 1, 0, 0])

    def test_bot_waits_when_only_spot_is_claimed_and_can_use_it_when_freed(self):
        board = make_board(4, cyan_tiles=[(3, 2)])
        bot = Bot(row=1, col=1, grid_size=4)

        target = bot.choose_target(board, CYAN, occupied_tile=(3, 2))
        self.assertIsNone(target)

        bot.step_toward(target, board.grid_size)
        self.assertEqual((bot.row, bot.col), (1, 1))

        self.assertEqual(bot.choose_target(board, CYAN), (3, 2))

    def test_player_cannot_take_a_safe_tile_occupied_by_the_bot(self):
        board = make_board(4, cyan_tiles=[(2, 2)])
        player = Player(row=2, col=1, grid_size=4)
        bot = Bot(row=2, col=2, grid_size=4)

        game.move_player(player, bot, board, CYAN, 0, 1)
        self.assertEqual((player.row, player.col), (2, 1))

        # Once the bot leaves, the same player move should succeed.
        bot.move(1, 0, board.grid_size)
        game.move_player(player, bot, board, CYAN, 0, 1)
        self.assertEqual((player.row, player.col), (2, 2))


class GameLoopTests(unittest.TestCase):
    # Run the real game loop using a supplied board, contestants, and timeline.
    # Each frame is (time in milliseconds, list of Pygame events).
    # Capture positions and terminal output after each frame.
    def run_frames(self, board, player, bot, frames):
        output = StringIO()
        snapshots = []
        frame_index = 0
        self.addCleanup(pygame.quit)

        def get_ticks():
            return frames[frame_index][0]

        def get_events():
            events = list(frames[frame_index][1])
            if frame_index == len(frames) - 1:
                events.append(pygame.event.Event(pygame.QUIT))
            return events

        def finish_frame(_fps):
            nonlocal frame_index
            snapshots.append((
                (player.row, player.col),
                (bot.row, bot.col),
                output.getvalue().splitlines(),
            ))
            frame_index += 1
            return 0

        with (
            patch.object(game, "read_setup", return_value=(board, player)),
            patch.object(game, "Bot", return_value=bot),
            patch.object(board, "choose_target_color", return_value=("Cyan", CYAN)),
            patch.object(pygame.time, "get_ticks", side_effect=get_ticks),
            patch.object(pygame.event, "get", side_effect=get_events),
            patch.object(pygame.time, "Clock") as clock,
            redirect_stdout(output),
        ):
            clock.return_value.tick.side_effect = finish_frame
            game.main()

        return snapshots

    def test_holding_a_key_repeats_and_releasing_it_stops_movement(self):
        board = make_board(6, cyan_tiles=[(6, 6)])
        player = Player(row=1, col=1, grid_size=6)
        bot = Bot(row=6, col=6, grid_size=6)
        interval = MOVE_INTERVAL_MS

        frames = [
            (0, [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_d)]),
            (interval - 1, []),
            (interval, []),
            (2 * interval, [pygame.event.Event(pygame.KEYUP, key=pygame.K_d)]),
            (3 * interval, []),
        ]
        snapshots = self.run_frames(board, player, bot, frames)

        positions = [player_pos for player_pos, _, _ in snapshots]
        self.assertEqual(positions, [(1, 2), (1, 2), (1, 3), (1, 3), (1, 3)])

    def test_losing_window_focus_stops_held_movement(self):
        board = make_board(6, cyan_tiles=[(6, 6)])
        player = Player(row=2, col=1, grid_size=6)
        bot = Bot(row=6, col=6, grid_size=6)

        frames = [
            (0, [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RIGHT)]),
            (1, [pygame.event.Event(pygame.WINDOWFOCUSLOST)]),
            (MOVE_INTERVAL_MS, []),
        ]
        snapshots = self.run_frames(board, player, bot, frames)

        self.assertEqual(snapshots[-1][0], (2, 2))

    def test_bot_switches_targets_when_player_claims_its_first_choice(self):
        board = make_board(7, cyan_tiles=[(3, 5), (6, 7)])
        player = Player(row=3, col=4, grid_size=7)
        bot = Bot(row=1, col=4, grid_size=7)

        # The bot first chooses (3, 5). The player takes it before the bot moves.
        frames = [
            (0, [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_d)]),
            (1, [pygame.event.Event(pygame.KEYUP, key=pygame.K_d)]),
        ]
        frames.extend((step * MOVE_INTERVAL_MS, []) for step in range(1, 9))

        snapshots = self.run_frames(board, player, bot, frames)
        player_pos, bot_pos, _ = snapshots[-1]

        self.assertEqual(player_pos, (3, 5))
        self.assertEqual(bot_pos, (6, 7))

    def test_survival_reports_once_and_starts_round_two_after_the_pause(self):
        board = make_board(2, cyan_tiles=[(1, 1), (2, 2)])
        player = Player(row=1, col=1, grid_size=2)
        bot = Bot(row=2, col=2, grid_size=2)
        frames = [(t, []) for t in (0, 9_999, 10_000, 11_499, 11_500)]

        with patch.object(board, "generate_floor", wraps=board.generate_floor) as reset:
            snapshots = self.run_frames(board, player, bot, frames)

        before_deadline = snapshots[1][2]
        at_deadline = snapshots[2][2]
        before_restart = snapshots[3][2]
        after_restart = snapshots[4][2]

        self.assertFalse(any(line.startswith("Survived!") for line in before_deadline))
        self.assertEqual(sum(line.startswith("Survived!") for line in at_deadline), 1)
        self.assertFalse(any(line.startswith("Round 2:") for line in before_restart))
        self.assertEqual(sum(line.startswith("Round 2:") for line in after_restart), 1)
        self.assertEqual(sum(line.startswith("Survived!") for line in after_restart), 1)
        reset.assert_called_once_with(block_size=2)

    def test_elimination_reports_once_and_ends_the_run(self):
        board = make_board(2, cyan_tiles=[(2, 2)])
        player = Player(row=1, col=1, grid_size=2)
        bot = Bot(row=2, col=2, grid_size=2)

        # A movement key at the deadline must not move the eliminated player.
        frames = [
            (0, []),
            (9_999, []),
            (10_000, [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_d)]),
            (12_000, []),
        ]
        snapshots = self.run_frames(board, player, bot, frames)

        self.assertFalse(any(line.startswith("Eliminated!") for line in snapshots[1][2]))
        self.assertTrue(any(line.startswith("Eliminated!") for line in snapshots[2][2]))

        player_pos, _, final_output = snapshots[-1]
        self.assertEqual(player_pos, (1, 1))
        self.assertEqual(sum(line.startswith("Eliminated!") for line in final_output), 1)
        self.assertFalse(any(line.startswith("Round 2:") for line in final_output))


if __name__ == "__main__":
    unittest.main(verbosity=2)