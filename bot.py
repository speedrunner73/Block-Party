import pygame

from board import Board
from constants import BOARD_SIZE, PADDING_X, PADDING_Y
from player import Player


# A computer-controlled player on the Block Party grid.
class Bot(Player):
    FILL_COLOR = (20, 20, 20)
    OUTLINE_COLOR = (255, 255, 255)

    # Draw the bot as a square so players can distinguish it from the human's
    # circle. The white outline shows up on dark tiles, and the dark center
    # shows up on light tiles.
    def draw(self, screen: pygame.Surface, grid_size: int) -> None:
        tile_size = BOARD_SIZE // grid_size
        center_x = PADDING_X + (self.col - 1) * tile_size + tile_size // 2
        center_y = PADDING_Y + (self.row - 1) * tile_size + tile_size // 2

        side = max(1, tile_size // 2)
        marker = pygame.Rect(0, 0, side, side)
        marker.center = (center_x, center_y)

        pygame.draw.rect(screen, self.FILL_COLOR, marker)
        pygame.draw.rect(screen, self.OUTLINE_COLOR, marker, width=1)

    # Target Selection Using Manhattan Distance
    #
    # Scan the floor for the nearest tile matching the called color.
    # On an open grid with four-directional movement, the move count is:
    #
    #   distance = |bot_row - tile_row| + |bot_col - tile_col|
    #
    # Return the tile's 1-based (row, column), or None if no tile matches.
    # Ties favor the first match encountered from top to bottom, left to right.
    #
    # Complexity: O(n²) time and O(1) extra space for an n × n board.
    def choose_target(
        self,
        board: Board,
        target_color: tuple[int, int, int],
        occupied_tile: tuple[int, int] | None = None,
    ) -> tuple[int, int] | None:
        closest_tile = None
        shortest_distance = None

        # Start at 1 to match the coordinates stored by Player.
        for row, tile_row in enumerate(board.tiles, start=1):
            for col, color in enumerate(tile_row, start=1):
                if color != target_color or (row, col) == occupied_tile:
                    continue

                distance = abs(self.row - row) + abs(self.col - col)

                if shortest_distance is None or distance < shortest_distance:
                    closest_tile = (row, col)
                    shortest_distance = distance

        return closest_tile

    # One-Step Movement Toward the Target
    #
    # Take one step per call, moving vertically first when both coordinates
    # differ. Each step reduces the Manhattan distance by one. The bot stays
    # in place if it has no target or has already arrived.
    #
    # Complexity: O(1) time and O(1) extra space per call.
    def step_toward(
        self,
        target: tuple[int, int] | None,
        grid_size: int,
    ) -> None:
        if target is None:
            return

        target_row, target_col = target

        # Player.move() takes the row change first, then the column change.
        if self.row < target_row:
            self.move(1, 0, grid_size)
        elif self.row > target_row:
            self.move(-1, 0, grid_size)
        elif self.col < target_col:
            self.move(0, 1, grid_size)
        elif self.col > target_col:
            self.move(0, -1, grid_size)