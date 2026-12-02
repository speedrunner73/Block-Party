# Block Party

Block Party is a single-player survival game being developed in Python with Pygame. You compete against computer opponents on a grid of colored tiles. Each round, the game announces a target color and starts a countdown. When time runs out, every tile of another color disappears. The last player standing wins.

The main match we’re designing for has **one human and seven bots**, with **Dynamic difficulty** and **Guaranteed elimination**. The opening rounds give you time to read the floor and find a route through the crowd. By the final 1v1, you and the last bot could be racing for a single tile.

## Project Status

Block Party is in the design stage. This README outlines the planned gameplay, settings, and Python files for the first playable version. The timer values, bot reaction times, and safe-tile counts are starting points for playtesting.

## How a Round Works

1. The game displays a colored grid, announces the target color, and starts the countdown.
2. You use the arrow keys to move in four directions. The bots move across the same floor, each choosing which matching tile to aim for.
3. When the timer reaches zero, every tile of another color disappears. The selected elimination mode determines who survives.
4. Eliminated players drop from the board. If multiple players survive, the floor returns and a new round begins with the remaining contestants.
5. When one player remains, that player wins the match.

## Planned Game Settings

| Setting | What it controls |
| --- | --- |
| Grid size | Choose the dimensions of the square board. |
| Player count | Choose the total number of contestants. You control one player, and bots fill the remaining spots. Choosing 6 players gives you 5 bots. Choosing 8 gives you 7. |
| Difficulty | Choose Easy, Medium, Hard, or Dynamic. Difficulty affects bot reactions, target selection, countdown length, and safe-tile placement. |
| Elimination mode | Choose Organic or Guaranteed. Either elimination mode can be paired with any difficulty. |

## Elimination Modes

### Organic

Everyone standing on the target color when the countdown ends survives. Players can share a tile, so all eight contestants can make it through the same round. Even in a 1v1, reaching the same tile earns both finalists another round.

To keep the match moving, one proposed rule shortens the next countdown to **85% of its previous length** whenever everyone survives, down to the selected difficulty’s minimum. Later rounds can also spread the safe tiles farther apart or reduce how much of the grid matches the target color.

### Guaranteed

Each round eliminates at least one player. Our proposed rule gives each safe tile room for **one player** and places fewer safe spots than there are contestants still in the game. A tile visibly locks while someone occupies it. If that player leaves before the cutoff, the spot opens again.

The first rule we’ll test is **safe spots = players alive − 1**. That gives eight contestants seven spots and two finalists one spot. The count is recalculated at the start of each round. If three players fall in the opening round, the next five compete for four spots.

The original **six players and four safe tiles** example is a more aggressive version of the same rule. It guarantees at least two eliminations. The open design choice is how often a round should remove more than one spot.

Other ideas for Guaranteed mode include:

- **Last-One-In.** Players can share safe tiles. If everyone reaches safety, the game uses arrival times to eliminate the last player to step onto the target color.
- **Scripted bot hesitation.** In an early round where everyone would otherwise survive, a lower-skill bot could hesitate long enough to miss the cutoff. Visible tile claims are the first approach we plan to test.

## Difficulty Profiles

| Difficulty | Bot reaction delay | How bots choose a tile | Round timer | Safe coverage with shared tiles |
| --- | --- | --- | --- | --- |
| Easy | 0.60–1.20 s | Bots hesitate and sometimes run toward a distant tile even when a closer one is open. | Starts at 4.5 s, minimum 2.2 s | About 30% of the grid |
| Medium | 0.35–0.75 s | Bots alternate between the nearest safe tile and another nearby option. | Starts at 3.8 s, minimum 1.6 s | About 20% |
| Hard | 0.10–0.30 s | Bots favor close, reachable tiles and adjust when opponents are already heading there. | Starts at 3.0 s, minimum 1.1 s | About 10–15% |
| Dynamic | Around 0.80 s early, reaching 0.15–0.25 s late | Early bots hesitate or follow others. Surviving bots make quicker, more independent decisions as the field shrinks. | Starts forgiving, with a final target of 1.3–1.6 s | Roughly 25% early, potentially 2–3 isolated tiles late |

When Guaranteed mode uses one spot per tile, the **number of surviving players** determines how many safe tiles appear. Difficulty still controls where those tiles appear, how quickly bots react, and how long everyone has to reach them.

### Dynamic Match Progression

Dynamic is the intended tournament experience. The **survivor count** captures how crowded the board is, while the **round number** allows pressure to build when the same contestants survive repeatedly.

| Phase | Typical field in an eight-player match | What changes |
| --- | --- | --- |
| Warm-Up | 7–8 players, roughly rounds 1–2 | The countdown gives a player near a far corner time to cross the floor. Some bots hesitate or follow a neighbor, giving the human time to read the crowd. |
| The Filter | 4–6 players, roughly rounds 3–5 | The timer tightens, safe tiles appear in smaller clusters, and bots start diverting toward less crowded spots. Choosing the wrong route costs valuable time. |
| Final Showdown | 2–3 players | Isolated targets force a quick decision. Under the one-spot Guaranteed rule, three players compete for two spots and the last two compete for one. |

The round ranges are approximate. Several eliminations can bring the showdown forward, while an Organic match can remain crowded beyond round two. Final timers will need to be tested against board size and movement speed so that distant tiles are still reachable.

## Computer Opponents

Bots use the same four-directional movement as the human. Each bot receives a personality when the match starts and a reaction delay when a color is called. For the first eight-player playtest, the proposed lineup is **three Smart bots, two Panic bots, and two Herd bots**.

| Personality | Behavior |
| --- | --- |
| Smart | Looks for the nearest reachable safe tile. On Hard or late Dynamic, it also considers how many opponents are heading there. |
| Panic | Picks a safe tile within a nearby radius. It may hesitate or run past a closer tile after committing to its choice. |
| Herd | Follows the nearest contestant for about half a second, then checks the target color and corrects its route. |

Bots can aim for slightly different points inside a tile so the group spreads out naturally. During intermission, Easy bots tend to stay where they landed. Hard and late-Dynamic bots can move back toward the center before the next color call.

One early playtest is to send two bots toward the same open spot. When the first claims it, the second should visibly change direction. That tests whether the bot can recover and whether the human can understand why it turned.

## Planned Project Files

| File | Responsibility |
| --- | --- |
| `main.py` | Start Pygame, open the window, handle keyboard input, and run the game loop. |
| `board.py` | Build and draw the grid, track tile colors and claims, and remove or restore tiles. |
| `player.py` | Track each player's position, movement, and elimination status. |
| `round_manager.py` | Choose the target color and safe-tile count, apply the difficulty profile, manage the countdown, and resolve the selected elimination rule. |
| `bot.py` | Handle bot personalities, reaction delays, target selection, and movement decisions. |

## Development Milestones

- [ ] Draw a square grid and move a player around it using the keyboard.
- [ ] Build one playable round with a target color, countdown, disappearing tiles, and a floor reset.
- [ ] Add computer opponents and test the three personalities in an eight-player round.
- [ ] Connect rounds into a full match with Organic and Guaranteed elimination.
- [ ] Test simultaneous tile claims, multiple eliminations, and what happens if everyone falls.
- [ ] Add the setup screen for grid size, player count, difficulty, and elimination mode.
- [ ] Playtest all four difficulties, especially the transition from a crowded opening to the final 1v1.

## Future Plans

After the core match is playable, we want to test three optional mechanics:

- **Body-blocking.** Compare free movement through other contestants with light pushing when several players converge on a tile.
- **Fake-out rounds.** With three or four players remaining, briefly flash a false color for 0.5 seconds before revealing the real one. Bots would also need to react to the switch.
- **Adaptive pressure.** If the human repeatedly reaches safety with more than 1.5 seconds to spare in Dynamic mode, try shortening the next countdown or placing safe tiles farther from their starting position.

The long-term goal is a separate Flutter and Dart version with online multiplayer. We plan to develop the mobile version in Android Studio and eventually release it on Google Play.
