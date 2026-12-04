import pygame
from constants import BOARD_SIZE, PADDING_X, PADDING_Y, TILE_COLORS
import random

class Board:
    def __init__(self, grid_size: int) -> None:
        if grid_size < 2:
            raise ValueError(f'grid_size must be at least 2. Received Value: {grid_size}')

        self.grid_size = grid_size
        self.tiles: list[list[tuple[int, int, int]]] = []
        self.generate_floor(block_size=2)

    def draw(self, screen: pygame.Surface,
             visible_color: tuple[int, int, int] | None = None) -> None:
        tile_size = BOARD_SIZE // self.grid_size

        for row in range(self.grid_size):
            for col in range(self.grid_size):
                color = self.tiles[row][col]
                if visible_color is not None and color != visible_color:
                    continue

                x = PADDING_X + col * tile_size
                y = PADDING_Y + row * tile_size
                pygame.draw.rect(screen, color, (x, y, tile_size, tile_size))

    def generate_floor(self, block_size: int) -> None:
        if block_size < 1:
            raise ValueError(f'block_size must be at least 1. Received Value: {block_size}')

        palette = list(TILE_COLORS.values())
        self.tiles.clear()

        for row in range(0, self.grid_size, block_size):
            tile_row = []
            for col in range(0, self.grid_size, block_size):
                color = random.choice(palette)
                width = min(block_size, self.grid_size - col)
                tile_row.extend([color] * width)

            height = min(block_size, self.grid_size - row)
            for _ in range(height):
                self.tiles.append(tile_row.copy())

    def choose_target_color(self) -> tuple[str, tuple[int, int, int]]:
        colors_on_floor = {color for row in self.tiles for color in row}
        choices = [
            (name, rgb)
            for name, rgb in TILE_COLORS.items()
            if rgb in colors_on_floor
        ]

        return random.choice(choices)

    def is_safe(self, row: int, col: int, target_color: tuple[int, int, int]) -> bool:
        tile_color = self.tiles[row - 1][col - 1]
        return tile_color == target_color