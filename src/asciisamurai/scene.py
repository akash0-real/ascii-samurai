"""Cinematic Japanese backdrop: moon, stars, clouds, mountains, torii, bamboo, and ground."""

from __future__ import annotations

import math
import random
from typing import List, Tuple

from .renderer import Canvas, Color
from .sprites import PAGODA, SAKURA_BRANCH_LEFT, SAKURA_BRANCH_RIGHT, TORII_GATE


class SceneBackdrop:
    """Renders atmospheric multi-layered parallax scenery that adapts to terminal size."""

    def __init__(self, width: int, height: int) -> None:
        self.width = width
        self.height = height
        self.stars: List[Tuple[int, int, float, str]] = []
        self.clouds: List[Tuple[float, int, str, float]] = []
        self.far_ridge: List[int] = []
        self.near_ridge: List[int] = []
        self.bamboo_xs: List[Tuple[int, int]] = []  # (x, height)
        self.grass_seeds: List[float] = []
        self.rebuild(width, height)

    @property
    def ground_y(self) -> int:
        return max(12, self.height - 4)

    def rebuild(self, width: int, height: int) -> None:
        self.width = width
        self.height = height
        rng = random.Random(42)

        # Twinkling stars in upper 55% of sky
        sky_h = max(4, int(self.ground_y * 0.58))
        star_count = max(12, (width * sky_h) // 85)
        self.stars = [
            (
                rng.randint(1, max(2, width - 2)),
                rng.randint(1, max(2, sky_h)),
                rng.uniform(0, math.tau),
                rng.choice([".", ".", "*", "'", "+"]),
            )
            for _ in range(star_count)
        ]

        # Drifting wispy clouds
        cloud_shapes = [
            "  .---._   ",
            "_(      )_ ",
            "   .-~~~-.  ",
            " ~-(     )-~",
        ]
        self.clouds = [
            (
                rng.uniform(0, width),
                rng.randint(2, max(3, sky_h - 1)),
                rng.choice(cloud_shapes),
                rng.uniform(0.4, 1.2),
            )
            for _ in range(max(3, width // 34))
        ]

        # Two layered mountain ridges (including a Mount Fuji-inspired peak)
        self.far_ridge = []
        self.near_ridge = []
        fuji_x = int(width * 0.72)
        for x in range(width):
            nx = x / max(1, width)
            # Far mountain + iconic Fuji silhouette
            dist_fuji = abs(x - fuji_x)
            fuji = max(0.0, 1.0 - dist_fuji / max(8.0, width * 0.14)) * (self.ground_y * 0.36)
            far_h = (
                math.sin(nx * 5.2 + 0.5) * 2.2
                + math.sin(nx * 11.7) * 1.1
                + fuji
                + self.ground_y * 0.16
            )
            near_h = (
                math.sin(nx * 7.8 + 2.1) * 1.8
                + math.cos(nx * 15.3) * 0.9
                + self.ground_y * 0.08
            )
            self.far_ridge.append(int(max(2, min(self.ground_y - 3, far_h))))
            self.near_ridge.append(int(max(1, min(self.ground_y - 2, near_h))))

        # Bamboo stalks along left & right edges
        self.bamboo_xs = []
        for x in [2, 5, 9, width - 3, width - 6, width - 10]:
            if 1 <= x < width - 1:
                self.bamboo_xs.append((x, rng.randint(5, max(6, min(12, self.ground_y - 3)))))

        self.grass_seeds = [rng.uniform(0, math.tau) for _ in range(width + 4)]

    def update(self, dt: float, wind: float) -> None:
        new_clouds = []
        for cx, cy, shape, speed in self.clouds:
            cx += (speed + wind * 0.35) * dt
            if cx > self.width + 4:
                cx = -len(shape) - 2
            elif cx < -len(shape) - 4:
                cx = self.width + 2
            new_clouds.append((cx, cy, shape, speed))
        self.clouds = new_clouds

    def draw(
        self,
        canvas: Canvas,
        t: float,
        weather: str,
        wind: float,
        blood_moon: bool = False,
        lightning_alpha: float = 0.0,
    ) -> None:
        w, h = canvas.width, canvas.height
        gy = self.ground_y

        # Sky gradient tint (subtle dark night sky; brighter during lightning)
        if lightning_alpha > 0.25:
            canvas.flash_rgb = (
                int(170 * lightning_alpha),
                int(185 * lightning_alpha),
                int(220 * lightning_alpha),
            )

        # 1. Subtle twinkling stars (dimmed during rain)
        if weather != "rain":
            for sx, sy, phase, ch in self.stars:
                if sy < gy - 11:
                    twinkle = 0.5 + 0.5 * math.sin(t * 2.0 + phase)
                    v = int(55 + twinkle * 95)
                    canvas.put(sx, sy, ch, fg=(v, v, min(255, v + 20)), apply_shake=False)

        # 2. Drifting clouds (clean, minimal sky)
        cloud_col: Color = (62, 68, 90) if weather != "embers" else (90, 54, 48)
        for cx, cy, shape, _ in self.clouds:
            if cy < gy - 12:
                canvas.put_str(int(cx), cy, shape, fg=cloud_col, apply_shake=False)

        # 3. Clean distant mountain silhouette (ridge line only, no noisy dot fill)
        far_col: Color = (46, 52, 76) if weather != "embers" else (68, 38, 42)
        snow_cap_col: Color = (135, 148, 175)
        fuji_x = int(w * 0.72)

        for x in range(w):
            fh = self.far_ridge[x] if x < len(self.far_ridge) else 3
            top_far = gy - fh
            if 1 <= top_far < gy - 1:
                prev_h = self.far_ridge[max(0, x - 1)] if x > 0 else fh
                ch = "/" if fh > prev_h else "\\" if fh < prev_h else "_"
                is_fuji_cap = abs(x - fuji_x) < max(3, int(w * 0.035)) and fh > gy * 0.34
                canvas.put(x, top_far, ch, fg=snow_cap_col if is_fuji_cap else far_col, apply_shake=False)

        # 4. Iconic Torii Gate (tall & wide so its crossbeams sit cleanly above the duelists)
        if w >= 64 and gy >= 16:
            torii_w = len(TORII_GATE[0])
            torii_h = len(TORII_GATE)
            tx = (w - torii_w) // 2
            ty = gy - torii_h
            torii_col: Color = (120, 36, 40) if not blood_moon else (155, 34, 38)
            torii_top: Color = (150, 46, 48)
            for dy, line in enumerate(TORII_GATE):
                col = torii_top if dy <= 2 else torii_col
                canvas.put_str(tx, ty + dy, line, fg=col, bold=(dy == 1))

        # 6. Distant Pagoda silhouette on far right (when terminal is wide enough)
        if w >= 92 and gy >= 15:
            px = w - len(PAGODA[0]) - 6
            py = gy - len(PAGODA)
            for dy, line in enumerate(PAGODA):
                canvas.put_str(px, py + dy, line, fg=(52, 56, 76))

        # 7. Swaying Bamboo Stalks on flanks
        bamboo_col: Color = (45, 92, 62) if weather != "snow" else (95, 130, 120)
        for bx, bh in self.bamboo_xs:
            sway = int(round(math.sin(t * 1.8 + bx * 0.4) * (0.6 + abs(wind) * 0.15)))
            for i in range(bh):
                frac = i / max(1, bh)
                x_off = int(round(sway * frac * frac))
                py = gy - 1 - i
                ch = "+" if i % 3 == 0 else "|"
                canvas.put(bx + x_off, py, ch, fg=bamboo_col)
                if i > bh // 2 and i % 2 == 0:
                    leaf = "~" if sway >= 0 else "-"
                    canvas.put(bx + x_off + (1 if bx < w // 2 else -1), py, leaf, fg=(65, 125, 82))

        # 8. Framing Sakura branches in top corners (during sakura / clear weather)
        if weather in ("sakura", "clear") and w >= 72:
            petal_col: Color = (235, 140, 175)
            bark_col: Color = (95, 72, 68)
            for dy, line in enumerate(SAKURA_BRANCH_LEFT):
                for dx, ch in enumerate(line):
                    if ch != " ":
                        fg = petal_col if ch in "*~.`," else bark_col
                        canvas.put(dx, dy + 1, ch, fg=fg, apply_shake=False)
            rx = w - len(SAKURA_BRANCH_RIGHT[0])
            for dy, line in enumerate(SAKURA_BRANCH_RIGHT):
                for dx, ch in enumerate(line):
                    if ch != " ":
                        fg = petal_col if ch in "*~.`," else bark_col
                        canvas.put(rx + dx, dy + 1, ch, fg=fg, apply_shake=False)

        # 9. Ground Plane (stone temple bridge + windswept grass)
        bridge_col: Color = (92, 95, 112)
        stone_dim: Color = (55, 58, 72)
        grass_col: Color = (52, 108, 68) if weather != "snow" else (185, 200, 220)

        # Top surface line
        for x in range(w):
            ch = "=" if x % 6 != 0 else "+"
            canvas.put(x, gy, ch, fg=bridge_col)

        # Sub-ground stone masonry / bridge planks
        for row in range(gy + 1, h):
            for x in range(w):
                if row == gy + 1:
                    ch = "|" if (x + 2) % 8 == 0 else "-" if (x % 2 == 0) else " "
                    canvas.put(x, row, ch, fg=stone_dim)
                elif row == gy + 2:
                    ch = "." if (x * 7 + row) % 9 == 0 else " "
                    canvas.put(x, row, ch, fg=(42, 44, 58))

        # Swaying grass blades along the ground edge
        for x in range(1, w - 1, 3):
            seed = self.grass_seeds[x % len(self.grass_seeds)]
            sway_val = math.sin(t * 3.0 + seed + x * 0.12) + wind * 0.25
            ch = "/" if sway_val > 0.35 else "\\" if sway_val < -0.35 else "|"
            canvas.put(x, gy - 1, ch, fg=grass_col)
