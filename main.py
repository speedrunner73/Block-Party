import pygame

from board import Board
from player import Player


def read_setup() -> tuple:
    while True:
        try:
            grid_size = int(input("Grid size (2 or larger): "))
            board = Board(grid_size)
            break
        except ValueError as error:
            print(f"Invalid grid size: {error}")

    while True:
        try:
            row = int(input(f"Starting row (1–{grid_size}): "))
            col = int(input(f"Starting column (1–{grid_size}): "))
            player = Player(row=row, col=col, grid_size=grid_size)
            return board, player
        except ValueError as error:
            print(f"Invalid starting position: {error}")


def main():
    board, player = read_setup()

    pygame.init()
    screen = pygame.display.set_mode((640, 640))
    pygame.display.set_caption("Block Party")
    clock = pygame.time.Clock()

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                match event.key:
                    case pygame.K_UP:
                        player.move(-1, 0, board.grid_size)
                    case pygame.K_DOWN:
                        player.move(1, 0, board.grid_size)
                    case pygame.K_LEFT:
                        player.move(0, -1, board.grid_size)
                    case pygame.K_RIGHT:
                        player.move(0, 1, board.grid_size)

        screen.fill((25, 30, 45))
        board.draw(screen)
        player.draw(screen, board.grid_size)
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()