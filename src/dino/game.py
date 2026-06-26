from __future__ import annotations

import curses
import random
import time
from dataclasses import dataclass


WIDTH = 100
HEIGHT = 28
GROUND_Y = HEIGHT - 5
DINO_X = 12
TICK_SECONDS = 0.045
GRAVITY = 0.16
JUMP_VELOCITY = -3.3
FAST_DROP_VELOCITY = 3.2
MIN_DINO_TOP = 2
JUMP_HANG_TICKS = 8
COLOR_HUD = 1
COLOR_DINO = 2
COLOR_GROUND = 3
COLOR_CLOUD = 4
COLOR_CACTUS = 5
COLOR_ROCK = 6
COLOR_FLYING = 7
COLOR_ALERT = 8
COLOR_SKY = 9
COLOR_SUN = 10
COLOR_MOON = 11
COLOR_STAR = 12
SKY_CYCLE_TICKS = 1800
MAX_STARS = 42
STAR_FIELD = [
    (7, 3, "."),
    (14, 9, "*"),
    (21, 5, "."),
    (28, 12, "."),
    (36, 4, "*"),
    (43, 10, "."),
    (51, 6, "."),
    (58, 13, "*"),
    (66, 5, "."),
    (73, 11, "."),
    (82, 4, "*"),
    (91, 8, "."),
    (11, 14, "."),
    (19, 2, "*"),
    (31, 8, "."),
    (46, 3, "."),
    (54, 15, "*"),
    (69, 9, "."),
    (87, 13, "."),
    (96, 5, "*"),
    (5, 11, "."),
    (24, 15, "."),
    (39, 7, "*"),
    (62, 2, "."),
    (78, 15, "."),
    (89, 3, "*"),
    (16, 6, "."),
    (33, 14, "*"),
    (48, 12, "."),
    (57, 4, "."),
    (71, 7, "*"),
    (94, 15, "."),
    (9, 7, "."),
    (26, 3, "*"),
    (41, 15, "."),
    (64, 11, "."),
    (76, 6, "*"),
    (85, 10, "."),
    (13, 12, "*"),
    (52, 9, "."),
    (68, 14, "."),
    (98, 12, "*"),
]
SUN_ART = [
    r"\ | /",
    r"- O -",
    r"/ | \\",
]
MOON_ART = [
    "  _.. ",
    " / .' ",
    "| |   ",
    " \\ `.",
    "  `-._",
]

DINO_RUN_A = [
    "      __",
    "     / _)",
    " .-^^^-/ ",
    "/|    |  ",
    "  \\_/\\_ ",
]
DINO_RUN_B = [
    "      __",
    "     / _)",
    " .-^^^-/ ",
    "/|    |  ",
    "  _/\\_/ ",
]
DINO_JUMP = [
    "      __",
    "     / _)",
    " .-^^^-/ ",
    "/|    |  ",
    " /_/ \\_ ",
]
DINO_DUCK = [
    "   ___   __",
    "__/   \\_/ _)",
    "  \\___/\\_/ ",
]

OBSTACLE_ART = [
    [
        "  ^  ",
        "  |  ",
        "--|--",
        "  |  ",
        " / \\ ",
    ],
    [
        "  /^\\ ",
        " / | \\",
        "   |  ",
        "  / \\ ",
    ],
    [
        "  ___ ",
        " /###\\",
        "/#####\\",
        "\\_____/",
    ],
]
FLYING_ART = [
    [
        "__      __",
        "\\ \\_  _/ /",
        " \\  \\/  / ",
        "  \\_oo_/  ",
        "    \\/    ",
    ],
    [
        "  __  __  ",
        "_/ /oo\\ \\_",
        "\\_\\_\\/ /_/",
        "    \\/    ",
    ],
]


@dataclass
class Obstacle:
    x: float
    y_bottom: int
    art: list[str]

    @property
    def width(self) -> int:
        return max(len(line) for line in self.art)


@dataclass
class Cloud:
    x: int
    y: int
    shape: str


class DinoGame:
    def __init__(self, screen: curses.window) -> None:
        self.screen = screen
        self.colors_enabled = False
        self.high_score = 0
        self.reset()

    def reset(self) -> None:
        self.dino_y = float(GROUND_Y - 1)
        self.velocity = 0.0
        self.score = 0
        self.speed = 1.0
        self.level = 1
        self.frame = 0
        self.jump_hang = 0
        self.ducking = False
        self.game_over = False
        self.obstacles: list[Obstacle] = []
        self.clouds = [
            Cloud(24, 4, "      .--.       "),
            Cloud(56, 7, "  .-(    ).     "),
            Cloud(82, 3, "     .--.       "),
        ]
        self.next_obstacle_in = 42

    def run(self) -> None:
        curses.curs_set(0)
        self.init_colors()
        self.screen.nodelay(True)
        self.screen.timeout(0)

        while True:
            key = self.screen.getch()
            if key in (ord("q"), ord("Q")):
                break

            if self.game_over:
                if key in (ord("r"), ord("R"), ord(" ")):
                    self.reset()
                self.draw()
                time.sleep(TICK_SECONDS)
                continue

            if key in (ord(" "), curses.KEY_UP, ord("w"), ord("W")):
                self.jump()
            self.ducking = key in (curses.KEY_DOWN, ord("s"), ord("S"))
            if self.ducking and not self.on_ground:
                self.fast_drop()

            self.update()
            self.draw()
            time.sleep(TICK_SECONDS)

    def init_colors(self) -> None:
        if not curses.has_colors():
            return

        curses.start_color()
        try:
            curses.use_default_colors()
            background = -1
        except curses.error:
            background = curses.COLOR_BLACK

        color_pairs = {
            COLOR_HUD: curses.COLOR_CYAN,
            COLOR_DINO: curses.COLOR_YELLOW,
            COLOR_GROUND: curses.COLOR_GREEN,
            COLOR_CLOUD: curses.COLOR_WHITE,
            COLOR_CACTUS: curses.COLOR_GREEN,
            COLOR_ROCK: curses.COLOR_MAGENTA,
            COLOR_FLYING: curses.COLOR_RED,
            COLOR_ALERT: curses.COLOR_RED,
            COLOR_SKY: curses.COLOR_BLUE,
            COLOR_SUN: curses.COLOR_YELLOW,
            COLOR_MOON: curses.COLOR_WHITE,
            COLOR_STAR: curses.COLOR_WHITE,
        }
        for pair_id, foreground in color_pairs.items():
            curses.init_pair(pair_id, foreground, background)
        self.colors_enabled = True

    def color(self, pair_id: int, *, bold: bool = False) -> int:
        if not self.colors_enabled:
            return curses.A_NORMAL
        attr = curses.color_pair(pair_id)
        if bold:
            attr |= curses.A_BOLD
        return attr

    def jump(self) -> None:
        if self.on_ground:
            self.velocity = JUMP_VELOCITY

    def fast_drop(self) -> None:
        self.jump_hang = 0
        self.velocity = max(self.velocity, FAST_DROP_VELOCITY)

    @property
    def on_ground(self) -> bool:
        return self.dino_y >= GROUND_Y - 1

    def update(self) -> None:
        self.frame += 1
        self.score += 1
        self.high_score = max(self.high_score, self.score)
        self.level = 1 + self.score // 800
        self.speed = min(5.5, 1.0 + self.score / 1200)

        if self.jump_hang > 0:
            self.jump_hang -= 1
        else:
            self.velocity += GRAVITY
        self.dino_y += self.velocity
        min_dino_y = MIN_DINO_TOP + len(DINO_JUMP) - 1
        if self.dino_y < min_dino_y:
            self.dino_y = float(min_dino_y)
            self.velocity = 0.0
            self.jump_hang = JUMP_HANG_TICKS
        if self.dino_y > GROUND_Y - 1:
            self.dino_y = float(GROUND_Y - 1)
            self.velocity = 0.0

        for cloud in self.clouds:
            if self.frame % 3 == 0:
                cloud.x -= 1
            if cloud.x < -len(cloud.shape):
                cloud.x = WIDTH + random.randint(5, 30)
                cloud.y = random.randint(2, 6)

        self.next_obstacle_in -= self.speed
        if self.next_obstacle_in <= 0:
            self.spawn_obstacle()

        for obstacle in self.obstacles:
            obstacle.x -= self.speed
        self.obstacles = [
            obstacle
            for obstacle in self.obstacles
            if obstacle.x + obstacle.width > 0
        ]

        if self.collides():
            self.game_over = True

    def spawn_obstacle(self) -> None:
        flying_chance = min(0.45, max(0.0, (self.level - 1) * 0.07))
        if self.score > 500 and random.random() < flying_chance:
            art = random.choice(FLYING_ART)
            y_bottom = GROUND_Y - random.choice([4, 6, 8])
        else:
            art = random.choice(OBSTACLE_ART)
            y_bottom = GROUND_Y - 1
        self.obstacles.append(Obstacle(float(WIDTH - 2), y_bottom, art))
        gap = random.randint(42, 68)
        self.next_obstacle_in = max(24, gap - self.speed * 3)

    def collides(self) -> bool:
        dino_cells = self.dino_cells
        obstacle_cells = set()
        for obstacle in self.obstacles:
            x = round(obstacle.x)
            obstacle_cells.update(self.sprite_cells(x, obstacle_top(obstacle), obstacle.art))
        return bool(dino_cells & obstacle_cells)

    @property
    def dino_cells(self) -> set[tuple[int, int]]:
        art = self.current_dino_art()
        return self.sprite_cells(DINO_X, self.dino_top(art), art)

    def draw(self) -> None:
        self.screen.erase()
        max_y, max_x = self.screen.getmaxyx()
        if max_y < HEIGHT or max_x < WIDTH:
            self.screen.addstr(
                0,
                0,
                f"Please resize terminal to at least {WIDTH}x{HEIGHT}.",
            )
            self.screen.refresh()
            return

        self.draw_sky()

        for cloud in self.clouds:
            self.safe_addstr(cloud.y, cloud.x, cloud.shape, self.color(COLOR_CLOUD))
            self.safe_addstr(
                cloud.y + 1,
                cloud.x + 2,
                "`-.__.-'",
                self.color(COLOR_CLOUD),
            )

        self.draw_dino()
        self.draw_obstacles()
        self.draw_ground()
        self.draw_hud()

        if self.game_over:
            self.draw_center("GAME OVER", GROUND_Y // 2, self.color(COLOR_ALERT, bold=True))
            self.draw_center(
                "Press R or Space to restart, Q to quit",
                GROUND_Y // 2 + 2,
                self.color(COLOR_HUD, bold=True),
            )

        self.screen.refresh()

    def draw_dino(self) -> None:
        art = self.current_dino_art()
        self.draw_sprite(DINO_X, self.dino_top(art), art, self.color(COLOR_DINO, bold=True))

    def draw_obstacles(self) -> None:
        for obstacle in self.obstacles:
            self.draw_sprite(
                round(obstacle.x),
                obstacle_top(obstacle),
                obstacle.art,
                self.obstacle_color(obstacle),
            )

    def draw_sky(self) -> None:
        cycle_position = self.frame % SKY_CYCLE_TICKS
        half_cycle = SKY_CYCLE_TICKS // 2

        if cycle_position < half_cycle:
            progress = cycle_position / half_cycle
            self.draw_celestial(SUN_ART, progress, self.color(COLOR_SUN, bold=True))
            return

        progress = (cycle_position - half_cycle) / half_cycle
        self.draw_stars(progress)
        self.draw_celestial(MOON_ART, progress, self.color(COLOR_MOON, bold=True))

    def draw_celestial(self, art: list[str], progress: float, attr: int) -> None:
        x = WIDTH - round((WIDTH + len(art[0])) * progress)
        arc = 1.0 - abs(progress - 0.5) * 2
        y = 12 - round(9 * arc)
        self.draw_sprite(x, y, art, attr)

    def draw_stars(self, moon_progress: float) -> None:
        if moon_progress <= 0.5:
            star_count = round(MAX_STARS * (moon_progress / 0.5))
        else:
            star_count = round(MAX_STARS * ((1.0 - moon_progress) / 0.5))

        star_attr = self.color(COLOR_STAR)
        for x, y, char in STAR_FIELD[:star_count]:
            self.safe_addstr(x=x, y=y, text=char, attr=star_attr)

    def draw_ground(self) -> None:
        offset = self.frame % 4
        ground = "".join("=" if (x + offset) % 4 else "-" for x in range(WIDTH))
        self.safe_addstr(GROUND_Y, 0, ground, self.color(COLOR_GROUND))
        for x in range((self.frame // 3) % 8, WIDTH, 8):
            self.safe_addstr(GROUND_Y + 1, x, ".", self.color(COLOR_GROUND))

    def draw_hud(self) -> None:
        hud = self.color(COLOR_HUD, bold=True)
        self.safe_addstr(0, 2, "Dino CLI", hud)
        self.safe_addstr(0, 18, f"Score: {self.score:05d}", hud)
        self.safe_addstr(0, 34, f"High: {self.high_score:05d}", hud)
        self.safe_addstr(0, 50, f"Level: {self.level:02d}", hud)
        self.safe_addstr(0, 62, f"Speed: {self.speed:.1f}  Q: quit", hud)

    def obstacle_color(self, obstacle: Obstacle) -> int:
        if obstacle.art in FLYING_ART:
            return self.color(COLOR_FLYING, bold=True)
        if "#" in "".join(obstacle.art):
            return self.color(COLOR_ROCK, bold=True)
        return self.color(COLOR_CACTUS, bold=True)

    def current_dino_art(self) -> list[str]:
        if self.ducking and self.on_ground:
            return DINO_DUCK
        if not self.on_ground:
            return DINO_JUMP
        return DINO_RUN_A if (self.frame // 5) % 2 == 0 else DINO_RUN_B

    def dino_top(self, art: list[str]) -> int:
        return round(self.dino_y) - len(art) + 1

    def draw_sprite(self, x: int, y: int, art: list[str], attr: int = curses.A_NORMAL) -> None:
        for row, line in enumerate(art):
            self.safe_addstr(y + row, x, line, attr)

    def sprite_cells(self, x: int, y: int, art: list[str]) -> set[tuple[int, int]]:
        cells = set()
        for row, line in enumerate(art):
            for column, char in enumerate(line):
                if char != " ":
                    cells.add((x + column, y + row))
        return cells

    def draw_center(self, text: str, y: int, attr: int = curses.A_NORMAL) -> None:
        x = max(0, (WIDTH - len(text)) // 2)
        self.safe_addstr(y, x, text, attr)

    def safe_addstr(self, y: int, x: int, text: str, attr: int = curses.A_NORMAL) -> None:
        if y < 0 or y >= HEIGHT:
            return
        if x >= WIDTH:
            return
        visible = text[max(0, -x) : WIDTH - x]
        if not visible:
            return
        self.screen.addstr(y, max(0, x), visible, attr)


def obstacle_top(obstacle: Obstacle) -> int:
    return obstacle.y_bottom - len(obstacle.art) + 1


def _run(screen: curses.window) -> None:
    DinoGame(screen).run()


def main() -> None:
    curses.wrapper(_run)
