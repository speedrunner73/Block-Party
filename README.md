# Block Party

Block Party is a single-player survival game being developed in Python with Pygame. You compete against computer opponents on a grid of colored tiles. Each round, the game announces a target color and starts a countdown. When time runs out, every tile of another color disappears. The last player standing wins.

## Project Status

Block Party is in the design stage. This README outlines the planned gameplay, settings, and Python files for the first playable version.

## How a Round Works

1. The game displays a colored grid and announces the target color.
2. You and the computer opponents move toward matching tiles before the countdown ends.
3. When the timer reaches zero, the other tiles disappear. Players standing on those tiles are eliminated.
4. If multiple players survive, the floor returns and a new round begins.

Each round must eliminate at least one player. Our proposed rule gives each safe tile room for one player and places fewer safe tiles than there are players still in the game. For example, with six players and four safe tiles, at least two players will be eliminated. The number of safe tiles will vary between rounds.

## Planned Game Settings

| Setting | What it controls |
| --- | --- |
| Grid size | Choose the dimensions of the square board. |
| Player count | Choose the total number of players in the match. You control one player, and bots fill the remaining spots. Choosing 6 players gives you 5 bots. |
| Difficulty | Choose Easy, Medium, Difficult, or Dynamic. Dynamic gets progressively harder as the match continues. |

## Planned Project Files

| File | Responsibility |
| --- | --- |
| `main.py` | Start Pygame, open the window, handle input, and run the game loop. |
| `board.py` | Build and draw the grid, track tile colors, and remove or restore tiles. |
| `player.py` | Track each player's position, movement, and elimination status. |
| `round_manager.py` | Choose the target color and safe-tile count, manage the countdown, and determine round results. |
| `bot.py` | Decide where each computer opponent moves during a round. |

## Development Milestones

- [ ] Draw a square grid and move a player around it using the keyboard.
- [ ] Build one playable round with a target color, countdown, and disappearing tiles.
- [ ] Add computer opponents that compete for safe tiles.
- [ ] Connect rounds into a full match with eliminations and a winner.
- [ ] Add the setup screen and playtest all four difficulties.

## Future Plans

After the local Pygame version is playable, the goal is to build a separate Flutter and Dart version with online multiplayer. Which will be made with Android Studio and will be posted online later down the road on to Google PlayStore.
