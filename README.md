# Dino

A simple Python CLI game inspired by the Chrome offline dinosaur runner.
It uses a larger 100x28 terminal playfield so the dinosaur, cacti, rocks,
flying dinos, clouds, and ground can be drawn with multi-line ASCII art.
The game speeds up as your score climbs, and later levels add more flying
obstacles. The background cycles from day to night: the sun crosses the sky,
night begins after sunset, stars fade in as the moon rises, and stars fade
back out as the moon sets.

![Dino CLI gameplay demo](assets/demo.gif)

## Run

```bash
uv run dino
```

## Demo GIF

The gameplay GIF is generated with
[Charmbracelet VHS](https://github.com/charmbracelet/vhs):

```bash
vhs tapes/demo.tape
```

Resize your terminal to at least `100x28` characters before playing.

## Controls

- `Space`, `Up`, or `W`: jump
- `Down` or `S`: duck on the ground, drop faster in the air
- `R` or `Space`: restart after game over
- `Q`: quit

The game uses Python's built-in `curses` module, so there are no runtime
dependencies beyond Python itself.
