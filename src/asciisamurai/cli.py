"""CLI entry point and animation loop for ASCII Samurai."""

from __future__ import annotations

import argparse
import signal
import sys
import time
from typing import Optional

from . import __version__
from .choreographer import DuelChoreographer
from .effects import WEATHERS, EffectsManager
from .renderer import Canvas, TerminalRenderer
from .scene import SceneBackdrop


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="asciisamurai",
        description="A cinematic terminal ASCII samurai duel animation for Linux & macOS.",
    )
    parser.add_argument(
        "-w",
        "--weather",
        choices=WEATHERS,
        default="sakura",
        help="Starting weather atmosphere (default: sakura)",
    )
    parser.add_argument(
        "--fps",
        type=int,
        default=30,
        help="Target frames per second, 10-60 (default: 30)",
    )
    parser.add_argument(
        "--speed",
        type=float,
        default=1.0,
        help="Animation speed multiplier (default: 1.0)",
    )
    parser.add_argument(
        "--color-mode",
        choices=("auto", "truecolor", "256", "16", "none"),
        default="auto",
        help="Terminal color output mode (default: auto)",
    )
    parser.add_argument(
        "--no-color",
        action="store_true",
        help="Disable ANSI colors (monochrome ASCII)",
    )
    parser.add_argument(
        "--hud",
        action="store_true",
        help="Show minimal status & controls bar at bottom",
    )
    parser.add_argument(
        "--frames",
        type=int,
        default=0,
        help=argparse.SUPPRESS,  # Internal: exit after N frames (for automated testing)
    )
    parser.add_argument(
        "-v",
        "--version",
        action="version",
        version=f"asciisamurai {__version__}",
    )
    return parser


def _draw_hud(
    canvas: Canvas,
    weather: str,
    speed: float,
    slowmo: bool,
    paused: bool,
    kuro_wins: int,
    aka_wins: int,
) -> None:
    y = canvas.height - 1
    status = "PAUSED" if paused else "SLOW-MO" if slowmo else f"{speed:.1f}x"
    left = f" KURO {kuro_wins} - {aka_wins} AKA  |  {weather.upper()}  |  {status} "
    right = " [w]Weather [s]SlowMo [p]Pause [r]Reset [h]HUD [q]Quit "
    canvas.put_str(1, y, left, fg=(155, 165, 190), apply_shake=False)
    if canvas.width > len(left) + len(right) + 2:
        canvas.put_str(canvas.width - len(right) - 1, y, right, fg=(110, 118, 140), apply_shake=False)


def run_animation(
    weather: str = "sakura",
    fps: int = 30,
    speed: float = 1.0,
    color_mode: Optional[str] = None,
    show_hud: bool = False,
    max_frames: int = 0,
) -> int:
    fps = max(10, min(60, fps))
    speed = max(0.25, min(3.0, speed))
    frame_time = 1.0 / fps

    renderer = TerminalRenderer(color_mode=color_mode)
    canvas = Canvas(renderer.width, renderer.height)
    scene = SceneBackdrop(renderer.width, renderer.height)
    fx = EffectsManager(renderer.width, renderer.height, weather=weather)
    choreo = DuelChoreographer(renderer.width, renderer.height, fx)

    running = True
    paused = False
    user_slowmo = False
    sim_time = 0.0
    frame_count = 0

    def _stop(_signum: int, _frame: object) -> None:
        nonlocal running
        running = False

    signal.signal(signal.SIGINT, _stop)
    signal.signal(signal.SIGTERM, _stop)

    renderer.enter()
    try:
        last_tick = time.monotonic()
        while running:
            now = time.monotonic()
            raw_dt = min(0.1, max(0.001, now - last_tick))
            last_tick = now

            # Handle terminal resize
            if renderer.resized:
                renderer.resized = False
                canvas = Canvas(renderer.width, renderer.height)
                scene.rebuild(renderer.width, renderer.height)
                fx.resize(renderer.width, renderer.height)
                choreo.resize(renderer.width, renderer.height)

            # Poll keyboard controls (non-blocking)
            key = renderer.poll_key()
            if key:
                k = key.lower()
                if k in ("q", "\x1b", "\x03"):
                    break
                elif k in ("p", " "):
                    paused = not paused
                elif k == "r":
                    choreo.reset_bout(first=False, cycle_weather=False)
                elif k == "w":
                    idx = (WEATHERS.index(fx.weather) + 1) % len(WEATHERS)
                    fx.set_weather(WEATHERS[idx])
                elif k == "s":
                    user_slowmo = not user_slowmo
                elif k == "h":
                    show_hud = not show_hud
                elif key in ("+", "="):
                    speed = min(3.0, round(speed + 0.2, 2))
                elif key in ("-", "_"):
                    speed = max(0.2, round(speed - 0.2, 2))

            # Advance simulation
            eff_speed = speed * (0.35 if user_slowmo else 1.0)
            sx, sy = 0, 0
            if not paused:
                step_dt = raw_dt * eff_speed
                sim_time += step_dt
                sx, sy = choreo.update(step_dt, sim_time, scene.ground_y)
                scene.update(step_dt, choreo.wind)
                fx.update(step_dt * choreo.auto_slowmo, sim_time, choreo.wind, scene.ground_y)

            # Render frame
            canvas.clear()
            canvas.shake_x = sx
            canvas.shake_y = sy

            scene.draw(
                canvas,
                t=sim_time,
                weather=fx.weather,
                wind=choreo.wind,
                blood_moon=choreo.blood_moon,
                lightning_alpha=fx.lightning_alpha,
            )
            fx.draw_background_fx(canvas)
            choreo.draw(canvas, scene.ground_y, silhouette_flash=(fx.lightning_alpha > 0.45))
            fx.draw_foreground_fx(canvas)

            if show_hud:
                _draw_hud(
                    canvas,
                    weather=fx.weather,
                    speed=speed,
                    slowmo=user_slowmo,
                    paused=paused,
                    kuro_wins=choreo.kuro.wins,
                    aka_wins=choreo.aka.wins,
                )

            renderer.render(canvas)
            frame_count += 1
            if max_frames > 0 and frame_count >= max_frames:
                break

            elapsed = time.monotonic() - now
            sleep_for = frame_time - elapsed
            if sleep_for > 0:
                time.sleep(sleep_for)
    finally:
        renderer.exit()
    return 0


def main(argv: Optional[list[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    color_mode = "none" if args.no_color else (None if args.color_mode == "auto" else args.color_mode)
    return run_animation(
        weather=args.weather,
        fps=args.fps,
        speed=args.speed,
        color_mode=color_mode,
        show_hud=args.hud,
        max_frames=args.frames,
    )


if __name__ == "__main__":
    sys.exit(main())
