import pygame

class Board:
    def __init__(self, grid_size: int) -> None:
        if grid_size < 2:
            raise ValueError('grid_size must be at least 2. Received Value: {grid_size}')

        self.grid_size = grid_size
        self.tiles = []
        colors = [(75, 140, 210), (100, 180, 160)]

        for row in range(grid_size):
            tile_row = []
            for col in range(grid_size):
                color = colors[(row + col) % 2]
                tile_row.append(color)
            self.tiles.append(tile_row)

    def draw(self, screen: pygame.Surface) -> None:
        tile_size = screen.get_width() // self.grid_size

        for row in range(self.grid_size):
            for col in range(self.grid_size):
                x = col * tile_size
                y = row * tile_size
                pygame.draw.rect(
                    screen,
                    self.tiles[row][col],
                    (x, y, tile_size, tile_size),
                )