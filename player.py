import pygame

class Player:
    def __init__(self, row: int, col: int, grid_size: int):
        if not 1 <= row <= grid_size:
            raise ValueError('row must be between 1 and grid_size')
        if not 1 <= col <= grid_size:
            raise ValueError('col must be between 1 and grid_size')

        self.row = row
        self.col = col

    def draw(self, screen: pygame.Surface, grid_size: int) -> None:
        width, height = screen.get_size()
        center_x = width * (2 * self.col - 1) / (2 * grid_size)
        center_y = height * (2 * self.row - 1) / (2 * grid_size)
        radius = (width // grid_size) // 4

        pygame.draw.circle(
            screen,
            (255, 255, 255),
            (center_x, center_y),
            radius
        )

    def move(self, dy: int, dx: int, grid_size: int) -> None:
        new_row = self.row + dy
        new_col = self.col + dx

        if 1 <= new_row <= grid_size and 1 <= new_col <= grid_size:
            self.row = new_row
            self.col = new_col