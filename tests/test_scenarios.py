# snakecheck: scenario format checks.
# Copyright (C) 2026 Davis Stanko (https://davisstanko.com)
# License: GPL-3.0-only (see LICENSE.md).
"""Format invariants for the scenario files in cli/scenarios/.

Each test checks one rule over every fixture, so a failure names the rule
and the fixtures that break it. Run from the repo root:

    python -m unittest discover -s tests
"""

import glob
import json
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCENARIO_DIR = os.path.join(ROOT, "cli", "scenarios")
COORDINATE = re.compile(r"\(\s*\d+\s*,\s*\d+\s*\)")
ABSOLUTE_TURN = re.compile(
    r"\bturn\s+\d+\b"
    r"|\b\d+(?:st|nd|rd|th)\s+turn\b"
    r"|\bturn\s+(?:one|two|three|four|five|six|seven|eight|nine|ten)\b",
    re.IGNORECASE,
)
MODE_WORD = re.compile(r"\b(?:constrictor|royale|standard|duel|wrapped)\b", re.IGNORECASE)
ENGINE_OR_SELF = re.compile(
    r"\b(?:engine|minimax|voronoi|baseline|we|our|us|ours)\b", re.IGNORECASE
)


def load_scenarios():
    scenarios = []
    for path in sorted(glob.glob(os.path.join(SCENARIO_DIR, "*.json"))):
        with open(path, encoding="utf-8") as handle:
            scenarios.append((path, json.load(handle)))
    return scenarios


SCENARIOS = load_scenarios()


def all_snakes(scenario):
    payload = scenario["payload"]
    yield "you", payload["you"]
    for snake in payload["board"]["snakes"]:
        yield snake["id"], snake


class TestScenarios(unittest.TestCase):
    def test_filename_matches_name(self):
        bad = [
            f"{os.path.basename(path)} vs {scenario['name']}"
            for path, scenario in SCENARIOS
            if os.path.splitext(os.path.basename(path))[0] != scenario["name"]
        ]
        self.assertEqual(bad, [], "filename does not match the name field")

    def test_expect_schema(self):
        moves = {"up", "down", "left", "right"}
        bad = []
        for _, scenario in SCENARIOS:
            expect = scenario["expect"]
            kind = expect.get("type")
            if kind == "exact":
                if set(expect) != {"type", "move"} or expect["move"] not in moves:
                    bad.append(f"{scenario['name']}: exact needs one move")
            elif kind in ("one_of", "not"):
                if (
                    set(expect) != {"type", "moves"}
                    or not expect["moves"]
                    or not set(expect["moves"]) <= moves
                ):
                    bad.append(f"{scenario['name']}: {kind} needs moves")
            else:
                bad.append(f"{scenario['name']}: unknown expect type {kind}")
        self.assertEqual(bad, [], "expect must match the grader schema")

    def test_body_shape(self):
        bad = []
        for _, scenario in SCENARIOS:
            for label, snake in all_snakes(scenario):
                body = [(point["x"], point["y"]) for point in snake["body"]]
                if snake["head"] != snake["body"][0]:
                    bad.append(f"{scenario['name']}: {label} head is not body[0]")
                if snake["length"] != len(body):
                    bad.append(f"{scenario['name']}: {label} length != body length")
                for index, (a, b) in enumerate(zip(body, body[1:])):
                    step = abs(a[0] - b[0]) + abs(a[1] - b[1])
                    last = index == len(body) - 2
                    if step != 1 and not (last and step == 0):
                        bad.append(
                            f"{scenario['name']}: {label} body step {index} "
                            f"moves {step} cells"
                        )
        self.assertEqual(bad, [], "snake bodies must be contiguous")

    def test_notes_have_no_coordinates(self):
        bad = [
            scenario["name"]
            for _, scenario in SCENARIOS
            if COORDINATE.search(scenario.get("note", ""))
        ]
        self.assertEqual(bad, [], "notes must not use board coordinates")

    def test_hazards_are_royale(self):
        bad = []
        for _, scenario in SCENARIOS:
            payload = scenario["payload"]
            if not payload["board"].get("hazards"):
                continue
            game = payload["game"]
            if scenario.get("mode") != "royale":
                bad.append(f"{scenario['name']}: mode is not royale")
            if game.get("map") != "royale":
                bad.append(f"{scenario['name']}: game map is not royale")
            if game["ruleset"]["name"] != "standard":
                bad.append(f"{scenario['name']}: ruleset is not standard")
        self.assertEqual(bad, [], "fixtures with hazards are royale")

    def test_constrictor_health_is_full(self):
        bad = []
        for _, scenario in SCENARIOS:
            if scenario.get("mode") != "constrictor":
                continue
            for label, snake in all_snakes(scenario):
                if snake.get("health") != 100:
                    bad.append(
                        f"{scenario['name']}: {label} health {snake.get('health')}"
                    )
        self.assertEqual(bad, [], "constrictor snakes must have 100 health")

    def test_game_id_length(self):
        bad = [
            f"{scenario['name']}: {len(scenario['payload']['game']['id'])} chars"
            for _, scenario in SCENARIOS
            if len(scenario["payload"]["game"]["id"]) > 36
        ]
        self.assertEqual(bad, [], "game ids must fit a real game's 36-char UUID")

    def test_you_matches_board(self):
        bad = []
        for _, scenario in SCENARIOS:
            payload = scenario["payload"]
            you = payload["you"]
            board_you = next(
                s for s in payload["board"]["snakes"] if s["id"] == you["id"]
            )
            for field in ("body", "health", "length", "head"):
                if board_you[field] != you[field]:
                    bad.append(f"{scenario['name']}: you.{field} differs from board")
        self.assertEqual(bad, [], "you must match the board's copy of the snake")

    def test_boards_have_opponents(self):
        bad = [
            scenario["name"]
            for _, scenario in SCENARIOS
            if len(scenario["payload"]["board"]["snakes"]) < 2
            and scenario["payload"]["game"]["ruleset"]["name"] != "solo"
        ]
        self.assertEqual(bad, [], "boards need at least two snakes")

    def test_customizations_are_standard(self):
        you_standard = {"color": "#AA66CC", "head": "default", "tail": "default"}
        opponent_standards = [
            {"color": "#ef4444", "head": "default", "tail": "default"},
            {"color": "#f59e0b", "head": "default", "tail": "default"},
            {"color": "#06b6d4", "head": "default", "tail": "default"},
        ]
        bad = []
        for _, scenario in SCENARIOS:
            payload = scenario["payload"]
            you_id = payload["you"]["id"]
            opponents = [
                snake
                for snake in payload["board"]["snakes"]
                if snake["id"] != you_id
            ]
            colours = [
                (snake.get("customizations") or {}).get("color")
                for snake in payload["board"]["snakes"]
            ]
            for label, snake in all_snakes(scenario):
                if snake["id"] == you_id:
                    standard = you_standard
                    role = "you"
                else:
                    standard = opponent_standards[opponents.index(snake)]
                    role = snake["name"]
                if snake.get("customizations") != standard:
                    bad.append(
                        f"{scenario['name']}: {role} ({label}) has "
                        f"{snake.get('customizations')}, want {standard}"
                    )
            if len(set(colours)) != len(colours):
                bad.append(f"{scenario['name']}: snake colours are not distinct")
        self.assertEqual(
            bad, [], "snake customizations must match the standard set"
        )


    def test_fixtures_are_turn_zero(self):
        bad = [
            scenario["name"]
            for _, scenario in SCENARIOS
            if scenario["payload"].get("turn") != 0
        ]
        self.assertEqual(bad, [], "fixtures must be turn 0")

    def test_snakes_are_anonymized(self):
        bad = []
        for _, scenario in SCENARIOS:
            payload = scenario["payload"]
            you = payload["you"]
            board_you = next(
                s for s in payload["board"]["snakes"] if s["id"] == you["id"]
            )
            if you.get("id") != "player_id" or you.get("name") != "Player Snake":
                bad.append(f"{scenario['name']}: you identity is not anonymized")
            if board_you.get("id") != "player_id" or board_you.get("name") != "Player Snake":
                bad.append(f"{scenario['name']}: board copy of you is not anonymized")
            opponents = [
                snake
                for snake in payload["board"]["snakes"]
                if snake["id"] != you["id"]
            ]
            for index, snake in enumerate(opponents):
                if snake.get("name") != f"Opponent {index + 1}":
                    bad.append(
                        f"{scenario['name']}: opponent {index + 1} name {snake.get('name')!r}"
                    )
                if snake.get("id") != f"opp_{index}":
                    bad.append(
                        f"{scenario['name']}: opponent {index + 1} id {snake.get('id')!r}"
                    )
        self.assertEqual(bad, [], "snake names and ids must be anonymized")

    def test_snakes_have_no_shout(self):
        bad = []
        for _, scenario in SCENARIOS:
            payload = scenario["payload"]
            for label, snake in all_snakes(scenario):
                if snake.get("shout") not in (None, ""):
                    bad.append(f"{scenario['name']}: {label} has shout")
        self.assertEqual(bad, [], "fixture snakes must not carry shout text")

    def test_notes_use_relative_language(self):
        bad = [
            scenario["name"]
            for _, scenario in SCENARIOS
            if ABSOLUTE_TURN.search(scenario.get("note", ""))
        ]
        self.assertEqual(bad, [], "notes must use relative turn phrasing")

    def test_notes_do_not_restate_mode(self):
        bad = [
            scenario["name"]
            for _, scenario in SCENARIOS
            if MODE_WORD.search(scenario.get("note", ""))
        ]
        self.assertEqual(bad, [], "notes must not restate the mode")

    def test_notes_do_not_reference_engine_or_self(self):
        bad = [
            scenario["name"]
            for _, scenario in SCENARIOS
            if ENGINE_OR_SELF.search(scenario.get("note", ""))
            or "Arena game" in scenario.get("note", "")
        ]
        self.assertEqual(bad, [], "notes must not reference a specific engine or author")

    def test_game_ids_are_unique(self):
        ids = [scenario["payload"]["game"]["id"] for _, scenario in SCENARIOS]
        self.assertEqual(len(ids), len(set(ids)), "game ids must be unique")


if __name__ == "__main__":
    unittest.main()
