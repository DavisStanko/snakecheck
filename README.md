# snakecheck

**Check your Battlesnake for common bugs in under a minute.**

`snakecheck` sends pre-made board states to your Battlesnake's HTTP API and checks the moves it returns. Uses only the Python standard library.

Start your snake locally on port 8000, then run:

```bash
git clone [https://github.com/DavisStanko/snakecheck.git](https://github.com/DavisStanko/snakecheck.git)
cd snakecheck
python3 snakecheck.py http://localhost:8000
```

Your snake must already be running and answer `GET /`. The checker verifies that first, then sends every bundled scenario to `POST /move`.

## What it checks

The scenarios cover common mistakes: walls, self and opponent bodies, non-receding constrictor tails, dead-end pockets, head-to-head threats, wrap arithmetic, Royale hazards, and starvation. Each scenario grades your move using one of three rules:

- **exact**: one specific move is correct.
- **one_of**: any of a set of moves is accepted.
- **not**: any move except the listed one(s) is accepted.

A reply is a **timeout** if it takes longer than 500 ms, and an **invalid response** if it is not valid JSON or does not contain one of `up`, `down`, `left`, `right`. Both are reported separately from wrong moves.

## Output

By default, every failure prints a board block:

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

Run with `-v` to print the board block for passing scenarios too.

Uppercase letters are heads, lowercase are bodies. `Y` is you; `A`, `B`, `C` are opponents. Food is `●`, empty is `·`, and hazards are shaded (`▒` when empty). Colors show up in a terminal and turn off automatically when output is piped.

## Adding a scenario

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

`payload` is a complete standard Battlesnake `/move` payload. `game.ruleset.name` selects the ruleset (`standard`, `duel`, `royale`, `constrictor`, `wrapped`). Use a unique `game.id` per scenario so servers that cache per game cannot carry state between checks.

## License

This project uses the GPL-3.0 license. See the [LICENSE.md](LICENSE.md) file for details.
