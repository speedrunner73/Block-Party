# Block Party

Block Party is a single-player survival game built with Python and Pygame. Each round calls a color. When time runs out, every other color disappears. Reach a matching tile to survive. The last player standing wins.

## Project Status

Block Party is an early prototype. You can choose a grid size and starting position, move around a randomized floor, and switch between windowed and fullscreen play. The board can choose a target color and check whether the player is standing on it.

The current development step is finishing one timed round. The prototype announces the target color and sets a 10-second deadline. Checking the player's position at the deadline and reporting `Survived` or `Eliminated` are the next pieces to connect.

**Known issue:** The current `main.py` contains `ROUND_DURATION_MS = 10_000g`. Remove the trailing `g` so the value reads `10_000` before running this revision.

## Running the Prototype

From the project folder:

    python -m pip install pygame
    python main.py

The terminal asks for the grid size, starting row, and starting column. Positions start at **1**. To try the planned opening arena, enter `32` for the grid size. Entering `32` for both the row and column places you in the bottom-right tile.

| Control | Action |
| --- | --- |
| WASD or arrow keys | Move one tile up, down, left, or right |
| F11 | Toggle fullscreen |
| Close the window | Exit the game |

The target color currently appears in the terminal and the window title. Windowed mode keeps the title visible during testing.

## Board and Movement

The board occupies a **640 × 640** area inside a **960 × 680** game layout, with space on the right for a future sidebar. The layout scales to fit the window or fullscreen display while keeping the tiles square.

The floor uses a 16-color palette. In opening rounds, each randomly placed color block covers **2 × 2 individual tiles**. On a 32 × 32 board, each tile is 20 pixels wide and each color block is 40 pixels wide. One movement input still moves the player exactly one tile.

## Planned Match

The main playtest is **one human and 15 bots**. Player count will be configurable, with bots filling the remaining spots. Our intended arcade setup pairs **Dynamic difficulty** with **Guaranteed elimination**. Organic mode gives everyone a chance to survive each round.

| Phase | Arena | How it plays |
| --- | --- | --- |
| Opening rounds | 32 × 32 | Players scramble for randomly located 2 × 2 color blocks. Each individual tile holds one player, so a full block has four spots. |
| After eight eliminations in a 16-player match | 16 × 16 | Color blocks shrink to 1 × 1. A round offers one to four safe tiles, subject to the elimination mode. |
| Final two | Regulation final | A clear winner ends the match. Reaching the final two alone does not trigger overtime. |
| Overtime | 8 × 8 | Two tied finalists race for one safe tile through a shuffled, symmetrical obstacle layout. |

### Elimination Modes

- **Organic:** Everyone on a matching tile when time expires survives. The number of safe spots varies, so a round can eliminate several players or none. If 15 of 16 survive, those same 15 enter the next round.
- **Guaranteed:** Each round offers fewer individual safe spots than there are remaining players. With 16 players, the upper limit is 15 spots. With six players and four spots, at least two players are eliminated.

Both modes use single occupancy. Two contestants can stand on different tiles within the same 2 × 2 block. They cannot claim the same individual tile.

### Overtime

Overtime can begin only in a two-player final. Finishes **up to and including six simulation frames apart** count as a tie. A seven-frame lead decides the race in regulation.

Each overtime period has a fixed time limit and one target tile. The game will check that both starting positions have the same shortest legal route length to the target, accounting for walls and four-directional movement. Another tie starts **2OT**, then **3OT**, and so on, with a newly shuffled layout.

### Obstacles

In the planned obstacle mode, regular rounds use randomly placed obstacles. The generator must leave every contestant a route to at least one target tile. Overtime adds the stricter requirement of symmetrical obstacles and equal route lengths for both finalists.

## Planned Difficulty Settings

| Difficulty | Bot reaction and movement | Round pacing |
| --- | --- | --- |
| Easy | Bots react slowly, hesitate, and sometimes choose a distant tile. | Longer timers and more safe space. |
| Medium | Bots mix nearest-tile choices with nearby alternatives. | Moderate timers and safe-tile counts. |
| Hard | Bots react quickly, choose short routes, and move toward open spots when a tile is crowded. | Short timers and fewer safe spots. |
| Dynamic | Bots start with a mix of hesitant and crowd-following behavior. Survivors make quicker decisions as the field shrinks. | Pressure increases with the round number and the number of players remaining. |

Bots will use the same four-directional movement as the human. Difficulty will come from **when they react and which route they choose**. Initial personalities include Smart bots that favor reachable nearby tiles, Panic bots that sometimes pass a closer option, and Herd bots that follow another contestant before picking their own route.

## Project Files

| File | Responsibility |
| --- | --- |
| `main.py` | Read setup input, run the game loop, handle controls and fullscreen, and announce the target color. |
| `board.py` | Generate and draw the floor, select a color present on the board, and check whether a position is safe. |
| `player.py` | Track the player's row and column, draw the player, and keep movement inside the grid. |
| `constants.py` | Store the board dimensions, layout spacing, and 16-color palette. |
| `round_manager.py` *(planned)* | Manage deadlines, survivor counts, board transitions, and overtime. |
| `bot.py` *(planned)* | Handle bot reactions, target selection, and movement. |

## Development Milestones

- [x] Draw a square grid and move one player within its boundaries.
- [x] Support WASD, arrow keys, and fullscreen.
- [x] Generate random 2 × 2 color blocks from a 16-color palette.
- [x] Select a target color that exists on the floor.
- [ ] Resolve one timed round and report the result exactly once.
- [ ] Drop unsafe tiles, restore the floor, and start the next round with the survivors.
- [ ] Add bots, single-tile occupancy, and both elimination modes.
- [ ] Switch to the 16 × 16 arena after eight eliminations in the 16-player match.
- [ ] Add regulation finals, fair overtime layouts, and repeated overtime.
- [ ] Add the setup screen and sidebar once the core match is playable.

## Future Plans

After the local Pygame version is playable, the long-term goal is a separate Flutter and Dart version with online multiplayer, developed in Android Studio for an eventual Google Play release.
