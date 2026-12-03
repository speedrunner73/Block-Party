import pygame
from constants import BOARD_SIZE, PADDING_X, PADDING_Y

class Player:
    def __init__(self, row: int, col: int, grid_size: int):
        if not 1 <= row <= grid_size:
            raise ValueError('row must be between 1 and grid_size')
        if not 1 <= col <= grid_size:
            raise ValueError('col must be between 1 and grid_size')

        self.row = row
        self.col = col

    def draw(self, screen: pygame.Surface, grid_size: int) -> None:
        tile_size = BOARD_SIZE // grid_size
        center_x = PADDING_X + (self.col - 1) * tile_size + tile_size // 2
        center_y = PADDING_Y + (self.row - 1) * tile_size + tile_size // 2
        radius = tile_size // 4

        pygame.draw.circle(
            screen,
            (255, 255, 255),
            (center_x, center_y),
            radius
        )

    def move(self, dy: int, dx: int, grid_size: int) -> None:
        self.row = max(1, min(self.row + dy, grid_size))
        self.col = max(1, min(self.col + dx, grid_size))