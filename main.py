import pygame

from board import Board
from bot import Bot
from constants import MOVE_INTERVAL_MS, ROUND_DURATION_MS, WINDOW_HEIGHT, WINDOW_WIDTH
from player import Player


# Each direction is (change in row, change in column).
DIRECTIONS = {
    pygame.K_UP:    (-1, 0),
    pygame.K_w:     (-1, 0),
    pygame.K_DOWN:  (1, 0),
    pygame.K_s:     (1, 0),
    pygame.K_LEFT:  (0, -1),
    pygame.K_a:     (0, -1),
    pygame.K_RIGHT: (0, 1),
    pygame.K_d:     (0, 1),
}


# Read the board size first, then validate the player's starting position.
def read_setup() -> tuple[Board, Player]:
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


# Choose a color from the current floor and start a fresh countdown.
# Return the display name, RGB color, and deadline on the Pygame clock.
def start_round(
    board: Board,
    round_number: int,
) -> tuple[str, tuple[int, int, int], int]:
    target_name, target_color = board.choose_target_color()
    seconds = ROUND_DURATION_MS / 1000

    print(f"Round {round_number}: Get to {target_name}! You have {seconds:g} seconds.")
    pygame.display.set_caption(f"Block Party | Round {round_number} | Get to {target_name}")

    round_ends_at = pygame.time.get_ticks() + ROUND_DURATION_MS
    return target_name, target_color, round_ends_at


# Apply the same safe-tile claim rule to a key tap and a held key.
def move_player(
    player: Player,
    bot: Bot,
    board: Board,
    target_color: tuple[int, int, int],
    dy: int,
    dx: int,
) -> None:
    destination = (player.row + dy, player.col + dx)
    bot_position = (bot.row, bot.col)

    if destination == bot_position and board.is_safe(bot.row, bot.col, target_color):
        return

    player.move(dy, dx, board.grid_size)


def main() -> None:
    board, player = read_setup()

    # Start the bot at the further of the top-left and bottom-right corners.
    size = board.grid_size
    if player.row + player.col <= size + 1:
        bot = Bot(row=size, col=size, grid_size=size)
    else:
        bot = Bot(row=1, col=1, grid_size=size)

    # Draw the game at a fixed resolution, then scale it to the window.
    pygame.init()
    windowed_size = (864, 612)
    window = pygame.display.set_mode(windowed_size)
    screen = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
    clock = pygame.time.Clock()
    fullscreen = False

    # The most recently pressed direction takes priority while keys are held.
    held_keys = []
    next_move_at = 0

    # Start Round 1. A survival schedules the next round after a short pause.
    round_number = 1
    round_active = True
    next_round_at = None
    target_name, target_color, round_ends_at = start_round(board, round_number)

    bot_target = bot.choose_target(board, target_color, (player.row, player.col))
    next_bot_move_at = pygame.time.get_ticks() + MOVE_INTERVAL_MS

    running = True
    while running:
        now = pygame.time.get_ticks()

        # Resolve the round once, before accepting any movement past the deadline.
        if round_active and now >= round_ends_at:
            round_active = False
            held_keys.clear()

            if board.is_safe(player.row, player.col, target_color):
                result = "Survived"
                next_round_at = now + 1_500
            else:
                result = "Eliminated"

            print(f"{result}! Target: {target_name}")
            pygame.display.set_caption(f"Block Party | {result}")

        # Generate the new floor before choosing its target color.
        elif next_round_at is not None and now >= next_round_at:
            round_number += 1
            board.generate_floor(block_size=2)
            target_name, target_color, round_ends_at = start_round(board, round_number)

            bot_target = bot.choose_target(board, target_color, (player.row, player.col))
            next_bot_move_at = pygame.time.get_ticks() + MOVE_INTERVAL_MS
            next_round_at = None
            round_active = True

        # A keypress moves one tile immediately. Releasing it stops repeat movement.
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.WINDOWFOCUSLOST:
                held_keys.clear()

            elif event.type == pygame.KEYUP:
                if event.key in held_keys:
                    held_keys.remove(event.key)

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_F11:
                    fullscreen = not fullscreen
                    if fullscreen:
                        window = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
                    else:
                        window = pygame.display.set_mode(windowed_size)

                elif event.key in DIRECTIONS and event.key not in held_keys:
                    pressed_at = pygame.time.get_ticks()
                    if round_active and pressed_at < round_ends_at:
                        held_keys.append(event.key)
                        dy, dx = DIRECTIONS[event.key]
                        move_player(player, bot, board, target_color, dy, dx)
                        next_move_at = pressed_at + MOVE_INTERVAL_MS

        # Repeat movement while a direction is held.
        now = pygame.time.get_ticks()
        if round_active and held_keys and next_move_at <= now < round_ends_at:
            dy, dx = DIRECTIONS[held_keys[-1]]
            move_player(player, bot, board, target_color, dy, dx)
            next_move_at = now + MOVE_INTERVAL_MS

        # Recheck the bot's target after the player has had a chance to move.
        if round_active and next_bot_move_at <= now < round_ends_at:
            player_position = (player.row, player.col)

            if bot_target is None or bot_target == player_position:
                bot_target = bot.choose_target(board, target_color, player_position)

            previous_position = (bot.row, bot.col)
            bot.step_toward(bot_target, board.grid_size)

            # The player might occupy a safe tile along the bot's route.
            if (bot.row, bot.col) == player_position:
                if board.is_safe(player.row, player.col, target_color):
                    bot.row, bot.col = previous_position

            next_bot_move_at = now + MOVE_INTERVAL_MS

        # After the cutoff, only tiles matching the called color remain visible.
        screen.fill((25, 30, 45))
        if round_active:
            board.draw(screen)
        else:
            board.draw(screen, visible_color=target_color)

        bot.draw(screen, board.grid_size)
        player.draw(screen, board.grid_size)

        # Preserve square tiles in both windowed and fullscreen modes.
        view = screen.get_rect().fit(window.get_rect())
        window.fill((0, 0, 0))
        window.blit(pygame.transform.scale(screen, view.size), view)
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()