#!/usr/bin/env python3
# Copyright (C) 2026 Christophe Pallier
#
# SPDX-License-Identifier: Apache-2.0

"""Generate per-game US-keyboard control diagrams (SVG) for the pygame-classic-games ports.

Why this exists
---------------
The games read SDL *scancodes* (physical key positions), which are pinned to the
US-QWERTY layout regardless of OS locale. So a diagram of a US keyboard with the
relevant physical positions highlighted is exactly what an AZERTY / QWERTZ user
needs: find the spot here, press the same spot on your own board.

Usage
-----
    python3 gen_keyboard.py                 # write keyboard.svg into every game dir
    python3 gen_keyboard.py --root ..       # override where the game dirs live
    python3 gen_keyboard.py --game soccer-go   # regenerate a single game
    python3 gen_keyboard.py --stdout --game soccer-go > /tmp/soccer.svg

By default the game directories are taken to be siblings of this repo (i.e. the
parent directory), so a checkout laid out as

    pygame_classic_games/
      keyboard-generator/   <- this repo
      soccer-go/
      boing-go/
      ...

works with no arguments. The SVG is written to ``<root>/<game>/keyboard.svg``.

The key set for each game must match the scancodes it actually reads. To re-derive
them:  grep -rhoE 'SCANCODE_[A-Z0-9_]+' <game>/*.go | sort -u
"""
import argparse
import html
import os

# --------------------------------------------------------------------------- #
# Keyboard layout (ANSI). Each key: (id, label, width_in_units).
# --------------------------------------------------------------------------- #
ROWS = [
    [("BACKTICK", "`", 1), ("1", "1", 1), ("2", "2", 1), ("3", "3", 1),
     ("4", "4", 1), ("5", "5", 1), ("6", "6", 1), ("7", "7", 1),
     ("8", "8", 1), ("9", "9", 1), ("0", "0", 1), ("MINUS", "-", 1),
     ("EQUALS", "=", 1), ("BACKSPACE", "←", 2)],
    [("TAB", "Tab", 1.5), ("Q", "Q", 1), ("W", "W", 1), ("E", "E", 1),
     ("R", "R", 1), ("T", "T", 1), ("Y", "Y", 1), ("U", "U", 1),
     ("I", "I", 1), ("O", "O", 1), ("P", "P", 1), ("LBRACKET", "[", 1),
     ("RBRACKET", "]", 1), ("BACKSLASH", "\\", 1.5)],
    [("CAPS", "Caps", 1.75), ("A", "A", 1), ("S", "S", 1), ("D", "D", 1),
     ("F", "F", 1), ("G", "G", 1), ("H", "H", 1), ("J", "J", 1),
     ("K", "K", 1), ("L", "L", 1), ("SEMICOLON", ";", 1),
     ("QUOTE", "'", 1), ("ENTER", "Enter", 2.25)],
    [("LSHIFT", "Shift", 2.25), ("Z", "Z", 1), ("X", "X", 1), ("C", "C", 1),
     ("V", "V", 1), ("B", "B", 1), ("N", "N", 1), ("M", "M", 1),
     ("COMMA", ",", 1), ("PERIOD", ".", 1), ("SLASH", "/", 1),
     ("RSHIFT", "Shift", 2.75)],
    [("LCTRL", "Ctrl", 1.25), ("LWIN", "Win", 1.25), ("LALT", "Alt", 1.25),
     ("SPACE", "Space", 6.25), ("RALT", "Alt", 1.25), ("RWIN", "Win", 1.25),
     ("MENU", "Menu", 1.25), ("RCTRL", "Ctrl", 1.25)],
]

# Geometry (px).
U = 54          # px per key unit (pitch)
G = 6           # gap between keys
KH = 48         # key height
RP = 54         # row pitch (KH + gap)
MX = 20         # left margin
MTOP = 20       # top margin for the Esc row
ESC_ROW_Y = MTOP
MAIN_TOP = MTOP + RP + 8

# Colours.
CARD_BG = "#f6f8fa"
KEY_FILL = "#ffffff"
KEY_STROKE = "#c9ccd1"
KEY_TEXT = "#3a3f45"
GROUPS = {
    "main": ("#2f81f7", "#ffffff"),     # single-player / player 1
    "p1": ("#2f81f7", "#ffffff"),
    "p2": ("#f08c00", "#ffffff"),
    "neutral": ("#6e7781", "#ffffff"),  # start / quit / menu
}


def render(title, highlights, two_player=False):
    """highlights: dict of key-id -> (group, action_label)."""
    parts = []
    total_w = MX * 2 + 15 * U + 0.5 * U + 3 * U
    total_h = MAIN_TOP + 5 * RP + 70
    parts.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total_w:.0f} {total_h:.0f}" '
        f'font-family="-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif" '
        f'role="img" aria-label="{html.escape(title)} keyboard controls">')
    parts.append(
        f'<rect x="0" y="0" width="{total_w:.0f}" height="{total_h:.0f}" '
        f'rx="14" fill="{CARD_BG}"/>')

    def draw_key(x, y, w, kid, label):
        hi = highlights.get(kid)
        if hi:
            grp, action = hi
            fill, txt = GROUPS[grp]
            stroke = fill
        else:
            fill, txt, stroke, action = KEY_FILL, KEY_TEXT, KEY_STROKE, None
        rw, rh = w * U - G, KH
        parts.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{rw:.1f}" height="{rh}" '
            f'rx="7" fill="{fill}" stroke="{stroke}" stroke-width="1.3"/>')
        if action:
            parts.append(
                f'<text x="{x+rw/2:.1f}" y="{y+20:.1f}" text-anchor="middle" '
                f'font-size="15" font-weight="600" fill="{txt}">{html.escape(label)}</text>')
            parts.append(
                f'<text x="{x+rw/2:.1f}" y="{y+37:.1f}" text-anchor="middle" '
                f'font-size="9.5" fill="{txt}" opacity="0.92">{html.escape(action)}</text>')
        else:
            parts.append(
                f'<text x="{x+rw/2:.1f}" y="{y+rh/2+5:.1f}" text-anchor="middle" '
                f'font-size="14" fill="{txt}">{html.escape(label)}</text>')

    # Esc (top-left, own row).
    draw_key(MX, ESC_ROW_Y, 1.25, "ESC", "Esc")

    # Main block.
    for ri, row in enumerate(ROWS):
        y = MAIN_TOP + ri * RP
        x = MX
        for kid, label, w in row:
            draw_key(x, y, w, kid, label)
            x += w * U

    # Arrow cluster (right of the main block).
    ax = MX + 15 * U + 0.5 * U
    up_y = MAIN_TOP + 3 * RP
    bot_y = MAIN_TOP + 4 * RP
    draw_key(ax + 1 * U, up_y, 1, "UP", "↑")
    draw_key(ax + 0 * U, bot_y, 1, "LEFT", "←")
    draw_key(ax + 1 * U, bot_y, 1, "DOWN", "↓")
    draw_key(ax + 2 * U, bot_y, 1, "RIGHT", "→")

    # Caption / legend.
    cy = MAIN_TOP + 5 * RP + 22
    parts.append(
        f'<text x="{MX}" y="{cy:.1f}" font-size="13" fill="#57606a">'
        f'Coloured keys = used in <tspan font-weight="700">{html.escape(title)}</tspan>. '
        f'Positions are physical (US layout) — press the same spot on your keyboard.</text>')
    if two_player:
        ly = cy + 22
        parts.append(f'<rect x="{MX}" y="{ly-11:.0f}" width="14" height="14" rx="3" fill="#2f81f7"/>')
        parts.append(f'<text x="{MX+20}" y="{ly:.0f}" font-size="13" fill="#57606a">Player 1</text>')
        parts.append(f'<rect x="{MX+95}" y="{ly-11:.0f}" width="14" height="14" rx="3" fill="#f08c00"/>')
        parts.append(f'<text x="{MX+115}" y="{ly:.0f}" font-size="13" fill="#57606a">Player 2</text>')
        parts.append(f'<rect x="{MX+190}" y="{ly-11:.0f}" width="14" height="14" rx="3" fill="#6e7781"/>')
        parts.append(f'<text x="{MX+210}" y="{ly:.0f}" font-size="13" fill="#57606a">Both / menu</text>')

    parts.append('</svg>')
    return "\n".join(parts)


def m(*items):
    """Build a highlight dict from ('KEY IDS', group, label) tuples."""
    d = {}
    for ids, grp, label in items:
        for k in ids.split():
            d[k] = (grp, label)
    return d


# --------------------------------------------------------------------------- #
# Per-game key maps. Keys must match the scancodes each game reads.
# --------------------------------------------------------------------------- #
GAMES = {
    "avenger-go": dict(title="Avenger", two_player=False, hl=m(
        ("LEFT RIGHT UP DOWN", "main", "Move"),
        ("SPACE ENTER Z X LCTRL", "main", "Fire"),
        ("ESC", "neutral", "Quit"),
    )),
    "boing-go": dict(title="Boing", two_player=True, hl=m(
        ("A UP", "p1", "Up"),
        ("Z DOWN", "p1", "Down"),
        ("K", "p2", "Up"),
        ("M", "p2", "Down"),
        ("SPACE ENTER", "neutral", "Start"),
        ("ESC", "neutral", "Quit"),
    )),
    "cavern-go": dict(title="Cavern", two_player=False, hl=m(
        ("LEFT RIGHT", "main", "Move"),
        ("UP", "main", "Jump"),
        ("SPACE", "main", "Blow"),
        ("ENTER", "main", "Start"),
        ("ESC", "neutral", "Quit"),
    )),
    "eggzy-go": dict(title="Eggzy", two_player=False, hl=m(
        ("LEFT RIGHT UP DOWN", "main", "Move"),
        ("SPACE ENTER", "main", "Jump"),
        ("Z", "main", "Dash"),
        ("ESC", "neutral", "Quit"),
    )),
    "kinetix-go": dict(title="Kinetix", two_player=False, hl=m(
        ("LEFT RIGHT", "main", "Move bat"),
        ("SPACE ENTER", "main", "Fire"),
        ("ESC", "neutral", "Quit"),
    )),
    "leadingedge-go": dict(title="Leading Edge", two_player=False, hl=m(
        ("LEFT RIGHT", "main", "Steer"),
        ("LCTRL Z SPACE ENTER", "main", "Accel."),
        ("LSHIFT X", "neutral", "Brake"),
        ("ESC", "neutral", "End race"),
    )),
    "myriapod-go": dict(title="Myriapod", two_player=False, hl=m(
        ("LEFT RIGHT UP DOWN", "main", "Move"),
        ("SPACE", "main", "Fire"),
        ("ENTER", "main", "Start"),
        ("ESC", "neutral", "Quit"),
    )),
    "soccer-go": dict(title="Soccer", two_player=True, hl=m(
        ("LEFT RIGHT UP DOWN", "p1", "Move"),
        ("SPACE", "p1", "Shoot"),
        ("W A S D", "p2", "Move"),
        ("LSHIFT", "p2", "Shoot"),
        ("ENTER", "neutral", "Confirm"),
        ("ESC", "neutral", "Quit"),
    )),
}


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    default_root = os.path.dirname(here)  # parent dir holds the game dirs
    ap = argparse.ArgumentParser(description="Generate per-game keyboard control SVGs.")
    ap.add_argument("--root", default=default_root,
                    help="directory containing the <game>-go dirs (default: parent of this repo)")
    ap.add_argument("--game", action="append",
                    help="only generate this game dir (repeatable); default: all")
    ap.add_argument("--out-name", default="keyboard.svg",
                    help="SVG filename written inside each game dir (default: keyboard.svg)")
    ap.add_argument("--stdout", action="store_true",
                    help="print SVG to stdout instead of writing files (use with a single --game)")
    args = ap.parse_args()

    targets = args.game or list(GAMES)
    for gdir in targets:
        if gdir not in GAMES:
            raise SystemExit(f"unknown game '{gdir}'; known: {', '.join(GAMES)}")
        cfg = GAMES[gdir]
        svg = render(cfg["title"], cfg["hl"], two_player=cfg["two_player"])
        if args.stdout:
            print(svg)
            continue
        out = os.path.join(args.root, gdir, args.out_name)
        with open(out, "w") as f:
            f.write(svg)
        print("wrote", out)


if __name__ == "__main__":
    main()
