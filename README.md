# ASCII Samurai (`asciisamurai`)

A cinematic, zero-dependency terminal ASCII samurai duel animation for **Linux** (Arch, Ubuntu, Fedora, etc.) and **macOS** — inspired by `asciiquarium`.

Two rivals — **Kuro** (the Shadow Ronin in a straw *kasa*) and **Aka** (the Crimson Shogun in a horned *kabuto*) — clash beneath a glowing moon, Torii gate, Mount Fuji silhouette, and swaying bamboo in an endless choreographed sword fight complete with parries, sparks, airborne leap-slashes, *tsubazeriai* blade locks, and an **Iaijutsu cross-slash** climax.

## Features

- **Zero external dependencies** — runs on Python 3.8+ standard library with a flicker-free double-buffered ANSI renderer (TrueColor / 256-color / 16-color / monochrome fallback).
- **Cinematic multi-act choreography** — standoff, stalking footwork, high cleaves, low sweeps, thrusts, parries, locked-blade spark clashes, parabolic leap-overs, hit-stop, camera shake, bullet-time slow-motion, and full-screen Iaijutsu cross-slash finishes.
- **5 Dynamic Weather Atmospheres** — Cherry Blossoms (`sakura`), Lightning Rainstorm (`rain`), Snowfall (`snow`), Burning Battlefield Embers (`embers`), and Moonlit Fireflies (`clear`).
- **Responsive to any terminal size** — seamlessly adapts to `SIGWINCH` resizes.

## Installation

### Quick Install (All Linux & macOS)

```bash
curl -fsSL https://raw.githubusercontent.com/akash0-real/ascii-samurai/main/install.sh | bash
```

Or install system-wide with `sudo`:

```bash
curl -fsSL https://raw.githubusercontent.com/akash0-real/ascii-samurai/main/install.sh | sudo bash
```

### Arch Linux (`PKGBUILD`)

```bash
git clone https://github.com/akash0-real/ascii-samurai.git
cd ascii-samurai/packaging/arch
makepkg -si
```

### macOS & Linuxbrew (Homebrew)

```bash
brew install --HEAD https://raw.githubusercontent.com/akash0-real/ascii-samurai/main/packaging/homebrew/asciisamurai.rb
```

### Python (`pip` / `pipx` / `uv`)

```bash
pip install git+https://github.com/akash0-real/ascii-samurai.git
# or
pipx install git+https://github.com/akash0-real/ascii-samurai.git
```

### From Source (`Makefile`)

```bash
git clone https://github.com/akash0-real/ascii-samurai.git
cd ascii-samurai
sudo make install   # or: make PREFIX="$HOME/.local" install
```

## Usage

Simply type:

```bash
asciisamurai
```

### CLI Options

```text
asciisamurai [OPTIONS]

  -w, --weather {sakura,rain,snow,embers,clear}   Starting weather (default: sakura)
  --fps FPS                                       Target FPS, 10-60 (default: 30)
  --speed SPEED                                   Speed multiplier (default: 1.0)
  --color-mode {auto,truecolor,256,16,none}       Color mode (default: auto)
  --no-color                                      Monochrome ASCII mode
  --hud                                           Start with minimal HUD visible
  -v, --version                                   Show version
```

### Interactive Controls

| Key | Action |
| --- | --- |
| `q` / `Esc` / `Ctrl+C` | Quit cleanly |
| `w` | Cycle weather (Sakura → Rain → Snow → Embers → Clear) |
| `s` | Toggle cinematic slow-motion (bullet-time) |
| `p` / `Space` | Pause / Resume |
| `r` | Start a fresh duel |
| `h` | Toggle minimal HUD & score bar |
| `+` / `-` | Increase / decrease animation speed |

## License

MIT License — see [LICENSE](LICENSE).
