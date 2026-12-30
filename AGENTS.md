# AGENTS.md

Rules for working in this repo. snakecheck is a tactical test suite for Battlesnake servers: each scenario in `cli/scenarios/` is one board position, the expected reply, and a note explaining the tactic. The suite is consumed downstream by the Battlesnake pre-flight and A/B pipeline as a vendored checkout, and by the web checker at the repository root, so a malformed scenario breaks checks outside this repo.

## Adding or changing a scenario

- Open a PR. Its description must contain a board representation of the position (an ASCII grid with every snake, food, and hazard) so the position can be reviewed without opening the JSON.
- The pass set must contain every correct move. Grade `exact` only when one move is correct; when two or more moves are correct, grade `one_of` with all of them. A graded move that only ties an ungraded move is a misgrade.
- Judge moves against opponents that move. A move that dies to an ordinary opponent reply (a head dropping onto a contested cell, a longer snake taking a free head-on, an opponent sealing the only exit) is not correct, even when it survives against frozen opponents. Frozen-opponent survival proves nothing for a contested cell.
- A scenario where every move dies to ordinary opponent play, or where the graded move only wins a coin flip, does not belong in the suite.
- Name scenarios `test_<mode>_<description>` and keep the filename identical to the `name` field. When removing a scenario from a numbered series, renumber the rest of the series from 1.

## Scenario format

- Fixtures are turn 0. Notes use relative phrasing ("in two turns", "on the turn after"), never absolute turn numbers.
- Notes state the tactic in plain language: what is blocked, why, and what the played move buys. Never restate the mode, never reference a specific engine or the snake under test, and never use board coordinates.
- A fixture with hazards on the board is royale, whatever its name says. The mode field, the filename prefix, and the payload ruleset must agree.
- Fixtures are anonymous: the snake under test uses the placeholder name `Player Snake` and id `player_id`; Opponent 1, Opponent 2, Opponent 3 use ids `opp_0`, `opp_1`, `opp_2` in board order, with default head and tail and fixed colours (Opponent 1 #ef4444, Opponent 2 #f59e0b, Opponent 3 #06b6d4). Never put real snake names, real snake ids, real game ids, or shout text in a fixture; game ids are unique opaque per-scenario UUIDs.
- Every fixture gives the snake under test the same placeholder customization: colour #AA66CC, default head, default tail, in both the `you` object and its copy on the board. Never put a real snake's customization in a fixture. All four snake colours in a fixture are distinct. The placeholder is a display fallback only: the web checker shows the tested snake's own customization, read from its GET / reply, in its place.
- Snake bodies must be contiguous. A repeated final point is the just-ate marker (that snake's tail does not move on the first turn) and is the one allowed exception to one-cell steps.
- Keep the JSON formatting as it is (2-space indent). Never reformat a whole file for a one-line change.
