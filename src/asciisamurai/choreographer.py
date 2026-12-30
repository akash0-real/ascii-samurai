"""Cinematic samurai duel choreographer — directs endless multi-act sword fights."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Dict, Optional, Tuple

from .effects import WEATHERS, EffectsManager
from .renderer import Canvas, Color
from .sprites import (
    PALETTE_AKA,
    PALETTE_KURO,
    RONIN_LEFT,
    RONIN_RIGHT,
    SHOGUN_LEFT,
    SHOGUN_RIGHT,
    Sprite,
    draw_samurai,
)

BOUT_TITLES = [
    "DUEL UNDER THE MOON",
    "THE SHADOW AND THE SHOGUN",
    "BLADES IN THE WIND",
    "CRIMSON PETALS",
    "THE WAY OF THE SWORD",
    "MIDNIGHT IAIJUTSU",
]


@dataclass
class Fighter:
    name: str
    is_ronin: bool
    x: float
    y_offset: float = 0.0
    facing: int = 1  # 1 = right, -1 = left
    pose: str = "stance_0"
    accent: Color = (140, 225, 255)
    wins: int = 0

    def get_sprite(self) -> Sprite:
        if self.is_ronin:
            table = RONIN_RIGHT if self.facing >= 0 else RONIN_LEFT
        else:
            table = SHOGUN_RIGHT if self.facing >= 0 else SHOGUN_LEFT
        return table.get(self.pose, table["stance_0"])

    @property
    def palette(self) -> Dict[str, Tuple[Color, bool]]:
        return PALETTE_KURO if self.is_ronin else PALETTE_AKA


class DuelChoreographer:
    """State-machine director orchestrating dramatic, fluid samurai fights."""

    def __init__(self, width: int, height: int, fx: EffectsManager) -> None:
        self.width = width
        self.height = height
        self.fx = fx
        self.kuro = Fighter("KURO", is_ronin=True, x=width * 0.25, facing=1, accent=(130, 220, 255))
        self.aka = Fighter("AKA", is_ronin=False, x=width * 0.75, facing=-1, accent=(255, 130, 95))

        self.state: str = "enter"
        self.state_time: float = 0.0
        self.state_duration: float = 2.2
        self.exchanges_left: int = 4
        self.attacker: Fighter = self.kuro
        self.defender: Fighter = self.aka
        self.winner: Fighter = self.kuro
        self.bout_number: int = 1
        self.banner_text: str = BOUT_TITLES[0]
        self.banner_timer: float = 2.8

        # Cinematic camera / pacing modifiers
        self.hit_stop: float = 0.0
        self.shake_timer: float = 0.0
        self.shake_intensity: int = 1
        self.auto_slowmo: float = 1.0  # 1.0 = normal, <1.0 = cinematic slow-motion
        self.blood_moon: bool = False
        self.wind: float = 1.2
        self._did_impact: bool = False
        self._start_xs: Tuple[float, float] = (0.0, 0.0)
        self._spark_accum: float = 0.0

        self.reset_bout(first=True)

    @property
    def center_x(self) -> float:
        return self.width * 0.5

    @property
    def duel_margin(self) -> float:
        return max(10.0, min(20.0, self.width * 0.16))

    def resize(self, width: int, height: int) -> None:
        ratio = width / max(1, self.width)
        self.width = width
        self.height = height
        self.kuro.x = max(8.0, min(width - 9.0, self.kuro.x * ratio))
        self.aka.x = max(8.0, min(width - 9.0, self.aka.x * ratio))

    def reset_bout(self, first: bool = False, cycle_weather: bool = False) -> None:
        if not first:
            self.bout_number += 1
            if cycle_weather:
                idx = (WEATHERS.index(self.fx.weather) + 1) % len(WEATHERS)
                self.fx.set_weather(WEATHERS[idx])

        self.kuro.x = max(6.0, self.width * 0.12)
        self.aka.x = min(self.width - 7.0, self.width * 0.88)
        self.kuro.y_offset = 0.0
        self.aka.y_offset = 0.0
        self.kuro.facing = 1
        self.aka.facing = -1
        self.kuro.pose = "walk_0"
        self.aka.pose = "walk_0"

        self.exchanges_left = random.randint(4, 6)
        self.blood_moon = False
        self.auto_slowmo = 1.0
        self.banner_text = BOUT_TITLES[(self.bout_number - 1) % len(BOUT_TITLES)]
        self.banner_timer = 2.6
        self._enter_state("enter", 2.0)

    def _enter_state(self, state: str, duration: float) -> None:
        self.state = state
        self.state_time = 0.0
        self.state_duration = max(0.05, duration)
        self._did_impact = False
        self._start_xs = (self.kuro.x, self.aka.x)

    def _face_each_other(self) -> None:
        if self.kuro.x <= self.aka.x:
            self.kuro.facing = 1
            self.aka.facing = -1
        else:
            self.kuro.facing = -1
            self.aka.facing = 1

    def _clamp_fighters(self) -> None:
        lo = 8.0
        hi = max(12.0, self.width - 9.0)
        self.kuro.x = max(lo, min(hi, self.kuro.x))
        self.aka.x = max(lo, min(hi, self.aka.x))

    def _trigger_shake(self, duration: float = 0.16, intensity: int = 1) -> None:
        self.shake_timer = max(self.shake_timer, duration)
        self.shake_intensity = max(self.shake_intensity, intensity)

    def _choose_next_exchange(self) -> None:
        if self.exchanges_left <= 0:
            self._enter_state("retreat_for_iaido", 1.1)
            return

        self.exchanges_left -= 1
        # Alternate or randomize aggressor
        if random.random() < 0.55:
            self.attacker, self.defender = self.defender, self.attacker
        else:
            self.attacker, self.defender = (self.kuro, self.aka) if random.random() < 0.5 else (self.aka, self.kuro)

        move = random.choice(["high_cleave", "clash", "leap_over", "thrust_parry", "low_sweep"])
        if move == "high_cleave":
            self._enter_state("high_cleave", 1.05)
        elif move == "clash":
            self._enter_state("clash", 1.65)
        elif move == "leap_over":
            self._enter_state("leap_over", 1.15)
        elif move == "thrust_parry":
            self._enter_state("thrust_parry", 0.95)
        else:
            self._enter_state("low_sweep", 1.0)

    def update(self, raw_dt: float, t: float, ground_y: int) -> Tuple[int, int]:
        """Advance duel choreography and return camera shake (sx, sy)."""
        if self.banner_timer > 0:
            self.banner_timer = max(0.0, self.banner_timer - raw_dt)

        # Hit-stop freeze frame on heavy impacts
        if self.hit_stop > 0:
            self.hit_stop = max(0.0, self.hit_stop - raw_dt)
            sx = random.randint(-self.shake_intensity, self.shake_intensity) if self.shake_timer > 0 else 0
            return sx, 0

        dt = raw_dt * self.auto_slowmo
        self.state_time += dt
        p = min(1.0, self.state_time / self.state_duration)

        # Breathing / fluttering scarf animation index
        stance_pose = "stance_0" if int(t * 4.5) % 2 == 0 else "stance_1"
        walk_pose = "walk_0" if int(t * 6.0) % 2 == 0 else "walk_1"

        # Subtle dynamic wind
        self.wind = 1.1 + math.sin(t * 0.55) * 0.9

        # --- STATE MACHINE ---

        if self.state == "enter":
            # Walk calmly into duel positions
            target_l = self.center_x - self.duel_margin
            target_r = self.center_x + self.duel_margin
            self.kuro.x = self._start_xs[0] + (target_l - self._start_xs[0]) * p
            self.aka.x = self._start_xs[1] + (target_r - self._start_xs[1]) * p
            self._face_each_other()
            self.kuro.pose = walk_pose
            self.aka.pose = walk_pose
            if p >= 1.0:
                self._enter_state("standoff", 1.5)

        elif self.state == "standoff":
            self._face_each_other()
            self.kuro.pose = stance_pose
            self.aka.pose = stance_pose
            if not self._did_impact and p > 0.55:
                self._did_impact = True
                # Dramatic sword glint before engagement
                chosen = random.choice([self.kuro, self.aka])
                self.fx.spawn_glint(int(chosen.x + chosen.facing * 8), ground_y - 7, chosen.accent)
            if p >= 1.0:
                self._enter_state("stalk", 0.9)

        elif self.state == "stalk":
            # Slowly close to striking distance (~14-18 cols apart)
            self._face_each_other()
            dist = abs(self.kuro.x - self.aka.x)
            desired = 16.0
            if dist > desired + 1.5:
                step = (dist - desired) * min(1.0, dt * 2.4) * 0.5
                self.kuro.x += self.kuro.facing * step
                self.aka.x += self.aka.facing * step
                self.kuro.pose = walk_pose
                self.aka.pose = walk_pose
            else:
                self.kuro.pose = stance_pose
                self.aka.pose = stance_pose
            if p >= 1.0:
                self._choose_next_exchange()

        elif self.state == "high_cleave":
            self._face_each_other()
            atk, dfn = self.attacker, self.defender
            if p < 0.34:
                atk.pose = "high_windup"
                dfn.pose = stance_pose
            elif p < 0.68:
                # Dash in and cleave!
                dist = abs(atk.x - dfn.x)
                if dist > 11.5:
                    atk.x += atk.facing * 32.0 * dt
                atk.pose = "high_slash"
                dfn.pose = "parry"
                if not self._did_impact:
                    self._did_impact = True
                    mid_x = (atk.x + dfn.x) * 0.5
                    self.fx.spawn_slash_arc(int(atk.x), ground_y - 5, atk.facing, "high", atk.accent)
                    self.fx.spawn_sparks(mid_x, ground_y - 6, count=18, accent=(255, 225, 110))
                    self.fx.spawn_dust(atk.x, ground_y, atk.facing, count=5)
                    self.fx.spawn_dust(dfn.x, ground_y, -dfn.facing, count=4)
                    self.hit_stop = 0.065
                    self._trigger_shake(0.18, 1)
            else:
                # Recoil apart slightly
                atk.pose = stance_pose
                dfn.pose = "stagger" if p < 0.85 else stance_pose
                dfn.x -= dfn.facing * 10.0 * dt
            self._clamp_fighters()
            if p >= 1.0:
                self._enter_state("stalk", 0.55)

        elif self.state == "low_sweep":
            self._face_each_other()
            atk, dfn = self.attacker, self.defender
            if p < 0.25:
                atk.pose = "dash"
                atk.x += atk.facing * 26.0 * dt
                dfn.pose = stance_pose
            elif p < 0.65:
                atk.pose = "low_slash"
                dfn.pose = "parry"
                if not self._did_impact:
                    self._did_impact = True
                    mid_x = (atk.x + dfn.x) * 0.5
                    self.fx.spawn_slash_arc(int(atk.x), ground_y - 4, atk.facing, "low", atk.accent)
                    self.fx.spawn_sparks(mid_x, ground_y - 4, count=15, accent=(255, 200, 90))
                    self.fx.spawn_dust(atk.x, ground_y, atk.facing, count=6)
                    self.hit_stop = 0.055
                    self._trigger_shake(0.14, 1)
            else:
                atk.pose = stance_pose
                dfn.pose = stance_pose
                atk.x -= atk.facing * 8.0 * dt
            self._clamp_fighters()
            if p >= 1.0:
                self._enter_state("stalk", 0.5)

        elif self.state == "thrust_parry":
            self._face_each_other()
            atk, dfn = self.attacker, self.defender
            if p < 0.22:
                atk.pose = "iaido"
                dfn.pose = stance_pose
            elif p < 0.65:
                if abs(atk.x - dfn.x) > 13.0:
                    atk.x += atk.facing * 38.0 * dt
                atk.pose = "thrust"
                dfn.pose = "parry"
                if not self._did_impact:
                    self._did_impact = True
                    mid_x = (atk.x + dfn.x) * 0.5
                    self.fx.spawn_slash_arc(int(atk.x), ground_y - 4, atk.facing, "thrust", atk.accent)
                    self.fx.spawn_sparks(mid_x, ground_y - 4, count=16, accent=(255, 240, 170))
                    self.fx.spawn_dust(atk.x, ground_y, atk.facing, count=6)
                    self.hit_stop = 0.06
                    self._trigger_shake(0.15, 1)
            else:
                atk.pose = stance_pose
                dfn.pose = stance_pose
                dfn.x -= dfn.facing * 12.0 * dt
            self._clamp_fighters()
            if p >= 1.0:
                self._enter_state("stalk", 0.5)

        elif self.state == "clash":
            # Tsubazeriai — locked blades pushing back and forth with shower of sparks!
            self._face_each_other()
            if p < 0.2:
                self.kuro.pose = "dash"
                self.aka.pose = "dash"
                mid = (self.kuro.x + self.aka.x) * 0.5
                self.kuro.x += (mid - 5.5 * self.kuro.facing - self.kuro.x) * min(1.0, dt * 10.0)
                self.aka.x += (mid - 5.5 * self.aka.facing - self.aka.x) * min(1.0, dt * 10.0)
            elif p < 0.78:
                self.kuro.pose = "clash"
                self.aka.pose = "clash"
                # Struggle oscillation
                push = math.sin(self.state_time * 14.0) * 6.0 * dt
                self.kuro.x += push
                self.aka.x += push
                self._spark_accum += dt
                if self._spark_accum >= 0.07:
                    self._spark_accum = 0.0
                    mid_x = (self.kuro.x + self.aka.x) * 0.5
                    self.fx.spawn_sparks(mid_x, ground_y - 6, count=5, accent=(255, 215, 95), spread=0.8)
                    self._trigger_shake(0.06, 1)
            else:
                # Explosive breakaway!
                if not self._did_impact:
                    self._did_impact = True
                    mid_x = (self.kuro.x + self.aka.x) * 0.5
                    self.fx.spawn_sparks(mid_x, ground_y - 6, count=24, accent=(255, 240, 140), spread=1.3)
                    self.fx.spawn_dust(self.kuro.x, ground_y, -self.kuro.facing, count=6)
                    self.fx.spawn_dust(self.aka.x, ground_y, -self.aka.facing, count=6)
                    self.hit_stop = 0.07
                    self._trigger_shake(0.22, 2)
                self.kuro.pose = "stagger"
                self.aka.pose = "stagger"
                self.kuro.x -= self.kuro.facing * 24.0 * dt
                self.aka.x -= self.aka.facing * 24.0 * dt
            self._clamp_fighters()
            if p >= 1.0:
                self._enter_state("stalk", 0.65)

        elif self.state == "leap_over":
            # Dramatic airborne vault & diving slash over the opponent!
            atk, dfn = self.attacker, self.defender
            if p < 0.82:
                lp = p / 0.82
                atk.pose = "jump_slash"
                # Parabolic jump arc
                atk.y_offset = -int(round(math.sin(lp * math.pi) * 6.5))
                atk.x += atk.facing * 32.0 * dt
                dfn.pose = "parry" if 0.3 < lp < 0.72 else stance_pose
                if not self._did_impact and lp > 0.45:
                    self._did_impact = True
                    self.fx.spawn_slash_arc(int(atk.x), ground_y - 6 + int(atk.y_offset), atk.facing, "jump", atk.accent)
                    self.fx.spawn_sparks(dfn.x, ground_y - 7, count=14, accent=(255, 230, 130))
                    self._trigger_shake(0.14, 1)
            else:
                atk.y_offset = 0.0
                atk.pose = stance_pose
                dfn.pose = stance_pose
                self._face_each_other()
                if p > 0.84 and p < 0.9:
                    self.fx.spawn_dust(atk.x, ground_y, atk.facing, count=5)
            self._clamp_fighters()
            if p >= 1.0:
                atk.y_offset = 0.0
                self._face_each_other()
                self._enter_state("stalk", 0.6)

        elif self.state == "retreat_for_iaido":
            # Both warriors leap back to opposite edges for the final Iaijutsu showdown
            self._face_each_other()
            left_f, right_f = (self.kuro, self.aka) if self.kuro.x <= self.aka.x else (self.aka, self.kuro)
            target_l = max(10.0, self.width * 0.22)
            target_r = min(self.width - 11.0, self.width * 0.78)
            left_f.x += (target_l - left_f.x) * min(1.0, dt * 4.5)
            right_f.x += (target_r - right_f.x) * min(1.0, dt * 4.5)
            left_f.pose = "stagger" if p < 0.5 else "iaido"
            right_f.pose = "stagger" if p < 0.5 else "iaido"
            if p >= 1.0:
                self.blood_moon = True
                self._enter_state("iaido_tension", 1.75)

        elif self.state == "iaido_tension":
            # Complete stillness... wind dies... glints flash on both hilts
            self._face_each_other()
            self.kuro.pose = "iaido"
            self.aka.pose = "iaido"
            self.wind = 0.15
            if not self._did_impact and p > 0.55:
                self._did_impact = True
                self.fx.spawn_glint(int(self.kuro.x), ground_y - 3, self.kuro.accent, duration=0.55)
                self.fx.spawn_glint(int(self.aka.x), ground_y - 3, self.aka.accent, duration=0.55)
            if p >= 1.0:
                self._enter_state("iaido_cross", 0.42)

        elif self.state == "iaido_cross":
            # Lightning-fast cross-slash straight through each other, swapping sides!
            self.kuro.pose = "dash"
            self.aka.pose = "dash"
            # Swap positions smoothly over the rapid dash
            target_k = self._start_xs[1]
            target_a = self._start_xs[0]
            ease = 1.0 - (1.0 - p) ** 3
            self.kuro.x = self._start_xs[0] + (target_k - self._start_xs[0]) * ease
            self.aka.x = self._start_xs[1] + (target_a - self._start_xs[1]) * ease

            if not self._did_impact and p > 0.35:
                self._did_impact = True
                self.fx.spawn_cross_flash(ground_y - 4, color=(255, 240, 195), duration=0.38)
                self.fx.spawn_sparks(self.center_x, ground_y - 5, count=34, accent=(255, 225, 110), spread=1.5)
                self.fx.spawn_dust(self.center_x - 4, ground_y, 1, count=6)
                self.fx.spawn_dust(self.center_x + 4, ground_y, -1, count=6)
                self.hit_stop = 0.09
                self._trigger_shake(0.28, 2)

            if p >= 1.0:
                self.winner = self.kuro if (self.bout_number % 2 == 1) else self.aka
                self.auto_slowmo = 0.35  # Dramatic bullet-time freeze!
                self._enter_state("cross_freeze", 0.55)

        elif self.state == "cross_freeze":
            # Back-to-back silence in slow motion...
            self.kuro.pose = "high_slash"
            self.aka.pose = "high_slash"
            if p >= 1.0:
                self.auto_slowmo = 1.0
                self.winner.wins += 1
                self._enter_state("resolution", 3.6)

        elif self.state == "resolution":
            loser = self.aka if self.winner is self.kuro else self.kuro
            self.winner.pose = "victory"
            loser.pose = "kneel"
            if not self._did_impact and p > 0.22:
                self._did_impact = True
                # Katana sheathing glint!
                self.fx.spawn_glint(
                    int(self.winner.x + self.winner.facing * 6),
                    ground_y - 4,
                    (255, 255, 240),
                    duration=0.65,
                )
            if p >= 1.0:
                # Cycle weather every 2 bouts for visual variety
                self.reset_bout(first=False, cycle_weather=(self.bout_number % 2 == 0))

        # Camera shake output
        sx = 0
        if self.shake_timer > 0:
            self.shake_timer = max(0.0, self.shake_timer - raw_dt)
            sx = random.randint(-self.shake_intensity, self.shake_intensity)
        return sx, 0

    def draw(self, canvas: Canvas, ground_y: int, silhouette_flash: bool = False) -> None:
        """Render both samurai and any cinematic title banner."""
        draw_samurai(
            canvas,
            self.kuro.get_sprite(),
            int(round(self.kuro.x)),
            ground_y,
            int(round(self.kuro.y_offset)),
            self.kuro.palette,
            silhouette_flash=silhouette_flash,
        )
        draw_samurai(
            canvas,
            self.aka.get_sprite(),
            int(round(self.aka.x)),
            ground_y,
            int(round(self.aka.y_offset)),
            self.aka.palette,
            silhouette_flash=silhouette_flash,
        )

        # Subtle poetic title banner at start of each bout
        if self.banner_timer > 0 and canvas.width >= 44:
            text = f"~  {self.banner_text}  ~"
            bx = (canvas.width - len(text)) // 2
            alpha = min(1.0, self.banner_timer / 0.8)
            v = int(110 + 135 * alpha)
            canvas.put_str(bx, 1, text, fg=(v, int(v * 0.92), int(v * 0.82)), bold=(alpha > 0.6), apply_shake=False)
