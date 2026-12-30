"""Particle systems and cinematic combat VFX (sparks, slash arcs, petals, rain, lightning)."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import List, Optional, Tuple

from .renderer import Canvas, Color

WEATHERS = ("sakura", "rain", "snow", "embers", "clear")


@dataclass
class WeatherParticle:
    x: float
    y: float
    vx: float
    vy: float
    phase: float
    ch: str
    color: Color
    bold: bool = False


@dataclass
class Spark:
    x: float
    y: float
    vx: float
    vy: float
    life: float
    max_life: float
    ch: str
    accent: Color


@dataclass
class DustPuff:
    x: float
    y: float
    vx: float
    vy: float
    life: float
    max_life: float


@dataclass
class SlashArc:
    points: List[Tuple[int, int, str]]
    life: float
    max_life: float
    color: Color


@dataclass
class Glint:
    x: int
    y: int
    life: float
    max_life: float
    color: Color


@dataclass
class LightningBolt:
    points: List[Tuple[int, int, str]]
    life: float
    max_life: float


@dataclass
class CrossFlash:
    y: int
    life: float
    max_life: float
    color: Color


class EffectsManager:
    """Handles ambient weather and high-impact samurai combat visual effects."""

    def __init__(self, width: int, height: int, weather: str = "sakura") -> None:
        self.width = width
        self.height = height
        self.weather = weather if weather in WEATHERS else "sakura"
        self.particles: List[WeatherParticle] = []
        self.sparks: List[Spark] = []
        self.dust: List[DustPuff] = []
        self.slashes: List[SlashArc] = []
        self.glints: List[Glint] = []
        self.bolts: List[LightningBolt] = []
        self.cross_flashes: List[CrossFlash] = []
        self.lightning_alpha: float = 0.0
        self._next_lightning: float = random.uniform(4.0, 9.0)
        self._seed_weather()

    def resize(self, width: int, height: int) -> None:
        self.width = width
        self.height = height
        self._seed_weather()

    def set_weather(self, weather: str) -> None:
        self.weather = weather if weather in WEATHERS else "sakura"
        self.particles.clear()
        self.bolts.clear()
        self.lightning_alpha = 0.0
        self._seed_weather()

    def _target_particle_count(self) -> int:
        area = self.width * self.height
        if self.weather == "rain":
            return max(35, min(140, area // 32))
        if self.weather == "sakura":
            return max(20, min(75, area // 65))
        if self.weather == "snow":
            return max(24, min(85, area // 55))
        if self.weather == "embers":
            return max(22, min(75, area // 60))
        return max(8, min(22, area // 180))  # clear: gentle fireflies / wind motes

    def _spawn_weather_particle(self, random_y: bool = False) -> WeatherParticle:
        w, h = self.width, self.height
        x = random.uniform(0, w)
        if self.weather == "sakura":
            y = random.uniform(0, h - 3) if random_y else random.uniform(-2, 1)
            cols = [(255, 175, 205), (255, 145, 185), (245, 205, 225), (235, 120, 165)]
            return WeatherParticle(
                x=x,
                y=y,
                vx=random.uniform(-6.5, -2.5),
                vy=random.uniform(2.2, 4.8),
                phase=random.uniform(0, math.tau),
                ch=random.choice(["*", ",", ".", "~", "'"]),
                color=random.choice(cols),
                bold=random.random() < 0.25,
            )
        if self.weather == "rain":
            y = random.uniform(0, h - 3) if random_y else random.uniform(-3, 0)
            cols = [(115, 155, 210), (95, 130, 185), (145, 185, 235)]
            return WeatherParticle(
                x=x,
                y=y,
                vx=random.uniform(-14.0, -9.0),
                vy=random.uniform(26.0, 38.0),
                phase=0.0,
                ch="/",
                color=random.choice(cols),
            )
        if self.weather == "snow":
            y = random.uniform(0, h - 3) if random_y else random.uniform(-2, 0)
            cols = [(230, 242, 255), (195, 218, 245), (250, 252, 255)]
            return WeatherParticle(
                x=x,
                y=y,
                vx=random.uniform(-3.0, -0.5),
                vy=random.uniform(2.5, 5.5),
                phase=random.uniform(0, math.tau),
                ch=random.choice(["*", ".", "o", "+"]),
                color=random.choice(cols),
                bold=random.random() < 0.3,
            )
        if self.weather == "embers":
            y = random.uniform(2, h - 2) if random_y else float(h - 3)
            cols = [(255, 120, 45), (255, 185, 65), (235, 65, 35), (255, 230, 120)]
            return WeatherParticle(
                x=x,
                y=y,
                vx=random.uniform(-3.5, 2.5),
                vy=random.uniform(-7.5, -3.0),
                phase=random.uniform(0, math.tau),
                ch=random.choice([".", "*", "'", "^"]),
                color=random.choice(cols),
                bold=random.random() < 0.5,
            )
        # Clear night: subtle glowing fireflies
        y = random.uniform(max(2, h // 2), max(4, h - 4))
        return WeatherParticle(
            x=x,
            y=y,
            vx=random.uniform(-2.0, 2.0),
            vy=random.uniform(-1.0, 1.0),
            phase=random.uniform(0, math.tau),
            ch=".",
            color=(175, 235, 165),
            bold=True,
        )

    def _seed_weather(self) -> None:
        self.particles = [self._spawn_weather_particle(random_y=True) for _ in range(self._target_particle_count())]

    # --- Combat VFX Spawners ---

    def spawn_sparks(
        self,
        x: float,
        y: float,
        count: int = 14,
        accent: Color = (255, 210, 90),
        spread: float = 1.0,
    ) -> None:
        chars = ["*", "+", ".", "'", "~", "x"]
        for _ in range(count):
            angle = random.uniform(0, math.tau)
            speed = random.uniform(8.0, 26.0) * spread
            life = random.uniform(0.18, 0.48)
            self.sparks.append(
                Spark(
                    x=x,
                    y=y,
                    vx=math.cos(angle) * speed * 1.4,
                    vy=math.sin(angle) * speed * 0.65 - random.uniform(2.0, 7.0),
                    life=life,
                    max_life=life,
                    ch=random.choice(chars),
                    accent=accent,
                )
            )

    def spawn_dust(self, x: float, ground_y: int, direction: int = 1, count: int = 6) -> None:
        for _ in range(count):
            life = random.uniform(0.22, 0.5)
            self.dust.append(
                DustPuff(
                    x=x + random.uniform(-2.0, 2.0),
                    y=float(ground_y - 1),
                    vx=-direction * random.uniform(3.0, 11.0) + random.uniform(-2.0, 2.0),
                    vy=-random.uniform(1.0, 4.5),
                    life=life,
                    max_life=life,
                )
            )

    def spawn_slash_arc(
        self,
        cx: int,
        cy: int,
        facing: int,
        style: str = "high",
        color: Color = (165, 230, 255),
    ) -> None:
        """Create a dramatic sweeping ASCII katana slash trail."""
        pts: List[Tuple[int, int, str]] = []
        if style == "high":
            # Sweeping overhead downward arc
            raw = [
                (2, -4, "`"),
                (5, -3, "\\"),
                (7, -2, "\\"),
                (9, -1, ")"),
                (9, 0, ")"),
                (8, 1, "/"),
                (6, 2, "/"),
                (3, 2, "_"),
                (1, 2, "-"),
            ]
        elif style == "low":
            # Wide horizontal crescent sweep
            raw = [
                (1, 1, "-"),
                (3, 1, "="),
                (6, 1, "="),
                (9, 1, "~"),
                (11, 0, "/"),
                (10, -1, "`"),
                (4, 2, "-"),
                (7, 2, "'"),
            ]
        elif style == "thrust":
            raw = [
                (2, 0, "-"),
                (5, 0, "="),
                (8, 0, "="),
                (11, 0, "="),
                (14, 0, ">"),
                (12, -1, "\\"),
                (12, 1, "/"),
            ]
        else:  # jump / vertical cleave
            raw = [
                (3, -3, "/"),
                (5, -2, "/"),
                (6, -1, "|"),
                (6, 0, "|"),
                (5, 1, "\\"),
                (3, 2, "\\"),
            ]

        flip_map = {"/": "\\", "\\": "/", "(": ")", ")": "(", "<": ">", ">": "<"}
        for dx, dy, ch in raw:
            if facing < 0:
                dx = -dx
                ch = flip_map.get(ch, ch)
            pts.append((cx + dx, cy + dy, ch))
        self.slashes.append(SlashArc(points=pts, life=0.24, max_life=0.24, color=color))

    def spawn_glint(self, x: int, y: int, color: Color = (255, 250, 220), duration: float = 0.42) -> None:
        self.glints.append(Glint(x=x, y=y, life=duration, max_life=duration, color=color))

    def spawn_cross_flash(self, y: int, color: Color = (255, 250, 235), duration: float = 0.32) -> None:
        self.cross_flashes.append(CrossFlash(y=y, life=duration, max_life=duration, color=color))

    def trigger_lightning(self, ground_y: int) -> None:
        """Spawn a jagged lightning bolt across the night sky."""
        bx = random.randint(max(6, self.width // 6), max(8, (self.width * 5) // 6))
        pts: List[Tuple[int, int, str]] = []
        y = 1
        while y < ground_y - 1:
            step = random.choice([-2, -1, 0, 1, 2])
            ch = "/" if step < 0 else "\\" if step > 0 else "|"
            pts.append((bx, y, ch))
            if random.random() < 0.22:
                # Secondary fork
                pts.append((bx + (2 if step >= 0 else -2), y + 1, "\\" if step >= 0 else "/"))
            bx = max(2, min(self.width - 3, bx + step))
            y += 1
        self.bolts.append(LightningBolt(points=pts, life=0.22, max_life=0.22))
        self.lightning_alpha = 0.85

    # --- Update & Render ---

    def update(self, dt: float, t: float, wind: float, ground_y: int) -> None:
        # Decay lightning flash
        if self.lightning_alpha > 0:
            self.lightning_alpha = max(0.0, self.lightning_alpha - dt * 3.8)

        # Periodic lightning during rain
        if self.weather == "rain":
            self._next_lightning -= dt
            if self._next_lightning <= 0:
                self.trigger_lightning(ground_y)
                self._next_lightning = random.uniform(4.5, 11.0)

        # Update weather particles
        target_n = self._target_particle_count()
        while len(self.particles) < target_n:
            self.particles.append(self._spawn_weather_particle(random_y=False))

        for i, p in enumerate(self.particles):
            if self.weather == "sakura":
                p.x += (p.vx + wind * 2.2 + math.sin(t * 2.5 + p.phase) * 2.8) * dt
                p.y += (p.vy + math.cos(t * 1.8 + p.phase) * 0.8) * dt
                if p.y >= ground_y or p.x < -2 or p.x > self.width + 2:
                    self.particles[i] = self._spawn_weather_particle(random_y=False)
            elif self.weather == "rain":
                p.x += (p.vx + wind * 3.0) * dt
                p.y += p.vy * dt
                if p.y >= ground_y:
                    # Tiny ground splash
                    if random.random() < 0.25:
                        self.dust.append(DustPuff(x=p.x, y=float(ground_y - 1), vx=0.0, vy=-1.5, life=0.1, max_life=0.1))
                    self.particles[i] = self._spawn_weather_particle(random_y=False)
                elif p.x < -2:
                    p.x = float(self.width + 1)
            elif self.weather == "snow":
                p.x += (p.vx + wind * 1.5 + math.sin(t * 1.7 + p.phase) * 1.8) * dt
                p.y += p.vy * dt
                if p.y >= ground_y or p.x < -2 or p.x > self.width + 2:
                    self.particles[i] = self._spawn_weather_particle(random_y=False)
            elif self.weather == "embers":
                p.x += (p.vx + wind * 1.6 + math.sin(t * 3.2 + p.phase) * 2.2) * dt
                p.y += p.vy * dt
                if p.y < 1 or p.x < -2 or p.x > self.width + 2:
                    self.particles[i] = self._spawn_weather_particle(random_y=False)
            else:
                p.x += math.sin(t * 0.9 + p.phase) * 2.2 * dt
                p.y += math.cos(t * 1.1 + p.phase) * 1.0 * dt
                if p.x < 1:
                    p.x = float(self.width - 2)
                elif p.x > self.width - 2:
                    p.x = 1.0

        # Update sparks
        alive_sparks: List[Spark] = []
        for s in self.sparks:
            s.life -= dt
            if s.life > 0:
                s.x += s.vx * dt
                s.y += s.vy * dt
                s.vy += 32.0 * dt  # gravity
                s.vx *= 0.96
                if s.y < ground_y:
                    alive_sparks.append(s)
        self.sparks = alive_sparks

        # Update dust
        alive_dust: List[DustPuff] = []
        for d in self.dust:
            d.life -= dt
            if d.life > 0:
                d.x += d.vx * dt
                d.y += d.vy * dt
                d.vx *= 0.92
                alive_dust.append(d)
        self.dust = alive_dust

        # Update slash arcs
        self.slashes = [s for s in self.slashes if (setattr(s, "life", s.life - dt) or True) and s.life > 0]
        # Update glints
        self.glints = [g for g in self.glints if (setattr(g, "life", g.life - dt) or True) and g.life > 0]
        # Update lightning bolts
        self.bolts = [b for b in self.bolts if (setattr(b, "life", b.life - dt) or True) and b.life > 0]
        # Update cross flashes
        self.cross_flashes = [c for c in self.cross_flashes if (setattr(c, "life", c.life - dt) or True) and c.life > 0]

    def draw_background_fx(self, canvas: Canvas) -> None:
        """Draw lightning bolts behind the samurai."""
        for bolt in self.bolts:
            ratio = bolt.life / bolt.max_life
            col: Color = (245, 250, 255) if ratio > 0.5 else (155, 195, 255)
            for bx, by, ch in bolt.points:
                canvas.put(bx, by, ch, fg=col, bold=True, apply_shake=False)

    def draw_foreground_fx(self, canvas: Canvas) -> None:
        """Draw combat slashes, sparks, dust, glints, cross-flashes, and weather."""
        # Dust puffs
        for d in self.dust:
            ratio = d.life / d.max_life
            ch = "o" if ratio > 0.65 else "~" if ratio > 0.35 else "."
            v = int(85 + 95 * ratio)
            canvas.put(int(d.x), int(d.y), ch, fg=(v, v, min(255, v + 12)))

        # Slash arcs
        for s in self.slashes:
            ratio = s.life / s.max_life
            if ratio > 0.65:
                col: Color = (255, 255, 255)
                bold = True
            elif ratio > 0.3:
                col = s.color
                bold = True
            else:
                col = (s.color[0] // 2, s.color[1] // 2, s.color[2] // 2)
                bold = False
            for sx, sy, ch in s.points:
                canvas.put(sx, sy, ch, fg=col, bold=bold)

        # Sparks
        for sp in self.sparks:
            ratio = sp.life / sp.max_life
            if ratio > 0.72:
                col = (255, 255, 240)
            elif ratio > 0.42:
                col = sp.accent
            else:
                col = (220, 85, 35)
            canvas.put(int(sp.x), int(sp.y), sp.ch, fg=col, bold=(ratio > 0.4))

        # Iaijutsu full-screen cross-slash flash line
        for cf in self.cross_flashes:
            ratio = cf.life / cf.max_life
            ch = "=" if ratio > 0.55 else "-"
            col = (255, 255, 255) if ratio > 0.5 else cf.color
            for x in range(canvas.width):
                canvas.put(x, cf.y, ch, fg=col, bold=True, apply_shake=False)
                if ratio > 0.7 and x % 4 == 0:
                    canvas.put(x, cf.y - 1, ".", fg=(255, 235, 180), apply_shake=False)
                    canvas.put(x, cf.y + 1, ".", fg=(255, 235, 180), apply_shake=False)

        # Katana star glints
        for g in self.glints:
            ratio = g.life / g.max_life
            if ratio > 0.65:
                canvas.put(g.x, g.y, "*", fg=(255, 255, 255), bold=True)
                canvas.put(g.x - 1, g.y, "-", fg=g.color, bold=True)
                canvas.put(g.x + 1, g.y, "-", fg=g.color, bold=True)
                canvas.put(g.x, g.y - 1, "|", fg=g.color, bold=True)
                canvas.put(g.x, g.y + 1, "|", fg=g.color, bold=True)
            elif ratio > 0.3:
                canvas.put(g.x, g.y, "+", fg=(255, 255, 255), bold=True)
                canvas.put(g.x - 2, g.y, "-", fg=g.color)
                canvas.put(g.x + 2, g.y, "-", fg=g.color)
            else:
                canvas.put(g.x, g.y, ".", fg=g.color)

        # Ambient weather particles
        for p in self.particles:
            ix, iy = int(p.x), int(p.y)
            if 0 <= ix < canvas.width and 0 <= iy < canvas.height:
                canvas.put(ix, iy, p.ch, fg=p.color, bold=p.bold, apply_shake=False)
