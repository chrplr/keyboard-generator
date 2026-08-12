# keyboard-generator

Generates the per-game **keyboard control diagrams** (`keyboard.svg`) embedded in
the README of each *Code the Classics* Go port in this collection
(`avenger-go`, `boing-go`, `cavern-go`, `eggzy-go`, `kinetix-go`,
`leadingedge-go`, `myriapod-go`, `soccer-go`).

## Why a picture?

The games read SDL **scancodes** — *physical* key positions, pinned to the
US-QWERTY layout regardless of the operating-system keyboard locale. So on an
AZERTY (French) or QWERTZ (German) keyboard, "press `W`" really means "press the
key in the physical `W` position" (top-left, where an AZERTY board prints `Z`).

A diagram of a US keyboard with each game's keys highlighted lets players on any
layout find the physical spot and press the same location on their own keyboard.
Two-player games (`boing-go`, `soccer-go`) colour-code Player 1 vs Player 2.

## Usage

Expects the game directories to be **siblings** of this repo:

```
pygame_classic_games/
  keyboard-generator/    <- this repo
  soccer-go/
  boing-go/
  ...
```

```sh
python3 gen_keyboard.py                    # write keyboard.svg into every game dir
python3 gen_keyboard.py --game soccer-go   # regenerate just one game
python3 gen_keyboard.py --root /path/...   # game dirs live elsewhere
python3 gen_keyboard.py --stdout --game soccer-go > preview.svg
```

No third-party dependencies — standard-library Python 3 only. To preview as PNG,
rasterize with `rsvg-convert keyboard.svg -o out.png` (or Inkscape).

## Keeping the diagrams in sync with the code

Each game's highlighted keys are defined in the `GAMES` table in
`gen_keyboard.py`. They must match the scancodes the game actually reads. To
re-derive the set for a game after a controls change:

```sh
grep -rhoE 'SCANCODE_[A-Z0-9_]+' ../soccer-go/*.go | sort -u
```

`SCANCODE_RETURN` and `SCANCODE_KP_ENTER` both map to the `ENTER` key in the
diagram; `Esc` is handled globally by the pgzgo harness (`app.go`), so every game
highlights it as Quit. Update the `GAMES` entry, rerun the generator, and commit
the regenerated `keyboard.svg` in the affected game repo.

## License

Copyright (C) 2026 Christophe Pallier.

Licensed under the [Apache License, Version 2.0](LICENSE)
(`SPDX-License-Identifier: Apache-2.0`).
