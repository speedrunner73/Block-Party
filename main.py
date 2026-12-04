import pygame
from board import Board
from constants import WINDOW_WIDTH, WINDOW_HEIGHT, ROUND_DURATION_MS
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
    windowed_size = (864, 612)
    window = pygame.display.set_mode(windowed_size)
    pygame.display.set_caption("Block Party")

    # Draw the game at the same size in both display modes.
    screen = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
    clock = pygame.time.Clock()
    fullscreen = False
    target_name, target_color = board.choose_target_color()
    round_active = True
    round_ends_at = pygame.time.get_ticks() + ROUND_DURATION_MS
    print(f"Round 1: Get to {target_name}! You have 10 seconds.")
    pygame.display.set_caption(f"Block Party | Round 1 | Get to {target_name}")

    running = True

    while running:
        if round_active and pygame.time.get_ticks() >= round_ends_at:
            round_active = False

            if board.is_safe(player.row, player.col, target_color):
                result = "Survived"
            else:
                result = "Eliminated"

            print(f"{result}! Target: {target_name}")
            pygame.display.set_caption(f"Block Party | Round 1 | {result}")

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                match event.key:
                    case pygame.K_F11:
                        fullscreen = not fullscreen
                        if fullscreen:
                            window = pygame.display.set_mode(
                                (0, 0), pygame.FULLSCREEN
                            )
                        else:
                            window = pygame.display.set_mode(windowed_size)
                    case _ if not round_active or pygame.time.get_ticks() >= round_ends_at:
                        continue
                    case pygame.K_UP | pygame.K_w:
                        player.move(-1, 0, board.grid_size)
                    case pygame.K_DOWN | pygame.K_s:
                        player.move(1, 0, board.grid_size)
                    case pygame.K_LEFT | pygame.K_a:
                        player.move(0, -1, board.grid_size)
                    case pygame.K_RIGHT | pygame.K_d:
                        player.move(0, 1, board.grid_size)


        screen.fill((25, 30, 45))
        board.draw(screen)
        player.draw(screen, board.grid_size)

        # Fit the entire game inside the window and center it.
        view = screen.get_rect().fit(window.get_rect())
        window.fill((0, 0, 0))
        window.blit(pygame.transform.scale(screen, view.size), view)
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()