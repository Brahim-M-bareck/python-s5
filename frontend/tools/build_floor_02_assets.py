"""Fabrique la salle d'archives de l'étage 2 à partir des planches du dossier `design/`.

    python3 frontend/tools/build_floor_02_assets.py      (demande la bibliothèque Pillow)

Les personnages et la porte sont ceux de l'étage 1. La photographie et la porte du souvenir
sont dans `floor_02_pictures.py`.
"""

from build_floor_01_assets import DESIGN, ROOT, blocks, draw_door, draw_stairs, enlarge
from floor_02_pictures import build_glass_door, build_photo
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

ROOMS = DESIGN / "01_etages/etage_02_les_secrets/challenges"
OUT = ROOT / "assets/public/maps/floor_02"

TOP = 150  # lignes retirées en haut du mur de tiroirs
SEAM = 505  # hauteur où l'on passe du bureau au sol de la seconde planche
WIDTH, HEIGHT = 1376, 950
DOOR = (168, 107, 176, 172)  # sortie : gauche, haut, largeur, hauteur (comme dans map.ts)


def draw_chair() -> Image.Image:
    """Chaise vue de dos. Il y en a cinq, pour quatre personnes."""
    image, draw = blocks((18, 25))
    draw.ellipse((1, 20, 16, 24), fill=(0, 0, 0, 90))
    for x in (2, 13):
        draw.rectangle((x, 1, x + 2, 22), fill="#4b2c1a", outline="#1b0f09")
    draw.rectangle((2, 2, 15, 9), fill="#6e4326", outline="#1b0f09")
    draw.line((4, 4, 13, 4), fill="#93603a")
    draw.rectangle((2, 12, 15, 17), fill="#7d2f22", outline="#1b0f09")
    draw.line((4, 13, 13, 13), fill="#a5483a")
    return enlarge(image)


def seam_mask(height: int) -> Image.Image:
    """Fondu entre les deux sols, plus bas sous le bureau pour ne pas en couper les pieds."""
    mask = Image.new("L", (WIDTH, height), 255)
    pixels = mask.load()
    for x in range(WIDTH):
        start = 12 if 430 < x < 945 else 0
        for y in range(start + 28):
            pixels[x, y] = max(0, min(255, (y - start) * 255 // 28))
    return mask


def soft_mask(size: tuple[int, int], edge: int) -> Image.Image:
    """Masque plein au centre, fondu sur les bords : un morceau peint se pose sans arête."""
    mask = Image.new("L", size)
    ImageDraw.Draw(mask).rectangle((edge, edge, size[0] - edge, size[1] - edge), fill=255)
    return mask.filter(ImageFilter.GaussianBlur(edge / 2))


def add_alcove(world: Image.Image, shredder: Image.Image) -> None:
    """Le broyeur dans sa niche de brique, à droite du bureau.

    L'ombre déborde sur les tiroirs, puis la niche se fond dans cette ombre et dans le sol.
    """
    shade = soft_mask((430, 400), 34).point(lambda level: level * 7 // 10)
    world.paste(Image.new("RGB", shade.size, "#120a06"), (866, -20), shade)
    machine = shredder.crop((536, 0, 905, 326))
    world.paste(machine, (893, 38), soft_mask(machine.size, 16))


def add_exit(world: Image.Image) -> None:
    """La sortie : un encadrement de poutres ferrées, un seuil de pierre et le couloir derrière."""
    left, top, width, height = DOOR
    bottom = top + height
    shade = soft_mask((width + 110, height + 90), 26).point(lambda level: level * 7 // 10)
    world.paste(Image.new("RGB", shade.size, "#120a06"), (left - 55, top - 50), shade)

    # Derrière la porte : l'escalier qui monte, éclairé d'en haut par une lumière chaude.
    recess = Image.new("RGB", (width, height), "#0c0705")
    stairs = ImageEnhance.Brightness(draw_stairs().convert("RGB")).enhance(1.25)
    recess.paste(stairs, (0, height - stairs.height))
    light = Image.new("L", recess.size)
    ImageDraw.Draw(light).ellipse((width // 2 - 60, -50, width // 2 + 60, 78), fill=215)
    warm = ImageChops.multiply(recess, Image.new("RGB", recess.size, "#ffb765"))
    warm = ImageChops.add(warm, Image.new("RGB", recess.size, "#7a4315"))
    recess.paste(warm, (0, 0), light.filter(ImageFilter.GaussianBlur(24)))
    world.paste(recess, (left, top))

    # Encadrement : deux montants et un linteau, avec leurs ferrures.
    frame, draw = blocks((width // 4 + 14, height // 4 + 7))
    right = frame.width - 1
    for x in (0, right - 6):
        draw.rectangle((x, 5, x + 6, frame.height - 1), fill="#5f3b21", outline="#170c06")
        draw.line((x + 1, 6, x + 1, frame.height - 2), fill="#98683c")
        draw.line((x + 4, 9, x + 4, frame.height - 4), fill="#43270f")
        for y in (15, 34):
            draw.rectangle((x, y, x + 6, y + 3), fill="#4d4740", outline="#170c06")
            draw.point((x + 3, y + 1), fill="#b9ad9a")
    draw.rectangle((0, 0, right, 7), fill="#6e4526", outline="#170c06")
    draw.line((1, 1, right - 1, 1), fill="#ad7a48")
    draw.line((3, 5, right - 3, 5), fill="#482b14")
    for x in (2, frame.width // 2 - 3, right - 8):
        draw.rectangle((x, 0, x + 6, 7), fill="#4d4740", outline="#170c06")
        draw.point((x + 3, 3), fill="#b9ad9a")
    painted = enlarge(frame)
    world.paste(painted, (left - 28, top - 28), painted)

    step = ImageDraw.Draw(world)  # le seuil
    step.rectangle((left - 32, bottom, left + width + 31, bottom + 15), fill="#1a100a")
    step.rectangle((left - 28, bottom, left + width + 27, bottom + 11), fill="#6d5b49")
    step.rectangle((left - 28, bottom, left + width + 27, bottom + 3), fill="#a08a70")


def draw_paper_flat() -> Image.Image:
    """Une feuille posée à plat sur le bureau, vue en perspective, avec son cachet."""
    image, draw = blocks((20, 12))
    draw.polygon([(3, 1), (18, 1), (16, 11), (0, 11)], fill=(20, 10, 5, 150))
    draw.polygon([(4, 0), (18, 0), (16, 9), (1, 9)], fill="#f3e4bf", outline="#5d3d20")
    for y, right in ((2, 15), (4, 14), (6, 10)):
        draw.line((5 - y // 4, y, right, y), fill="#a5835a")
    draw.rectangle((13, 6, 14, 7), fill="#a5321f")
    return enlarge(image, 2)


def draw_paper() -> Image.Image:
    """La même feuille, vue de face quand elle vole d'une main à l'autre."""
    image, draw = blocks((15, 19))
    draw.polygon([(0, 0), (10, 0), (14, 4), (14, 18), (0, 18)], fill="#f3e4bf", outline="#4b2f18")
    draw.polygon([(10, 0), (10, 4), (14, 4)], fill="#cfb583", outline="#4b2f18")
    for y, right in ((4, 8), (7, 11), (10, 11), (13, 8)):
        draw.line((3, y, right, y), fill="#a5835a")
    draw.rectangle((10, 14, 11, 15), fill="#a5321f")
    return enlarge(image, 2)


def draw_crate(shredder: Image.Image) -> Image.Image:
    """La caisse peinte de la salle, marquée d'un 7 au pochoir, avec une fente sur le dessus."""
    left, top = 1056, 736 - (HEIGHT - 768)  # la planche est collée au bas de la salle
    crate = shredder.crop((left, top, left + 66, top + 104)).convert("RGBA")
    crate = ImageEnhance.Brightness(crate).enhance(1.12)
    image = Image.new("RGBA", (106, 164))
    ImageDraw.Draw(image).ellipse((2, 140, 103, 163), fill=(0, 0, 0, 110))
    image.paste(crate.resize((99, 156), Image.NEAREST), (3, 0))
    draw = ImageDraw.Draw(image)
    draw.rectangle((26, 22, 78, 31), fill="#0c0705", outline="#d0a465", width=2)
    draw.rectangle((31, 86, 74, 138), fill="#d9c08a", outline="#2a180c", width=3)
    draw.polygon(
        [(39, 94), (67, 94), (67, 102), (56, 131), (47, 131), (57, 103), (39, 103)], fill="#2a180c"
    )
    return image.resize((86, 132), Image.NEAREST)


def build_room() -> None:
    """Assemble le mur de tiroirs, le broyeur, l'encadrement de la sortie et les traces de café."""
    desk = Image.open(ROOMS / "bureau_archiviste/images/image_1.png").convert("RGB")
    shredder = Image.open(ROOMS / "broyeuse/images/image_1.png").convert("RGB")
    world = Image.new("RGB", (WIDTH, HEIGHT), "#0b0605")
    world.paste(desk.crop((0, TOP, WIDTH, 768)), (0, 0))

    lower = shredder.crop((0, 768 - (HEIGHT - SEAM), WIDTH, 768))
    lower = ImageChops.multiply(lower, Image.new("RGB", lower.size, (188, 186, 200)))
    world.paste(lower, (0, SEAM), seam_mask(lower.height))

    add_alcove(world, shredder)
    add_exit(world)

    # Cinq traces de tasses sur le bord du bureau.
    layer, draw = blocks((WIDTH // 4, HEIGHT // 4))
    for x, y in ((139, 102), (154, 101), (166, 102), (178, 101), (190, 102)):
        draw.ellipse((x, y, x + 6, y + 3), outline=(56, 26, 10, 230))
    rings = enlarge(layer)
    world.paste(rings, (0, 0), rings)

    desk.crop((612, 322, 772, 482)).save(OUT / "archivist.png", optimize=True)
    world.save(OUT / "room.png", optimize=True)


def build_props() -> None:
    """Objets posés par le jeu, pour que l'on puisse passer derrière ou les animer."""
    shredder = Image.open(ROOMS / "broyeuse/images/image_1.png").convert("RGB")
    draw_door().save(OUT / "door.png", optimize=True)  # même porte de verre qu'à l'étage 1
    draw_chair().save(OUT / "chair.png", optimize=True)
    draw_paper().save(OUT / "paper.png", optimize=True)
    draw_paper_flat().save(OUT / "paper_flat.png", optimize=True)
    draw_crate(shredder).save(OUT / "crate.png", optimize=True)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    build_room()
    build_props()
    build_photo(ROOT / "assets/public/maps/floor_01", OUT)
    build_glass_door(OUT)
    print(*(f"{p.name}: {p.stat().st_size // 1024} Ko" for p in sorted(OUT.iterdir())), sep="\n")
