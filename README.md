# snakecheck

**Check your Battlesnake for common bugs in under a minute.**

`snakecheck` sends pre-made board states to your Battlesnake's HTTP API and checks the moves it returns. The repository contains three parts of one project:

- `cli/snakecheck.py` — the command-line checker and grading code.
- `cli/scenarios/` — the shared tactical positions used by both the CLI and the web demo.
- `app/`, `api/`, and the Next.js config at the repository root — the web frontend and Python API behind the live demo at [snakecheck.davisstanko.com](https://snakecheck.davisstanko.com).

<p align="center">
  <img src="screenshot.jpg" alt="Snakecheck web demo screenshot" />
</p>

## Live web demo

Open [snakecheck.davisstanko.com](https://snakecheck.davisstanko.com), enter a snake URL, and the page runs the full suite in scenario order, one check at a time, showing each board, the played move, latency, and the verdict as results arrive.

The web app reads the same `cli/scenarios/` JSON as the CLI and uses the same grading helpers from `cli/snakecheck.py`. Run results live in page state only: there is no database or account system.

The web version cannot reach a visitor's local or private snake. For that, use the CLI below; it runs the same scenarios and grading locally in under a minute.

## CLI checker

Start your snake locally on port 8000, then run:

```bash
git clone https://github.com/DavisStanko/snakecheck.git
cd snakecheck
python3 cli/snakecheck.py http://localhost:8000
```

Your snake must already be running and answer `GET /` and `POST /move`.

### What it checks

The scenarios cover common mistakes: avoid walls, self and opponent bodies, non-receding constrictor tails, dead-end pockets, head-to-head threats, hazards, starvation, and placement when a win is unreachable. Each scenario grades your move using one of three rules:

- **exact**: one specific move is correct.
- **one_of**: any of a set of moves is accepted.
- **not**: any move except the listed one(s) is accepted.

A reply is a **timeout** if it takes longer than 500 ms, and is an **invalid response** if it is not valid JSON or does not contain one of `up`, `down`, `left`, `right`. Both are reported separately from wrong moves.

### Output

By default, every failure prints a board block:

```
FAIL
test_duel_must_keep_opponent_cornered
duel, turn 78, reply 187 ms
note: move up to preserve the forced corner line

     0 1 2 3 4 5 6 7 8 9 10
  10 · · · · · · · · · · · 
   9 · · · · · · · · · · · 
   8 · · · · · · · · · · · 
   7 · · · · · · · · · Y · 
   6 · · · · · · · · y y A 
   5 · ● ● · y y y y y · a 
   4 · · · · y · · · · a a 
   3 · · · · · · · · · a · 
   2 · · · · · · · · · a · 
   1 · · · · · · · · · a · 
   0 · · · · · · a a a a · 

  Y (you)  len  9 · hp 99
  A        len 11 · hp 89

  accepted: up        played: left
```

Blocks are separated by a horizontal rule. Run with `-v` to print the board block for passing scenarios too.

Uppercase letters are heads, lowercase are bodies. `Y` is you; `A`, `B`, `C` are opponents. Food is `●`, empty is `·`, and hazards are shaded (`▒` when color is off). Colors show up in a terminal and turn off automatically when output is piped.

## Adding a scenario

Add a JSON file to `cli/scenarios/`:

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

## Web app

The Next.js app lives at the repository root so Vercel can build it with the default root directory. The API routes are Python serverless functions in `api/`.

- `POST /api/snake-info` validates the snake URL, calls `GET` on the snake, and returns its display info.
- `POST /api/check` validates the URL, loads one scenario from `cli/scenarios/`, POSTs the completed scenario payload to `<snakeUrl>/move`, measures latency, and returns the board, expectation, played move, latency, and verdict.
- URL validation resolves every address and rejects private, loopback, link-local, reserved, and cloud metadata ranges before any outbound request. Redirects are not followed. Snake-info requests time out after 5 seconds; checks are given up on at 500 ms. Response bodies are capped at 64 KB.
- Checks run sequentially in scenario order: each request goes out only after the previous result has rendered.
- Head and tail SVGs are vendored under `public/customizations`. A scheduled workflow refreshes them, and names it has not mirrored yet render as the default asset.

To work on the web app locally:

```bash
npm ci
npm run dev
```

`npm run dev` starts the Next.js dev server and the local Python API server together. Run `npm run lint` and `npm run build` to check the production build.

## Development

Run the Python scenario format tests from the repository root:

```bash
python -m unittest discover -s tests
```

## License

This project uses the GPL-3.0 license. See the [LICENSE.md](LICENSE.md) file for details.
