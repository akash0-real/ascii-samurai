"""Handcrafted multi-pose ASCII sprites for both samurai and Japanese scenery."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

from .renderer import Canvas, Color

# Horizontal character mirror table for flipping right-facing sprites to left-facing
_MIRROR_CHARS: Dict[str, str] = {
    "/": "\\",
    "\\": "/",
    "(": ")",
    ")": "(",
    "[": "]",
    "]": "[",
    "{": "}",
    "}": "{",
    "<": ">",
    ">": "<",
    "`": "'",
    "'": "`",
}


def mirror_lines(lines: List[str]) -> List[str]:
    """Horizontally mirror a list of equal-width strings."""
    if not lines:
        return []
    width = max(len(l) for l in lines)
    result: List[str] = []
    for line in lines:
        padded = line.ljust(width)
        flipped = "".join(_MIRROR_CHARS.get(ch, ch) for ch in reversed(padded))
        result.append(flipped)
    return result


def mirror_mask(mask: List[str]) -> List[str]:
    """Horizontally mirror a color mask without transforming tag characters."""
    if not mask:
        return []
    width = max(len(l) for l in mask)
    return [line.ljust(width)[::-1] for line in mask]


@dataclass(frozen=True)
class Sprite:
    art: List[str]
    mask: List[str]
    width: int
    height: int
    anchor_x: int  # Center of body column
    blade_tip: Tuple[int, int]  # (dx, dy) from top-left for spark/glint attachment


def _make_sprite(art: List[str], mask: List[str], anchor_x: int, blade_tip: Tuple[int, int]) -> Sprite:
    w = max(len(l) for l in art)
    h = len(art)
    art_norm = [l.ljust(w) for l in art]
    mask_norm = [l.ljust(w) for l in mask]
    return Sprite(art=art_norm, mask=mask_norm, width=w, height=h, anchor_x=anchor_x, blade_tip=blade_tip)


def flip_sprite(sp: Sprite) -> Sprite:
    bx, by = sp.blade_tip
    return Sprite(
        art=mirror_lines(sp.art),
        mask=mirror_mask(sp.mask),
        width=sp.width,
        height=sp.height,
        anchor_x=(sp.width - 1) - sp.anchor_x,
        blade_tip=((sp.width - 1) - bx, by),
    )


# Color palettes for the two rival samurai:
# Tag meanings:
#   H = Hat / Helmet
#   G = Gold crest / Hilt / Tsuba
#   E = Eyes / Face
#   A = Armor / Robe
#   C = Flowing Scarf / Cloak
#   B = Katana Blade
#   L = Legs / Hakama
#   W = Wind / Motion trail / Slash glint
PALETTE_KURO: Dict[str, Tuple[Color, bool]] = {
    "H": ((195, 175, 130), True),   # Woven bamboo Kasa hat
    "G": ((130, 210, 255), True),   # Ice-cyan hilt & trim
    "E": ((160, 240, 255), True),   # Piercing cyan eye
    "A": ((125, 145, 175), False),  # Midnight steel haori
    "C": ((70, 185, 245), True),    # Flowing azure scarf
    "B": ((240, 250, 255), True),   # Gleaming silver-white katana
    "L": ((95, 115, 145), False),   # Dark indigo hakama
    "W": ((150, 225, 255), True),   # Cyan motion blur
}

PALETTE_AKA: Dict[str, Tuple[Color, bool]] = {
    "H": ((185, 45, 55), True),     # Crimson Kabuto helmet
    "G": ((255, 205, 75), True),    # Golden crescent crest & tsuba
    "E": ((255, 120, 80), True),    # Fiery amber eye
    "A": ((195, 65, 65), False),    # Lacquered crimson armor
    "C": ((255, 85, 85), True),     # Billowing scarlet sash
    "B": ((255, 242, 225), True),   # Warm-forged steel katana
    "L": ((135, 55, 60), False),    # Dark burgundy hakama
    "W": ((255, 165, 100), True),   # Amber-crimson motion blur
}


def _build_ronin_poses() -> Dict[str, Sprite]:
    """Kuro — The Shadow Ronin (wide straw Kasa hat, flowing azure scarf)."""
    poses: Dict[str, Sprite] = {}

    poses["stance_0"] = _make_sprite(
        art=[
            "      ___               ",
            "   __/___\\__       /    ",
            "  /_________\\     /     ",
            "~~  | o |    ====/      ",
            " ~~/|===|\\  /           ",
            "  / |===|               ",
            "    /   \\               ",
            "   /     \\              ",
            "  /_     _\\             ",
        ],
        mask=[
            "      HHH               ",
            "   HHHHHHHHH       B    ",
            "  HHHHHHHHHHH     B     ",
            "CC  A E A    GGGB       ",
            " CCAAAAAAA  G           ",
            "  C AAAAA               ",
            "    L   L               ",
            "   L     L              ",
            "  LL     LL             ",
        ],
        anchor_x=7,
        blade_tip=(19, 1),
    )

    poses["stance_1"] = _make_sprite(
        art=[
            "      ___               ",
            "   __/___\\__       /    ",
            "  /_________\\     /     ",
            " ~  | o |    ====/      ",
            "~~ /|===|\\  /           ",
            " ~  |===|               ",
            "    /   \\               ",
            "   /     \\              ",
            "  /_     _\\             ",
        ],
        mask=[
            "      HHH               ",
            "   HHHHHHHHH       B    ",
            "  HHHHHHHHHHH     B     ",
            " C  A E A    GGGB       ",
            "CC AAAAAAA  G           ",
            " C  AAAAA               ",
            "    L   L               ",
            "   L     L              ",
            "  LL     LL             ",
        ],
        anchor_x=7,
        blade_tip=(19, 1),
    )

    poses["walk_0"] = _make_sprite(
        art=[
            "      ___               ",
            "   __/___\\__      /     ",
            "  /_________\\    /      ",
            "~~  | o |   ====/       ",
            " ~~/|===|\\ /            ",
            "    |===|               ",
            "    /  |                ",
            "   /   |                ",
            "  /_   |_               ",
        ],
        mask=[
            "      HHH               ",
            "   HHHHHHHHH      B     ",
            "  HHHHHHHHHHH    B      ",
            "CC  A E A   GGGB        ",
            " CCAAAAAAA G            ",
            "    AAAAA               ",
            "    L  L                ",
            "   L   L                ",
            "  LL   LL               ",
        ],
        anchor_x=7,
        blade_tip=(18, 1),
    )

    poses["walk_1"] = _make_sprite(
        art=[
            "      ___               ",
            "   __/___\\__      /     ",
            "  /_________\\    /      ",
            " ~  | o |   ====/       ",
            "~~ /|===|\\ /            ",
            "    |===|               ",
            "     |  \\               ",
            "     |   \\              ",
            "     |_  _\\             ",
        ],
        mask=[
            "      HHH               ",
            "   HHHHHHHHH      B     ",
            "  HHHHHHHHHHH    B      ",
            " C  A E A   GGGB        ",
            "CC AAAAAAA G            ",
            "    AAAAA               ",
            "     L  L               ",
            "     L   L              ",
            "     LL  LL             ",
        ],
        anchor_x=7,
        blade_tip=(18, 1),
    )

    poses["iaido"] = _make_sprite(
        art=[
            "                        ",
            "                        ",
            "      ___               ",
            "   __/___\\__            ",
            "  /_________\\           ",
            "~~  | o |               ",
            " ~~/|===\\__             ",
            " ===[===]  \\            ",
            "   /_     _\\            ",
        ],
        mask=[
            "                        ",
            "                        ",
            "      HHH               ",
            "   HHHHHHHHH            ",
            "  HHHHHHHHHHH           ",
            "CC  A E A               ",
            " CCAAAAAAAA             ",
            " GGGAAAAA  L            ",
            "   LL     LL            ",
        ],
        anchor_x=7,
        blade_tip=(3, 7),
    )

    poses["dash"] = _make_sprite(
        art=[
            "                        ",
            "         ___            ",
            "      __/___\\__         ",
            "===  /_________\\        ",
            " ==~~ / o |   \\         ",
            "  == /|====\\===\\=====>  ",
            "       \\   \\            ",
            "       /   /            ",
            "      /_  /_            ",
        ],
        mask=[
            "                        ",
            "         HHH            ",
            "      HHHHHHHHH         ",
            "WWW  HHHHHHHHHHH        ",
            " WWCC A E A   A         ",
            "  WW AAAAAAAGGGGBBBBBB  ",
            "       L   L            ",
            "       L   L            ",
            "      LL  LL            ",
        ],
        anchor_x=9,
        blade_tip=(21, 5),
    )

    poses["high_windup"] = _make_sprite(
        art=[
            "         /              ",
            "        /               ",
            "      _/__              ",
            "   __/___\\__            ",
            "  /_________\\           ",
            "~~  \\ o |  /            ",
            " ~~/|===|_/             ",
            "    /   \\               ",
            "   /_   _\\              ",
        ],
        mask=[
            "         B              ",
            "        B               ",
            "      HBHH              ",
            "   HHHHHHHHH            ",
            "  HHHHHHHHHHH           ",
            "CC  A E A  G            ",
            " CCAAAAAAA              ",
            "    L   L               ",
            "   LL   LL              ",
        ],
        anchor_x=7,
        blade_tip=(9, 0),
    )

    poses["high_slash"] = _make_sprite(
        art=[
            "      ___          \\    ",
            "   __/___\\__        \\   ",
            "  /_________\\        )  ",
            "~~  | o |   \\       /   ",
            " ~~/|====\\===\\====>/    ",
            "    /   \\       --'     ",
            "   /     \\              ",
            "  /       \\             ",
            " /_       _\\            ",
        ],
        mask=[
            "      HHH          W    ",
            "   HHHHHHHHH        W   ",
            "  HHHHHHHHHHH        W  ",
            "CC  A E A   A       W   ",
            " CCAAAAAAAGGGGBBBBBW    ",
            "    L   L       WWW     ",
            "   L     L              ",
            "  L       L             ",
            " LL       LL            ",
        ],
        anchor_x=7,
        blade_tip=(19, 4),
    )

    poses["low_slash"] = _make_sprite(
        art=[
            "      ___               ",
            "   __/___\\__            ",
            "  /_________\\           ",
            "~~  | o |               ",
            " ~~/|====\\              ",
            "    /   \\ ====>_____    ",
            "   /     \\    -----'    ",
            "  /       \\             ",
            " /_       _\\            ",
        ],
        mask=[
            "      HHH               ",
            "   HHHHHHHHH            ",
            "  HHHHHHHHHHH           ",
            "CC  A E A               ",
            " CCAAAAAAA              ",
            "    L   L GBBBBWWWWW    ",
            "   L     L    WWWWWW    ",
            "  L       L             ",
            " LL       LL            ",
        ],
        anchor_x=7,
        blade_tip=(19, 5),
    )

    poses["thrust"] = _make_sprite(
        art=[
            "                        ",
            "        ___             ",
            "     __/___\\__          ",
            "    /_________\\         ",
            "~~~~  | o |             ",
            " ~~  /|====\\==========> ",
            "      /   \\             ",
            "     /     \\            ",
            "    /_     _\\           ",
        ],
        mask=[
            "                        ",
            "        HHH             ",
            "     HHHHHHHHH          ",
            "    HHHHHHHHHHH         ",
            "CCCC  A E A             ",
            " CC  AAAAAAAGGBBBBBBBBB ",
            "      L   L             ",
            "     L     L            ",
            "    LL     LL           ",
        ],
        anchor_x=8,
        blade_tip=(22, 5),
    )

    poses["parry"] = _make_sprite(
        art=[
            "      ___      |        ",
            "   __/___\\__   |        ",
            "  /_________\\  |        ",
            "~~  | o |   ===|        ",
            " ~~/|===|__/   |        ",
            "    /   \\      |        ",
            "   /     \\              ",
            "  /       \\             ",
            " /_       _\\            ",
        ],
        mask=[
            "      HHH      B        ",
            "   HHHHHHHHH   B        ",
            "  HHHHHHHHHHH  B        ",
            "CC  A E A   GGGB        ",
            " CCAAAAAAAAA   B        ",
            "    L   L      G        ",
            "   L     L              ",
            "  L       L             ",
            " LL       LL            ",
        ],
        anchor_x=7,
        blade_tip=(15, 2),
    )

    poses["clash"] = _make_sprite(
        art=[
            "       ___      /       ",
            "    __/___\\__  /        ",
            "   /_________\\/         ",
            " ~~  \\ o |   X          ",
            "  ~~/|===|__/ \\         ",
            "     /   \\              ",
            "    /     \\             ",
            "   /       \\            ",
            "  /_       _\\           ",
        ],
        mask=[
            "       HHH      B       ",
            "    HHHHHHHHH  B        ",
            "   HHHHHHHHHHHB         ",
            " CC  A E A   W          ",
            "  CCAAAAAAAAA G         ",
            "     L   L              ",
            "    L     L             ",
            "   L       L            ",
            "  LL       LL           ",
        ],
        anchor_x=8,
        blade_tip=(14, 3),
    )

    poses["jump_slash"] = _make_sprite(
        art=[
            "      ___               ",
            "   __/___\\__            ",
            "  /_________\\     /     ",
            "~~  \\ o |   \\    /      ",
            " ~~/|====\\===\\==/       ",
            "     \\   /    \\/        ",
            "      \\ /               ",
            "       V                ",
            "                        ",
        ],
        mask=[
            "      HHH               ",
            "   HHHHHHHHH            ",
            "  HHHHHHHHHHH     B     ",
            "CC  A E A   A    B      ",
            " CCAAAAAAAGGGGBBB       ",
            "     L   L    WW        ",
            "      L L               ",
            "       L                ",
            "                        ",
        ],
        anchor_x=7,
        blade_tip=(18, 2),
    )

    poses["stagger"] = _make_sprite(
        art=[
            "    ___                 ",
            " __/___\\__              ",
            "/_________\\             ",
            "  \\ o |   \\  ~~         ",
            "   \\|===|  \\~~          ",
            "   /   /                ",
            "  /   /                 ",
            " /_  /_                 ",
            ".  .                    ",
        ],
        mask=[
            "    HHH                 ",
            " HHHHHHHHH              ",
            "HHHHHHHHHHH             ",
            "  A E A   G  CC         ",
            "   AAAAAA  GCC          ",
            "   L   L                ",
            "  L   L                 ",
            " LL  LL                 ",
            "W  W                    ",
        ],
        anchor_x=5,
        blade_tip=(11, 4),
    )

    poses["victory"] = _make_sprite(
        art=[
            "      ___               ",
            "   __/___\\__            ",
            "  /_________\\           ",
            "~~  | o |               ",
            " ~~/|===|\\              ",
            "  / |===| \\====---      ",
            "    /   \\               ",
            "   /     \\              ",
            "  /_     _\\             ",
        ],
        mask=[
            "      HHH               ",
            "   HHHHHHHHH            ",
            "  HHHHHHHHHHH           ",
            "CC  A E A               ",
            " CCAAAAAAA              ",
            "  C AAAAA GBBBBWWW      ",
            "    L   L               ",
            "   L     L              ",
            "  LL     LL             ",
        ],
        anchor_x=7,
        blade_tip=(17, 5),
    )

    poses["kneel"] = _make_sprite(
        art=[
            "                        ",
            "                        ",
            "                        ",
            "      ___       |       ",
            "   __/___\\__    |       ",
            "  /_________\\   |       ",
            "~~  | - |    ===+       ",
            " ~~/|===|       |       ",
            "   /___/\\_      |       ",
        ],
        mask=[
            "                        ",
            "                        ",
            "                        ",
            "      HHH       G       ",
            "   HHHHHHHHH    G       ",
            "  HHHHHHHHHHH   B       ",
            "CC  A E A    GGGB       ",
            " CCAAAAAA       B       ",
            "   LLLLLLL      B       ",
        ],
        anchor_x=7,
        blade_tip=(16, 6),
    )

    return poses


def _build_shogun_poses() -> Dict[str, Sprite]:
    """Aka — The Crimson Shogun (horned golden Kabuto helmet, lacquered armor)."""
    # Reuse the exact body choreography of the Ronin, replacing the Kasa hat with
    # the iconic horned Kabuto helmet on each pose!
    ronin = _build_ronin_poses()
    shogun: Dict[str, Sprite] = {}

    # Map head patterns in ronin art to horned kabuto equivalents
    head_swaps = [
        ("      ___   ", "     \\   /  ", "     G   G  "),
        ("   __/___\\__", "     _\\_/_  ", "     HGUGH  "),
        ("  /_________\\", "    /=[o]=\\ ", "    HHAEAHH "),
    ]

    for name, sp in ronin.items():
        art = list(sp.art)
        mask = list(sp.mask)

        # Find the row containing "/_________\\"
        hat_base = -1
        for i, row in enumerate(art):
            if "/_________\\" in row:
                hat_base = i
                break

        if hat_base >= 2:
            col = art[hat_base].index("/_________\\")
            # Replace 3 rows of head with horned Kabuto (width 11)
            r0 = list(art[hat_base - 2])
            r1 = list(art[hat_base - 1])
            r2 = list(art[hat_base])
            m0 = list(mask[hat_base - 2])
            m1 = list(mask[hat_base - 1])
            m2 = list(mask[hat_base])

            kabuto_art = [
                "   \\   /   ",
                "   _\\_/_   ",
                "  /=[o]=\\  ",
            ]
            kabuto_mask = [
                "   G   G   ",
                "   HGGGH   ",
                "  HHAEAHH  ",
            ]
            if name == "kneel":
                kabuto_art[2] = "  /=[-]=\\  "

            for dx in range(11):
                px = col + dx
                if 0 <= px < sp.width:
                    # Preserve raised blade in high_windup
                    if name == "high_windup" and r0[px] == "/":
                        continue
                    r0[px] = kabuto_art[0][dx]
                    m0[px] = kabuto_mask[0][dx]
                    if not (name == "high_windup" and r1[px] == "/"):
                        r1[px] = kabuto_art[1][dx]
                        m1[px] = kabuto_mask[1][dx]
                    r2[px] = kabuto_art[2][dx]
                    m2[px] = kabuto_mask[2][dx]

            art[hat_base - 2] = "".join(r0)
            art[hat_base - 1] = "".join(r1)
            art[hat_base] = "".join(r2)
            mask[hat_base - 2] = "".join(m0)
            mask[hat_base - 1] = "".join(m1)
            mask[hat_base] = "".join(m2)

            # Replace the eye row below hat with armored gorget since eye is in kabuto visor
            if hat_base + 1 < sp.height and "| o |" in art[hat_base + 1]:
                art[hat_base + 1] = art[hat_base + 1].replace("| o |", "|===|")
                mask[hat_base + 1] = mask[hat_base + 1].replace("A E A", "AAAAA")
            elif hat_base + 1 < sp.height and "\\ o |" in art[hat_base + 1]:
                art[hat_base + 1] = art[hat_base + 1].replace("\\ o |", "\\===|")
                mask[hat_base + 1] = mask[hat_base + 1].replace("A E A", "AAAAA")
            elif hat_base + 1 < sp.height and "| - |" in art[hat_base + 1]:
                art[hat_base + 1] = art[hat_base + 1].replace("| - |", "|===|")
                mask[hat_base + 1] = mask[hat_base + 1].replace("A E A", "AAAAA")

        shogun[name] = Sprite(
            art=art,
            mask=mask,
            width=sp.width,
            height=sp.height,
            anchor_x=sp.anchor_x,
            blade_tip=sp.blade_tip,
        )

    return shogun


RONIN_RIGHT: Dict[str, Sprite] = _build_ronin_poses()
RONIN_LEFT: Dict[str, Sprite] = {k: flip_sprite(v) for k, v in RONIN_RIGHT.items()}

SHOGUN_RIGHT: Dict[str, Sprite] = _build_shogun_poses()
SHOGUN_LEFT: Dict[str, Sprite] = {k: flip_sprite(v) for k, v in SHOGUN_RIGHT.items()}


def draw_samurai(
    canvas: Canvas,
    sprite: Sprite,
    center_x: int,
    ground_y: int,
    offset_y: int,
    palette: Dict[str, Tuple[Color, bool]],
    silhouette_flash: bool = False,
) -> Tuple[int, int]:
    """Draw a samurai sprite anchored by (center_x, ground_y) and return blade tip (x, y)."""
    top_x = center_x - sprite.anchor_x
    top_y = ground_y - sprite.height + offset_y
    for dy, (aline, mline) in enumerate(zip(sprite.art, sprite.mask)):
        py = top_y + dy
        # Clear background clutter inside the samurai's silhouette on this row
        stripped = aline.strip()
        if stripped:
            first_idx = len(aline) - len(aline.lstrip())
            last_idx = len(aline.rstrip()) - 1
            for clear_x in range(first_idx, last_idx + 1):
                if aline[clear_x] == " ":
                    canvas.put(top_x + clear_x, py, " ")
        for dx, (ch, tag) in enumerate(zip(aline, mline)):
            if ch == " ":
                continue
            if silhouette_flash:
                fg: Color = (18, 20, 28)
                bold = True
            else:
                fg, bold = palette.get(tag, ((210, 215, 225), False))
            canvas.put(top_x + dx, py, ch, fg=fg, bold=bold)
    return top_x + sprite.blade_tip[0], top_y + sprite.blade_tip[1]


# --- Scenery ASCII Art ---

TORII_GATE = [
    "  ________________________________________  ",
    " /________________________________________\\ ",
    "   ||==============[====]==============||   ",
    "   ||                                  ||   ",
    "   ||                                  ||   ",
    "   ||                                  ||   ",
    "   ||                                  ||   ",
    "   ||                                  ||   ",
    "   ||                                  ||   ",
    "   ||                                  ||   ",
    "   ||                                  ||   ",
    "   ||                                  ||   ",
    "  _||_                                _||_  ",
]

PAGODA = [
    "         |         ",
    "        /^\\        ",
    "      _/___\\_      ",
    "       |===|       ",
    "     _/_____\\_     ",
    "      |=====|      ",
    "    _/_______\\_    ",
    "     |=======|     ",
    "   _/_________\\_   ",
    "     |  [ ]  |     ",
]

SAKURA_BRANCH_LEFT = [
    "~*.,  *   .  ",
    "==\\._* ~ * . ",
    "   \\__\\* .   ",
    "    |  `*    ",
    "    |        ",
    "   /|        ",
]

SAKURA_BRANCH_RIGHT = mirror_lines(SAKURA_BRANCH_LEFT)
