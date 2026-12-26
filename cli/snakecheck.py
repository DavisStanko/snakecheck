#!/usr/bin/env python3
# snakecheck: a tactical test suite for Battlesnake servers.
# Copyright (C) 2026 Davis Stanko (https://davisstanko.com)
# License: GPL-3.0-only (see LICENSE.md).
"""Check any Battlesnake for common bugs over the standard HTTP API.

Usage:
    python3 cli/snakecheck.py [BASE_URL] [-v]

The checker sends every bundled scenario to ``POST /move`` and grades the
reply against the scenario's expectation.  It uses only the Python standard
library.
"""

import argparse
import copy
import glob
import json
import os
import sys
import time
import urllib.error
import urllib.request

MOVES = ("up", "down", "left", "right")
MOVE_SET = set(MOVES)
TIMEOUT_MS = 500.0
HTTP_TIMEOUT_SEC = 3.0
HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_SCENARIOS = os.path.join(HERE, "scenarios")

ANSI_RESET = "\033[0m"
SNAKE_COLORS = ("\033[32m", "\033[31m", "\033[33m", "\033[36m")  # green, red, amber, cyan
HAZARD_BG = "\033[48;5;52m"
FOOD_COLOR = "\033[31m"


def _supports_color():
    return sys.stdout.isatty() and os.environ.get("NO_COLOR") is None


def _expected_words(expect):
    kind = expect.get("type")
    if kind == "exact":
        return str(expect.get("move"))
    if kind == "one_of":
        return ", ".join(expect.get("moves", []))
    if kind == "not":
        return "anything but " + ", ".join(expect.get("moves", []))
    return "unknown expectation"


def _satisfies(expect, move):
    kind = expect.get("type")
    if kind == "exact":
        return move == expect.get("move")
    if kind == "one_of":
        return move in expect.get("moves", [])
    if kind == "not":
        return move not in expect.get("moves", [])
    return False


def grade_reply(expect, move, elapsed_ms):
    """Return ``(status, reason)`` for a move and its measured latency.

    Public entry point for other tools (such as the web demo) that want to
    reuse the exact same grading rules as the CLI.
    """
    if not isinstance(move, str) or move not in MOVE_SET:
        return "contract", f"missing or invalid move {move!r}"
    if elapsed_ms > TIMEOUT_MS:
        return "timeout", ""
    if _satisfies(expect, move):
        return "pass", ""
    return "fail", ""


def complete_payload(payload):
    """Return a copy of a scenario payload with fields strict snakes require.

    Bundled scenarios only carry the board state and the settings they care
    about.  Real Battlesnake ``/move`` payloads also include a game timeout,
    a ruleset version, and the complete standard ruleset settings.  Snakes
    that deserialize the wire format strictly reject the partial form, so the
    checker fills in the standard defaults before sending.  Board positions,
    turns, and expectations are never changed.
    """
    completed = copy.deepcopy(payload)
    game = completed.setdefault("game", {})
    game.setdefault("timeout", 500)
    ruleset = game.setdefault("ruleset", {})
    ruleset.setdefault("name", "standard")
    ruleset.setdefault("version", "v1.0.0")
    settings = ruleset.get("settings")
    if not isinstance(settings, dict):
        settings = {}
        ruleset["settings"] = settings
    settings.setdefault("foodSpawnChance", 15)
    settings.setdefault("minimumFood", 1)
    settings.setdefault("hazardDamagePerTurn", 14)
    settings.setdefault("hazardMap", "")
    settings.setdefault("hazardMapAuthor", "")
    settings.setdefault("hazardMapName", "")
    settings.setdefault("royale", {"shrinkEveryNTurns": 25})
    board = completed.setdefault("board", {})
    board.setdefault("food", [])
    board.setdefault("hazards", [])
    board.setdefault("snakes", [])
    for snake in board.get("snakes") or []:
        if isinstance(snake, dict):
            snake.setdefault("shout", "")
    you = completed.get("you")
    if isinstance(you, dict):
        you.setdefault("shout", "")
    return completed


def _snake_letter(index):
    if index < 26:
        return chr(ord("A") + index)
    return "?"


def _render_board(payload, color):
    board = payload.get("board", {})
    width = int(board.get("width", 11))
    height = int(board.get("height", 11))
    snakes = board.get("snakes", []) or []
    you = payload.get("you", {}) or {}
    you_id = you.get("id")

    ordered = []
    for s in snakes:
        if s.get("id") == you_id:
            ordered.append(s)
    for s in snakes:
        if s.get("id") != you_id:
            ordered.append(s)

    letters = {}
    colors = {}
    opp_index = 0
    for s in ordered:
        sid = s.get("id")
        if sid == you_id:
            letters[sid] = "Y"
            colors[sid] = SNAKE_COLORS[0]
        else:
            letters[sid] = _snake_letter(opp_index)
            colors[sid] = SNAKE_COLORS[1 + (opp_index % (len(SNAKE_COLORS) - 1))]
            opp_index += 1

    # Most specific glyph per cell: head (uppercase) beats body (lowercase).
    head_at = {}
    body_at = {}
    for s in ordered:
        sid = s.get("id")
        body = s.get("body", []) or []
        for i, seg in enumerate(body):
            key = (int(seg.get("x", 0)), int(seg.get("y", 0)))
            if i == 0:
                head_at[key] = sid
            else:
                body_at.setdefault(key, sid)

    food = {(int(f.get("x", 0)), int(f.get("y", 0))) for f in (board.get("food") or [])}
    hazards = {(int(h.get("x", 0)), int(h.get("y", 0))) for h in (board.get("hazards") or [])}

    def cell(x, y):
        key = (x, y)
        hazard = key in hazards
        glyph = None
        col = ""
        if key in head_at:
            sid = head_at[key]
            glyph = letters[sid].upper()
            col = colors[sid] if color else ""
        elif key in body_at:
            sid = body_at[key]
            glyph = letters[sid].lower()
            col = colors[sid] if color else ""
        elif key in food:
            glyph = "\u25cf"  # ●
            col = FOOD_COLOR if color else ""
        elif hazard:
            glyph = " " if color else "\u2592"  # solid shade with color; ▒ without
        else:
            glyph = "\u00b7"  # ·

        content = glyph + " "
        if hazard and color:
            return f"{HAZARD_BG}{col}{content}{ANSI_RESET}"
        if col:
            return f"{col}{content}{ANSI_RESET}"
        return content

    lines = []
    gutter = 4
    header = " " * (gutter + 1) + "".join(f"{x:<2}" for x in range(width))
    lines.append(header)
    for y in range(height - 1, -1, -1):
        cells = "".join(cell(x, y) for x in range(width))
        lines.append(f"{y:>{gutter}} {cells}")

    lines.append("")
    for s in ordered:
        sid = s.get("id")
        letter = letters[sid]
        tag = "(you)" if sid == you_id else "     "
        col = colors[sid] if color else ""
        reset = ANSI_RESET if color else ""
        lines.append(
            f"  {col}{letter}{reset} {tag}  len {int(s.get('length', len(s.get('body', [])))):>2} "
            f"\u00b7 hp {int(s.get('health', 0)):>2}"
        )
    return "\n".join(lines)


def _legend():
    return (
        "Legend: Y/y = you (green); A/a, B/b, C/c = opponents (red, amber, cyan); "
        "uppercase = head, lowercase = body. \u25cf food, \u00b7 empty, "
        "shaded blocks = hazard (\u2592 when color is off). Rows are labelled by y, 10 at the top."
    )


def _post_move(base_url, payload):
    data = json.dumps(complete_payload(payload)).encode("utf-8")
    req = urllib.request.Request(
        base_url.rstrip("/") + "/move",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    start = time.perf_counter()
    with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT_SEC) as resp:
        body = resp.read()
    elapsed_ms = (time.perf_counter() - start) * 1000.0
    return elapsed_ms, body


def _verify_endpoint(base_url):
    try:
        req = urllib.request.Request(base_url.rstrip("/"), method="GET")
        with urllib.request.urlopen(req, timeout=10.0) as resp:
            resp.read()
        return True, ""
    except Exception as exc:  # noqa: BLE001 - report any connection problem
        return False, str(exc)


def _load_scenarios(path):
    files = sorted(glob.glob(os.path.join(path, "*.json")))
    scenarios = []
    for filename in files:
        with open(filename, encoding="utf-8") as f:
            scenarios.append(json.load(f))
    return scenarios


def _print_result_block(result, color):
    name = result["name"]
    expect = result["expect"]
    payload = result["payload"]
    mode = result.get("mode", "standard")
    turn = payload.get("turn", 0)
    turn_suffix = f", turn {turn}" if turn else ""
    status = result["status"]
    print(status.upper())
    print(name)
    if status == "timeout":
        print(f"{mode}{turn_suffix}, reply {result['elapsed_ms']:.0f} ms (limit {TIMEOUT_MS:.0f} ms)")
    elif status == "contract":
        print(f"{mode}{turn_suffix}, invalid reply: {result['reason']} ({result['elapsed_ms']:.0f} ms)")
    else:
        print(f"{mode}{turn_suffix}, reply {result['elapsed_ms']:.0f} ms")
    note = (result.get("note") or "").strip()
    if note:
        print("note: " + " ".join(note.split()))
    print()
    print(_render_board(payload, color))
    print()
    played = result.get("played") or "\u2014"
    print(f"  accepted: {_expected_words(expect)}        played: {played}")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Check a Battlesnake for common bugs over the standard HTTP API."
    )
    parser.add_argument("base_url", nargs="?", default="http://localhost:8000",
                        help="snake base URL (default: http://localhost:8000)")
    parser.add_argument("-v", "--verbose", action="store_true",
                        help="print a board block for every failure")
    parser.add_argument("--scenarios", default=DEFAULT_SCENARIOS,
                        help="scenario directory (default: bundled cli/scenarios/)")
    args = parser.parse_args(argv)

    color = _supports_color()
    if args.verbose:
        print(_legend())
        print()

    ok, err = _verify_endpoint(args.base_url)
    if not ok:
        print(f"Error: no Battlesnake answered GET / at {args.base_url}: {err}", file=sys.stderr)
        return 2

    scenarios = _load_scenarios(args.scenarios)
    if not scenarios:
        print(f"Error: no scenario files found in {args.scenarios}", file=sys.stderr)
        return 2

    passed = failed = timed_out = contract = 0
    block_state = {"printed": False}
    wall_start = time.perf_counter()
    slowest_ms = -1.0
    slowest_name = ""

    for scenario in scenarios:
        name = scenario.get("name", "unnamed")
        payload = scenario["payload"]
        expect = scenario["expect"]
        note = scenario.get("note", "")
        mode = scenario.get("mode", "standard")
        result = {
            "name": name,
            "payload": payload,
            "expect": expect,
            "note": note,
            "mode": mode,
            "elapsed_ms": 0.0,
            "played": None,
            "status": "fail",
            "reason": "",
        }
        try:
            elapsed_ms, body = _post_move(args.base_url, payload)
            result["elapsed_ms"] = elapsed_ms
            if elapsed_ms > slowest_ms:
                slowest_ms = elapsed_ms
                slowest_name = name
            try:
                reply = json.loads(body.decode("utf-8"))
            except Exception:
                result["status"] = "contract"
                result["reason"] = "reply is not valid JSON"
                contract += 1
                _emit(result, args.verbose, color, block_state)
                continue
            move = reply.get("move") if isinstance(reply, dict) else None
            result["played"] = move
            status, reason = grade_reply(expect, move, elapsed_ms)
            result["status"] = status
            result["reason"] = reason
            if status == "pass":
                passed += 1
            elif status == "fail":
                failed += 1
            elif status == "timeout":
                timed_out += 1
            else:
                contract += 1
            _emit(result, args.verbose, color, block_state)
        except urllib.error.HTTPError as exc:
            result["elapsed_ms"] = (time.perf_counter() - wall_start) * 1000.0
            result["status"] = "contract"
            result["reason"] = f"HTTP {exc.code}"
            contract += 1
            _emit(result, args.verbose, color, block_state)
        except urllib.error.URLError as exc:
            result["status"] = "contract"
            result["reason"] = f"connection error: {exc.reason}"
            contract += 1
            _emit(result, args.verbose, color, block_state)
        except Exception as exc:  # noqa: BLE001 - a broken snake should not crash the checker
            result["status"] = "contract"
            result["reason"] = f"request failed: {exc}"
            contract += 1
            _emit(result, args.verbose, color, block_state)

    total_sec = time.perf_counter() - wall_start
    slowest = f"{slowest_ms:.0f} ms ({slowest_name})" if slowest_ms >= 0 else "n/a"
    print()
    print(
        f"{passed} passed, {failed} failed, {timed_out} timeout, {contract} contract "
        f"in {total_sec:.1f}s; slowest reply {slowest}"
    )
    return 0 if (failed == 0 and timed_out == 0 and contract == 0) else 1


def _emit(result, verbose, color, state=None):
    if verbose or result["status"] != "pass":
        if state and state.get("printed"):
            print("\u2500" * 64)
        _print_result_block(result, color)
        if state is not None:
            state["printed"] = True


if __name__ == "__main__":
    sys.exit(main())
