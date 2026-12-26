"""Fabrique les images de l'étage 1 à partir des planches du dossier `design/`.

Les dessins viennent tous du projet : aucune image extérieure n'est utilisée. La porte, les
leviers et le cinquième lit sont assemblés à partir de morceaux des décors peints, pour
garder la même matière et la même lumière que la pièce.
Résultat dans `assets/public/maps/floor_01/`. À relancer seulement si le design change :

    python3 frontend/tools/build_floor_01_assets.py      (demande la bibliothèque Pillow)
"""

import base64
import io
import re
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageOps

ROOT = Path(__file__).resolve().parents[2]
DESIGN = ROOT / "design"
FLOOR = DESIGN / "01_etages/etage_01_le_reveil"
OUT = ROOT / "assets/public/maps/floor_01"
WHO = ("victor", "lena", "adrian", "emma")
PIX = 4  # taille d'un « gros pixel » dans les décors peints

LANDING = 400  # hauteur du palier, au-dessus du dortoir
WIDTH, ROOM = 1376, 768
DOOR_X, DOOR_W, DOOR_H = 688, 176, 172  # centre, largeur et hauteur de la porte
BED = (400, 962)  # coin du cinquième lit dans la pièce
CLOCK = (964, 410)  # coin de l'horloge, sur un pan de mur sans torche

DORM = FLOOR / "challenges/coffres_personnels/images/image_1.png"
GATE = FLOOR / "challenges/porte_double_verrou/images/image_1.png"
SWITCH = DESIGN / "01_etages/etage_05_le_labyrinthe/challenges/brouilleur/images/image_1.png"


def embedded_images(page: Path) -> list[Image.Image]:
    """Extrait les images PNG incorporées dans une page HTML de design."""
    html = page.read_text(encoding="utf-8")
    found = re.findall(r"data:image/png;base64,([A-Za-z0-9+/=]+)", html)
    return [Image.open(io.BytesIO(base64.b64decode(data))).convert("RGBA") for data in found]


def build_characters() -> None:
    """Une planche par personnage : 8 colonnes, 16 marches + 24 actions + 24 réactions."""
    people = DESIGN / "03_personnages"
    for who in WHO:
        frames: list[Image.Image] = []
        for kind, count in (("marche", 16), ("actions", 24), ("reactions", 24)):
            pages = embedded_images(people / kind / who / "index.html")
            frames += [image for image in pages if image.size == (48, 48)][:count]
        if who == "adrian":
            frames[28:40] = adrian_gestures(frames)
        sheet = Image.new("RGBA", (48 * 8, 48 * 8))
        for index, frame in enumerate(frames):
            sheet.paste(frame, (index % 8 * 48, index // 8 * 48))
        sheet.save(OUT / f"{who}.png", optimize=True)

        portraits = embedded_images(people / "portraits" / who / "index.html")
        strip = Image.new("RGBA", (128 * 8, 128))
        for index, portrait in enumerate(portraits):
            strip.paste(portrait, (index * 128, 0))
        strip.save(OUT / f"{who}_portraits.png", optimize=True)


def adrian_gestures(frames: list[Image.Image]) -> list[Image.Image]:
    """Redessine les images 28 à 39 d'Adrian : agir, prendre, chuchoter.

    Dans la planche d'origine, elles sont cadrées en buste, plus grandes et sans jambes. On
    les recompose avec ses autres dessins en pied, qui ont tous la bonne échelle.
    """
    rest, reach = frames[19], ImageOps.mirror(frames[26])  # bras tendu vers la droite
    interact = [frames[24], reach, reach, frames[24]]

    stoop = lean(frames[47], 1)  # penché, la main basse
    stoop.paste((0, 0, 0, 0), (31, 0, 48, 10))  # sans la goutte de colère de l'original
    paper = frames[34].crop((28, 28, 40, 38))  # la feuille qu'il ramasse, seule
    pixels = paper.load()
    for x in range(paper.width):
        for y in range(paper.height):
            red, green, blue, alpha = pixels[x, y]
            is_paper = alpha and red > 120 and green > 95 and red - blue < 110
            pixels[x, y] = (red, green, blue, 255) if is_paper else (0, 0, 0, 0)
    with_paper = stoop.copy()
    with_paper.alpha_composite(paper, (28, 24))
    take = [rest, stoop, with_paper, rest]

    to_mouth = [ImageOps.mirror(frames[index]) for index in (20, 22, 23, 22)]
    whisper = [lean(frame, amount) for frame, amount in zip(to_mouth, (1, 2, 2, 1), strict=True)]
    return interact + take + whisper


def lean(frame: Image.Image, amount: int) -> Image.Image:
    """Penche le buste vers la droite en décalant les lignes du haut, sans bouger les pieds."""
    result = Image.new("RGBA", frame.size)
    for y in range(frame.height):
        shift = round(amount * max(0, 30 - y) / 24)
        result.paste(frame.crop((0, y, frame.width, y + 1)), (shift, y))
    return result


def blocks(size: tuple[int, int]) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    """Petite toile à dessiner puis à agrandir, pour garder l'aspect pixel art."""
    image = Image.new("RGBA", size)
    return image, ImageDraw.Draw(image)


def enlarge(image: Image.Image, factor: int = PIX) -> Image.Image:
    """Agrandit sans flou."""
    return image.resize((image.width * factor, image.height * factor), Image.NEAREST)


def shrink(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    """Réduit un morceau peint en gardant des pixels carrés de 2 sur 2, nets."""
    small = image.resize((size[0] // 2, size[1] // 2), Image.BOX)
    return small.resize(size, Image.NEAREST)


def draw_door() -> Image.Image:
    """La porte peinte du projet, ses panneaux de bois remplacés par des vitres givrées."""
    door = Image.open(GATE).convert("RGBA").crop((484, 130, 892, 492))
    pixels = door.load()
    for left, right in ((26, 178), (232, 384)):  # les deux battants, sans le cadre de fer
        for x in range(left, right):
            for y in range(26, 336):
                red, green, blue, _ = pixels[x, y]
                is_wood = red > 1.45 * green and red > blue + 18 and red < 150
                is_fitting = 150 < y < 266 and (140 < x < 268 or x > 322)  # poignées, serrure
                if is_wood and not is_fitting:
                    # Reflets en diagonale, comme une lumière froide derrière la vitre.
                    shine = 34 if (x + y) % 96 < 14 else 14 if (x + y) % 96 < 26 else 0
                    level = red - 40 + shine
                    pixels[x, y] = (48 + level // 2, 74 + level * 4 // 5, 86 + level * 4 // 5, 255)
    return shrink(door, (DOOR_W, DOOR_H))


def bed_post() -> Image.Image:
    """Montant de lit peint, raccourci en retirant des lignes de la traverse."""
    source = Image.open(DORM).convert("RGBA").crop((347, 392, 371, 602))
    post = Image.new("RGBA", (24, 148))
    post.paste(source.crop((0, 0, 24, 50)), (0, 0))
    post.paste(source.crop((0, 112, 24, 210)), (0, 50))
    return post


def draw_lever(with_slot: bool) -> tuple[Image.Image, Image.Image]:
    """Levier relevé et levier baissé, fixés à un poteau.

    Celui du seuil porte des griffures et un creux vide, à la taille d'un fragment.
    """
    source = Image.open(SWITCH).convert("RGBA")
    plate = source.crop((767, 287, 843, 377))
    handle = source.crop((769, 233, 843, 262))
    stem = source.crop((800, 260, 815, 290))
    slot = source.crop((800, 344, 815, 356))
    plate.paste(slot.resize((15, 62)), (33, 6))  # la fente, une fois le manche retiré
    post = bed_post().crop((1, 50, 23, 148)).resize((34, 98), Image.NEAREST)
    draw = ImageDraw.Draw(plate)
    if with_slot:
        for x, y in ((8, 30), (14, 26), (54, 48), (60, 44), (66, 50)):  # traces d'ongles
            draw.line((x, y, x - 5, y + 24), fill="#c9c4ae", width=2)
            draw.line((x + 2, y, x - 3, y + 24), fill="#1a1714", width=2)
        draw.rectangle((24, 58, 52, 84), fill="#8a8468", outline="#0d0a09", width=3)
        draw.rectangle((29, 63, 47, 79), fill="#0d0a09")

    frames = []
    for pulled in (False, True):
        canvas = Image.new("RGBA", (112, 172))
        shade = ImageDraw.Draw(canvas)
        shade.ellipse((22, 154, 90, 171), fill=(0, 0, 0, 110))
        canvas.paste(post, (39, 70))
        canvas.paste(plate, (18, 48))
        if pulled:  # le manche passe devant la plaque et descend
            canvas.paste(stem.resize((15, 34)), (51, 76))
            canvas.paste(handle, (20, 106))
        else:
            canvas.paste(stem.resize((15, 54)), (51, 24))
            canvas.paste(handle, (20, 2))
        frames.append(shrink(canvas, (72, 110)))
    return frames[0], frames[1]


def draw_bare_bed() -> Image.Image:
    """Le cinquième lit : le même cadre que les autres, sans matelas ni coffre.

    Rien n'est gravé ici : la lettre N n'apparaît qu'à la révélation, dessinée par le jeu.
    """
    dorm = Image.open(DORM).convert("RGBA")
    bed = Image.new("RGBA", (250, 150))
    draw = ImageDraw.Draw(bed)
    draw.rectangle((10, 128, 240, 147), fill=(0, 0, 0, 120))  # ombre sous le lit
    draw.rectangle((18, 34, 232, 122), fill="#0e0908")

    plank = dorm.crop((349, 522, 369, 596)).resize((15, 80), Image.NEAREST)
    plank = ImageEnhance.Brightness(plank).enhance(0.82)
    for index, x in enumerate(range(28, 222, 23)):  # lattes nues ; l'une est cassée
        slat = plank if index % 2 else ImageOps.flip(plank)
        broken = index == 5
        bed.paste(slat.crop((0, 0, 15, 34)) if broken else slat, (x, 36))
        if broken:
            draw.polygon(
                [(x, 70), (x + 6, 62), (x + 9, 70), (x + 14, 64), (x + 14, 72), (x, 72)],
                fill="#0e0908",
            )

    rail = dorm.crop((176, 563, 230, 585))
    for part, x in enumerate(range(18, 232, 54)):
        piece = ImageOps.mirror(rail) if part % 2 else rail
        piece = piece.crop((0, 0, min(54, 232 - x), 22))
        bed.paste(ImageEnhance.Brightness(piece).enhance(0.8), (x, 26))
        bed.paste(ImageEnhance.Brightness(piece).enhance(1.35), (x, 108))
    post = bed_post()
    bed.paste(ImageOps.mirror(post), (0, 1))
    bed.paste(post, (226, 1))
    return bed


def draw_trap() -> tuple[Image.Image, Image.Image]:
    """Le sol de verre et le puits qu'il découvre, vus en perspective comme les dalles."""
    width, height = 56, 28
    stone = Image.open(GATE).convert("RGBA").crop((620, 520, 620 + width * 3, 520 + height * 3))

    pit, draw = blocks((width, height))
    draw.rectangle((0, 0, width - 1, height - 1), fill="#0d0908")
    for y in range(2, height - 1):  # la paroi du fond se perd dans le noir
        light = max(0, 74 - y * 6)
        draw.line((2, y, width - 3, y), fill=(light, light * 4 // 5, light * 7 // 10))
    for x in range(9, width - 4, 11):
        draw.line((x, 2, x, 9), fill="#0d0908")
    draw.line((2, 6, width - 3, 6), fill="#0d0908")
    draw.rectangle((0, 0, width - 1, height - 1), outline="#6f6152")

    glass, draw = blocks((width, height))
    draw.rectangle((0, 0, width - 1, height - 1), fill="#15100d")
    draw.rectangle((1, 1, width - 2, height - 2), fill="#5d5248")
    draw.line((1, 1, width - 2, 1), fill="#92836f")
    draw.rectangle((3, 3, width - 4, height - 4), fill="#15100d")
    for x in range(4, width - 4):
        for y in range(4, height - 4):
            shine = (x + 2 * y) % 34
            glow = 46 if shine < 3 else 24 if shine < 7 else 0
            draw.point((x, y), fill=(66 + glow, 122 + glow, 136 + glow, 205))
    for x in (width // 3, 2 * width // 3):  # montants de fer
        draw.line((x, 3, x, height - 4), fill="#2b241f")
        draw.line((x + 1, 3, x + 1, height - 4), fill="#6b5e51")
    for x in (2, width // 2, width - 3):  # rivets
        for y in (2, height - 3):
            draw.point((x, y), fill="#b8a88e")
    glass = enlarge(glass, 3)
    # Le grain de la pierre passe un peu dans le verre : la dalle appartient à la pièce.
    grain = ImageEnhance.Brightness(stone).enhance(2.2)
    mixed = Image.blend(glass, ImageChops.multiply(glass, grain), 0.45)
    mixed.putalpha(glass.getchannel("A"))
    return enlarge(pit, 3), mixed


def draw_clock() -> Image.Image:
    """Horloge arrêtée à 3 h 17. L'aiguille des secondes est animée par le jeu."""
    image, draw = blocks((20, 22))
    draw.ellipse((0, 0, 19, 19), fill="#20140e")
    draw.ellipse((1, 1, 18, 18), fill="#7a5533")
    draw.ellipse((3, 3, 16, 16), fill="#d9c7a0", outline="#20140e")
    for point in ((9, 4), (15, 9), (9, 15), (4, 9)):
        draw.point(point, fill="#20140e")
    draw.line((9, 9, 13, 10), fill="#20140e")
    draw.line((9, 9, 14, 11), fill="#5b2018")
    return enlarge(image)


def draw_stairs() -> Image.Image:
    """Escalier vers l'étage 2, au fond du palier."""
    image, draw = blocks((44, 36))
    draw.rectangle((0, 0, 43, 35), fill="#17120f")
    for step in range(8):
        y = 33 - step * 4
        tone = 92 - step * 10
        inset = 3 + step
        draw.rectangle((inset, y - 3, 43 - inset, y), fill=(tone, tone - 14, tone - 24, 255))
        draw.line((inset, y - 3, 43 - inset, y - 3), fill=(tone + 34, tone + 14, tone - 6, 255))
    draw.rectangle((0, 0, 43, 35), outline="#4a423c")
    draw.rectangle((1, 1, 42, 34), outline="#2a2420")
    return enlarge(image)


def draw_passage(gate: Image.Image) -> Image.Image:
    """Ce que l'on voit par la porte ouverte : les dalles du palier, éclairées par ses torches."""
    slabs = gate.crop((278, 585, 278 + DOOR_W, 585 + DOOR_H)).convert("RGB")
    light = Image.new("RGB", slabs.size)
    draw = ImageDraw.Draw(light)
    for y in range(0, DOOR_H, PIX):
        warmth = 1 - y / DOOR_H  # plus clair vers le palier
        tone = (int(150 + 105 * warmth), int(128 + 82 * warmth), int(112 + 40 * warmth))
        draw.rectangle((0, y, DOOR_W, y + PIX - 1), fill=tone)
    lit = ImageChops.multiply(ImageEnhance.Brightness(slabs).enhance(1.9), light).convert("RGBA")
    shadow = Image.new("RGBA", lit.size)
    draw = ImageDraw.Draw(shadow)
    for step in range(4):  # épaisseur du mur, de chaque côté
        alpha = 190 - step * 48
        for x in (step * PIX, DOOR_W - (step + 1) * PIX):
            draw.rectangle((x, 0, x + PIX - 1, DOOR_H), fill=(8, 5, 4, alpha))
    lit.alpha_composite(shadow)
    return lit


def build_room() -> None:
    """Assemble le palier et le dortoir en une seule grande image."""
    dorm = Image.open(DORM).convert("RGBA")
    gate = Image.open(GATE).convert("RGBA")
    world = Image.new("RGBA", (WIDTH, LANDING + ROOM), "#0b0706")

    # --- Palier : mur de briques, puis dalles gravées ---
    brick = gate.crop((72, 130, 280, 340))
    for x in range(40, WIDTH - 40, 208):
        world.paste(brick.crop((0, 0, min(208, WIDTH - 40 - x), 170)), (x, 0))
    torch = gate.crop((280, 130, 412, 300))  # une torche de chaque côté de l'escalier
    world.paste(torch, (330, 0))
    world.paste(torch, (WIDTH - 330 - torch.width, 0))
    floor = gate.crop((0, 500, WIDTH, 768))
    world.paste(floor, (0, 160))
    stairs = draw_stairs()
    world.paste(stairs, (DOOR_X - stairs.width // 2, 24), stairs)

    # --- Dortoir ---
    world.paste(dorm, (0, LANDING))
    clean = dorm.crop((598, 0, 678, 250))  # pan de mur et de sol sans objet
    world.paste(clean, (756, LANDING))
    world.paste(clean.crop((0, 100, 80, 250)), (512, LANDING + 100))

    # --- Sommet du mur qui sépare le palier du dortoir ---
    coping = ImageDraw.Draw(world)
    coping.rectangle((40, LANDING - 24, WIDTH - 41, LANDING + 3), fill="#17100d")
    for x in range(44, WIDTH - 60, 64):
        coping.rectangle((x, LANDING - 20, x + 59, LANDING - 5), fill="#4b4039")
        coping.rectangle((x, LANDING - 20, x + 59, LANDING - 17), fill="#6d5f54")

    # --- Embrasure de la porte ---
    left = DOOR_X - DOOR_W // 2
    frame = ImageDraw.Draw(world)
    top = LANDING - 12
    frame.rectangle((left - 16, top - 12, left + DOOR_W + 15, top + DOOR_H + 3), fill="#17120f")
    frame.rectangle((left - 12, top - 8, left + DOOR_W + 11, top + DOOR_H + 3), fill="#5c5148")
    frame.rectangle((left - 8, top - 4, left + DOOR_W + 7, top + DOOR_H + 3), fill="#3a322d")
    passage = draw_passage(gate).crop((0, 0, DOOR_W, DOOR_H - 8))  # s'arrête au bas du mur
    world.paste(passage, (left, top + 12))

    bed = draw_bare_bed()
    world.paste(bed, BED, bed)
    clock = draw_clock()
    world.paste(clock, CLOCK, clock)
    world.convert("RGB").save(OUT / "room.png", optimize=True)


def build_props() -> None:
    """Objets animés séparément du décor."""
    draw_door().save(OUT / "door.png", optimize=True)
    for name, slot in (("lever_room", False), ("lever_threshold", True)):
        idle, pulled = draw_lever(slot)
        sheet = Image.new("RGBA", (idle.width * 2, idle.height))
        sheet.paste(idle, (0, 0))
        sheet.paste(pulled, (idle.width, 0))
        sheet.save(OUT / f"{name}.png", optimize=True)
    pit, glass = draw_trap()
    pit.save(OUT / "pit.png", optimize=True)
    glass.save(OUT / "glass.png", optimize=True)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    build_characters()
    build_props()
    build_room()
    print(*(f"{p.name}: {p.stat().st_size // 1024} Ko" for p in sorted(OUT.iterdir())), sep="\n")
