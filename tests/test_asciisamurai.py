"""Unit and simulation tests for ASCII Samurai."""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from asciisamurai import __version__
from asciisamurai.choreographer import DuelChoreographer
from asciisamurai.effects import WEATHERS, EffectsManager
from asciisamurai.renderer import Canvas
from asciisamurai.scene import SceneBackdrop
from asciisamurai.sprites import (
    RONIN_LEFT,
    RONIN_RIGHT,
    SHOGUN_LEFT,
    SHOGUN_RIGHT,
    mirror_lines,
)


class TestSprites(unittest.TestCase):
    def test_pose_parity_between_fighters_and_directions(self) -> None:
        self.assertEqual(set(RONIN_RIGHT.keys()), set(RONIN_LEFT.keys()))
        self.assertEqual(set(RONIN_RIGHT.keys()), set(SHOGUN_RIGHT.keys()))
        self.assertEqual(set(SHOGUN_RIGHT.keys()), set(SHOGUN_LEFT.keys()))

    def test_mirror_flips_directional_characters(self) -> None:
        self.assertEqual(mirror_lines(["/\\()<>"]), ["<>()/\\"])

    def test_sprite_dimensions_match_mask(self) -> None:
        for table in (RONIN_RIGHT, RONIN_LEFT, SHOGUN_RIGHT, SHOGUN_LEFT):
            for name, sp in table.items():
                self.assertEqual(len(sp.art), sp.height, f"{name} art height mismatch")
                self.assertEqual(len(sp.mask), sp.height, f"{name} mask height mismatch")
                for row in sp.art:
                    self.assertEqual(len(row), sp.width, f"{name} art width mismatch")
                for row in sp.mask:
                    self.assertEqual(len(row), sp.width, f"{name} mask width mismatch")


class TestSimulation(unittest.TestCase):
    def test_full_duel_choreography_and_all_weathers(self) -> None:
        w, h = 96, 28
        canvas = Canvas(w, h)
        scene = SceneBackdrop(w, h)
        fx = EffectsManager(w, h, weather="sakura")
        choreo = DuelChoreographer(w, h, fx)

        states_seen = set()
        t = 0.0
        dt = 1.0 / 30.0
        for _ in range(750):
            t += dt
            sx, sy = choreo.update(dt, t, scene.ground_y)
            scene.update(dt, choreo.wind)
            fx.update(dt * choreo.auto_slowmo, t, choreo.wind, scene.ground_y)
            states_seen.add(choreo.state)

            canvas.clear()
            canvas.shake_x, canvas.shake_y = sx, sy
            scene.draw(canvas, t, fx.weather, choreo.wind, choreo.blood_moon, fx.lightning_alpha)
            fx.draw_background_fx(canvas)
            choreo.draw(canvas, scene.ground_y, fx.lightning_alpha > 0.45)
            fx.draw_foreground_fx(canvas)

        for required in ("enter", "standoff", "iaido_cross", "resolution"):
            self.assertIn(required, states_seen)

        for weather in WEATHERS:
            fx.set_weather(weather)
            fx.update(dt, t, 1.0, scene.ground_y)
            canvas.clear()
            scene.draw(canvas, t, fx.weather, 1.0, False, 0.0)
            fx.draw_foreground_fx(canvas)

    def test_resize_handles_small_and_large_terminals(self) -> None:
        scene = SceneBackdrop(80, 24)
        fx = EffectsManager(80, 24)
        choreo = DuelChoreographer(80, 24, fx)
        for w, h in ((40, 16), (180, 50), (80, 24)):
            scene.rebuild(w, h)
            fx.resize(w, h)
            choreo.resize(w, h)
            canvas = Canvas(w, h)
            scene.draw(canvas, 1.0, fx.weather, 1.0, False, 0.0)
            choreo.draw(canvas, scene.ground_y)


class TestCLI(unittest.TestCase):
    def test_cli_version(self) -> None:
        res = subprocess.run(
            [sys.executable, str(ROOT / "asciisamurai"), "--version"],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn(__version__, res.stdout)

    def test_cli_headless_frames(self) -> None:
        res = subprocess.run(
            [sys.executable, str(ROOT / "asciisamurai"), "--frames", "3", "--no-color"],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(res.returncode, 0)


if __name__ == "__main__":
    unittest.main()
