# snakecheck

Sends pre-made board states to your Battlesnake and checks the moves it returns. Uses only the Python standard library.

## Usage

Start your snake locally on port `8000`, then run:

```bash
git clone [https://github.com/DavisStanko/snakecheck.git](https://github.com/DavisStanko/snakecheck.git)
cd snakecheck
python3 snakecheck.py http://localhost:8000
```

It hits `GET /` first to make sure your server is up, then sends each board to `POST /move`.

## What it checks

The tests cover common mistakes: walls, bodies, constrictor tails, dead-end pockets, head-to-heads, wrap math, Royale hazards, and starvation.

Each test grades your move using one of three rules:

- `exact`: must return one specific move.
- `one_of`: must return one of the listed moves.
- `not`: must return any move except the listed ones.

Moves that take longer than 500 ms count as timeouts. Invalid JSON or replies missing `up`, `down`, `left`, or `right` count as invalid responses.

## Output

Failed tests print the board:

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

Run with `-v` to print the board for passing tests too.

- `Y` / `y`: your head and body
- `A`, `B`, `C` / `a`, `b`, `c`: opponent heads and bodies
- `●`: food
- `▒`: hazard
- `·`: empty tile

Colors show up in a terminal and turn off automatically if you pipe the output.

## Adding scenarios

Put a JSON file in `scenarios/`:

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

`payload` is a normal Battlesnake `/move` request. `game.ruleset.name` can be `standard`, `duel`, `royale`, `constrictor`, or `wrapped`. Give each scenario a unique `game.id` so your snake doesn't mix up cached game state between tests.

## License

GPL-3.0. See [LICENSE.md](LICENSE.md).# snakecheck

Sends pre-made board states to your Battlesnake and checks the moves it returns. Uses only the Python standard library.

## Usage

Start your snake locally on port `8000`, then run:

```bash
git clone [https://github.com/DavisStanko/snakecheck.git](https://github.com/DavisStanko/snakecheck.git)
cd snakecheck
python3 snakecheck.py http://localhost:8000
```

It hits `GET /` first to make sure your server is up, then sends each board to `POST /move`.

## What it checks

The tests cover common mistakes: walls, bodies, constrictor tails, dead-end pockets, head-to-heads, wrap math, Royale hazards, and starvation.

Each test grades your move using one of three rules:

- `exact`: must return one specific move.
- `one_of`: must return one of the listed moves.
- `not`: must return any move except the listed ones.

Moves that take longer than 500 ms count as timeouts. Invalid JSON or replies missing `up`, `down`, `left`, or `right` count as invalid responses.

## Output

Failed tests print the board:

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

Run with `-v` to print the board for passing tests too.

- `Y` / `y`: your head and body
- `A`, `B`, `C` / `a`, `b`, `c`: opponent heads and bodies
- `●`: food
- `▒`: hazard
- `·`: empty tile

Colors show up in a terminal and turn off automatically if you pipe the output.

## Adding scenarios

Put a JSON file in `scenarios/`:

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

`payload` is a normal Battlesnake `/move` request. `game.ruleset.name` can be `standard`, `duel`, `royale`, `constrictor`, or `wrapped`. Give each scenario a unique `game.id` so your snake doesn't mix up cached game state between tests.

## License

GPL-3.0. See [LICENSE.md](LICENSE.md).# snakecheck

**Test your Battlesnake for common bugs. It takes less than one minute.**

snakecheck sends test positions to your snake and checks the moves it sends back. Each position has a correct move. If your snake picks a bad move, snakecheck shows you the board and tells you what went wrong.

You need Python 3. There is nothing to install and nothing to set up.

## Run it

Your snake must be running first. Then run:

```bash
git clone https://github.com/DavisStanko/snakecheck.git
cd snakecheck
python3 snakecheck.py http://localhost:8000
```

First, snakecheck checks that your snake answers `GET /`. Then it sends each test position to `POST /move` and checks the reply.

## What it tests

Each test position comes from a real mistake in a real game. The tests cover:

- walls and your own body
- the bodies of other snakes
- tails in constrictor mode
- dead ends with no way out
- head-to-head moves
- wrapped boards
- hazards in Royale mode
- food and starvation

Each test expects one of three things:

- **exact** — only one move is correct.
- **one_of** — a few moves are correct. Any of them passes.
- **not** — any move passes, except the moves on the list.

A reply also fails if:

- it takes more than 500 ms. This is a **timeout** failure.
- it is not valid JSON, or the move is not `up`, `down`, `left`, or `right`. This is a **contract** failure.

Timeouts and contract failures are reported separately from wrong moves. If any test fails, the program exits with a non-zero code. You can use it as a gate in a script or in CI.

## Output

When a test fails, snakecheck prints the board:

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

Passed tests are only counted. They do not print. With `-v`, every test prints its board, pass or fail:

```
PASS test_duel_turn_78_must_keep_opponent_cornered — duel, turn 78, reply 12 ms
...
  accepted: up        played: up
```

How to read the board:

- Uppercase letters are heads. Lowercase letters are bodies.
- `Y` is your snake. `A`, `B`, and `C` are the other snakes.
- `●` is food. `·` is an empty square. `▒` is a hazard square with nothing on it.
- On a terminal, the board uses colour. When the output goes to a file or a pipe, colour is off. The letters still show which snake is which.

## Add a test

Add one JSON file to `scenarios/`:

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

`payload` is a full Battlesnake `/move` request, in the normal API format. `game.ruleset.name` sets the game mode: `standard`, `duel`, `royale`, `constrictor`, or `wrapped`. Give each test a different `game.id`. Some servers remember old games, and a new id stops one test from changing the result of the next test.

## License

This project uses the GPL-3.0 license. See the [LICENSE.md](LICENSE.md) file for details.
