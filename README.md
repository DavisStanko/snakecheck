# snakecheck

Test runner that posts deterministic tactical positions to your Battlesnake's HTTP API and grades the moves. Uses only the Python standard library.

## Usage

Start your snake locally (the example below assumes port `8000`), then run:

```bash
git clone [https://github.com/DavisStanko/snakecheck.git](https://github.com/DavisStanko/snakecheck.git)
cd snakecheck
python3 snakecheck.py http://localhost:8000
```

The runner checks `GET /` first to verify your server is up, then sends each scenario to `POST /move`.

## What it checks

The bundled scenarios test common tactical mistakes across walls, self/opponent bodies, constrictor tails, dead-end pockets, head-to-head threats, wrap arithmetic, Royale hazards, and starvation.

Each scenario grades your snake's move using one of three rules:

- `exact`: one specific move is valid.
- `one_of`: any move in a given list is valid.
- `not`: any move except the listed ones is valid.

Replies taking longer than 500 ms are marked as timeouts. Invalid JSON or replies missing a valid direction (`up`, `down`, `left`, `right`) are marked as invalid responses.

## Output

Failed scenarios print an ASCII board:

```
FAIL test_duel_turn_78_must_keep_opponent_cornered — duel, turn 78, reply 187 ms
note: move up to preserve the forced corner line

      0  1  2  3  4  5  6  7  8  9  10
  10  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·
   9  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·
   8  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·
   7  ·  ·  ·  ·  ·  ·  ·  ·  ·  Y  ·
   6  ·  ·  ·  ·  ·  ·  ·  ·  y  y  A
   5  ·  ●  ●  ·  y  y  y  y  y  ·  a
   4  ·  ·  ·  ·  y  ·  ·  ·  ·  a  a
   3  ·  ·  ·  ·  ·  ·  ·  ·  ·  a  ·
   2  ·  ·  ·  ·  ·  ·  ·  ·  ·  a  ·
   1  ·  ·  ·  ·  ·  ·  ·  ·  ·  a  ·
   0  ·  ·  ·  ·  ·  ·  a  a  a  a  ·

  Y (you)  len  9 · hp 99
  A        len 11 · hp 89

  accepted: up        played: left
```

Pass `-v` to print the board block for passing scenarios as well.

**Legend:**
- `Y` / `y`: your head and body
- `A`, `B`, `C` / `a`, `b`, `c`: opponent heads and bodies
- `●`: food
- `▒`: hazard (shaded on empty tiles)
- `·`: empty tile

ANSI colors are enabled in TTY terminals and disabled when piped.

## Adding scenarios

Drop a JSON file into `scenarios/`:

```json
{
  "name": "my_scenario",
  "mode": "standard",
  "note": "why this position matters",
  "expect": {"type": "exact", "move": "up"},
  "payload": {
    "game": {"id": "my_scenario", "ruleset": {"name": "standard", "settings": {}}},
    "turn": 0,
    "board": {"width": 11, "height": 11, "food": [], "hazards": [], "snakes": []},
    "you": {}
  }
}
```

`payload` is a standard Battlesnake `/move` request body. Supported values for `game.ruleset.name` are `standard`, `duel`, `royale`, `constrictor`, and `wrapped`. Give each scenario a unique `game.id` so stateful servers don't leak cached game state between checks.

## License

GPL-3.0. See [LICENSE.md](LICENSE.md).
