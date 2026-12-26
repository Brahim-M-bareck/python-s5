"""Les deux grandes images du dénouement de l'étage 2 : la photographie et la porte de verre.

La photographie réutilise les portraits du projet, passés au ton sépia, pour que les quatre
survivants soient reconnus tout de suite. La cinquième personne est dessinée ici : rien ne doit
permettre de l'identifier.
"""

from pathlib import Path
from random import Random

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

Point = tuple[int, int]

PAPER = "#dcc79c"
INK = "#1d120a"
DARK, LIGHT = "#1f130a", "#ead6aa"  # le noir et le blanc d'une photographie sépia
BUST = 128  # côté d'un portrait
# Chiffres carrés, pour l'horloge et le bracelet.
GLYPHS = {
    "0": ("###", "#.#", "#.#", "#.#", "###"),
    "1": (".#.", "##.", ".#.", ".#.", "###"),
    "3": ("###", "..#", ".##", "..#", "###"),
    "7": ("###", "..#", ".#.", ".#.", ".#."),
    ":": (".", "#", ".", "#", "."),
}


# ---------------------------------------------------------------- la photographie

WALL_W, WALL_H = 404, 226  # surface de l'image, sans la marge de papier


def write(draw: ImageDraw.ImageDraw, text: str, at: Point, size: int, color: str) -> None:
    """Écrit une heure ou un code avec de petits chiffres carrés."""
    x, y = at
    for char in text:
        rows = GLYPHS[char]
        for row, line in enumerate(rows):
            for column, dot in enumerate(line):
                if dot == "#":
                    left, top = x + column * size, y + row * size
                    draw.rectangle((left, top, left + size - 1, top + size - 1), fill=color)
        x += (len(rows[0]) + 1) * size


def cut_out(portrait: Image.Image) -> Image.Image:
    """Détoure un portrait : le fond uni est retiré à partir des bords de l'image."""
    marked = portrait.convert("RGB")
    key = (255, 0, 255)
    for corner in ((0, 0), (BUST - 1, 0), (0, BUST // 2), (BUST - 1, BUST // 2)):
        if marked.getpixel(corner) != key:
            ImageDraw.floodfill(marked, corner, key, thresh=26)
    mask = Image.new("L", marked.size, 255)
    source, target = marked.load(), mask.load()
    for x in range(BUST):
        for y in range(BUST):
            if source[x, y] == key:
                target[x, y] = 0
    result = portrait.convert("RGBA")
    result.putalpha(mask)
    return result


def sepia(image: Image.Image, dark: str = DARK, light: str = LIGHT) -> Image.Image:
    """Passe une image au ton sépia en gardant sa transparence."""
    toned = ImageOps.colorize(ImageOps.autocontrast(image.convert("L")), dark, light)
    result = toned.convert("RGBA")
    result.putalpha(image.getchannel("A"))
    return result


def draw_wall() -> Image.Image:
    """Le mur du dortoir, lambrissé, et son horloge arrêtée à 03:17."""
    wall = Image.new("RGBA", (WALL_W, WALL_H), "#7a5f3e")
    draw = ImageDraw.Draw(wall)
    for x in range(0, WALL_W, 31):  # planches
        draw.line((x, 0, x, WALL_H), fill="#5b4329")
        draw.line((x + 1, 0, x + 1, WALL_H), fill="#8d7150")
    draw.rectangle((0, 116, WALL_W, 121), fill="#5b4329")
    draw.line((0, 116, WALL_W, 116), fill="#94785a")

    # Horloge : les deux aiguilles pointent presque au même endroit à 3 h 17. Des volets
    # sous le cadran donnent donc l'heure en chiffres.
    x, y = 272, 34
    draw.ellipse((x - 28, y - 28, x + 28, y + 28), fill=INK)
    draw.ellipse((x - 26, y - 26, x + 26, y + 26), fill="#8c6c46")
    draw.ellipse((x - 21, y - 21, x + 21, y + 21), fill="#f1e2bd", outline=INK)
    for mark in ((0, -18), (18, 0), (0, 18), (-18, 0)):
        draw.rectangle(
            (x + mark[0] - 1, y + mark[1] - 1, x + mark[0] + 1, y + mark[1] + 1), fill=INK
        )
    draw.line((x, y, x + 10, y + 1), fill=INK, width=3)
    draw.line((x, y, x + 16, y + 4), fill=INK, width=2)
    draw.rectangle((x - 2, y - 2, x + 2, y + 2), fill=INK)
    draw.rectangle((x - 24, y + 24, x + 24, y + 42), fill=INK)
    draw.rectangle((x - 22, y + 26, x + 22, y + 40), fill="#f1e2bd")
    write(draw, "03:17", (x - 17, y + 28), 2, INK)
    return wall


def draw_missing_person() -> Image.Image:
    """Le buste du disparu, sans visage : une veste de travail simple, col ouvert."""
    size = (170, 170)
    body = Image.new("RGBA", size)
    draw = ImageDraw.Draw(body)
    draw.rectangle((69, 30, 97, 74), fill="#a5855a")  # cou, presque caché par la déchirure
    draw.polygon([(69, 58), (97, 58), (97, 66), (83, 72), (69, 66)], fill="#7e6240")
    coat = [
        (62, 66),
        (30, 79),
        (16, 96),
        (8, 170),
        (158, 170),
        (150, 96),
        (136, 79),
        (104, 66),
        (84, 92),
    ]
    draw.polygon(coat, fill="#6b5236", outline=INK)
    draw.polygon([(69, 66), (84, 94), (97, 66), (90, 70), (76, 70)], fill="#d9c294", outline=INK)
    draw.polygon([(62, 64), (54, 76), (76, 104), (84, 92)], fill="#80643f", outline=INK)  # col
    draw.polygon([(104, 64), (112, 76), (92, 104), (84, 92)], fill="#80643f", outline=INK)
    draw.line((84, 96, 84, 170), fill=INK)
    for y in (112, 132, 152):  # boutons
        draw.rectangle((88, y, 90, y + 2), fill="#c4a877", outline=INK)
    for line in (  # plis du tissu
        (24, 100, 30, 136),
        (34, 92, 38, 112),
        (30, 140, 36, 168),
        (50, 118, 54, 160),
        (142, 100, 136, 132),
        (128, 92, 126, 110),
        (118, 122, 114, 164),
        (134, 140, 130, 168),
    ):
        draw.line(line, fill="#4c3823")
        draw.line((line[0] + 1, line[1], line[2] + 1, line[3]), fill="#7d623f")
    folds = body.load()
    for x in range(size[0]):  # ombre tramée sur les côtés et vers le bas
        for y in range(70, size[1]):
            if folds[x, y] == (107, 82, 54, 255):
                darkness = abs(x - 78) / 90 + (y - 70) / 260
                if darkness > 0.95 or (darkness > 0.62 and (x + y) % 2):
                    folds[x, y] = (86, 64, 41, 255)
                elif darkness < 0.3 and (x + y) % 2:
                    folds[x, y] = (122, 96, 64, 255)
    draw.line((31, 80, 60, 68), fill="#a08258")
    draw.line((106, 68, 135, 80), fill="#a08258")
    return body


def draw_offered_wrist() -> Image.Image:
    """Le bras tendu vers l'avant, paume ouverte, bracelet visible : le geste de l'étage 1."""
    arm = Image.new("RGBA", (170, 96))
    draw = ImageDraw.Draw(arm)
    skin, shade, shine = "#d9b581", "#a37e50", "#efd3a2"

    # Manche retroussée, du coude vers le poignet.
    draw.polygon(
        [(0, 60), (4, 34), (36, 26), (62, 25), (66, 56), (40, 72), (10, 78)],
        fill="#6b5236",
        outline=INK,
    )
    draw.line((8, 40, 56, 31), fill="#a08258", width=2)
    draw.line((14, 70, 58, 55), fill="#4c3823", width=2)
    draw.line((26, 34, 32, 66), fill="#4c3823")
    draw.polygon([(58, 22), (70, 21), (74, 57), (62, 60)], fill="#80643f", outline=INK)  # revers

    # Avant-bras, puis main ouverte.
    draw.polygon([(72, 26), (112, 28), (112, 51), (74, 54)], fill=skin, outline=INK)
    draw.line((75, 50, 111, 48), fill=shade, width=4)
    draw.line((76, 29, 110, 31), fill=shine, width=2)
    palm = [(112, 27), (124, 22), (136, 24), (141, 32), (141, 48), (132, 55), (118, 54), (112, 51)]
    draw.polygon(palm, fill=skin, outline=INK)
    for x, y, length in ((138, 24, 21), (140, 31, 25), (140, 38, 24), (137, 45, 19)):  # doigts
        draw.rounded_rectangle((x, y, x + length, y + 7), 3, fill=skin, outline=INK)
        draw.line((x + 3, y + 2, x + length - 4, y + 2), fill=shine)
        draw.line((x + length // 2 + 2, y + 2, x + length // 2 + 2, y + 5), fill=shade)
        draw.rectangle((x - 1, y + 1, x + 2, y + 6), fill=skin)
    draw.polygon(
        [(116, 28), (120, 14), (127, 6), (133, 8), (131, 17), (127, 27)], fill=skin, outline=INK
    )
    draw.line((122, 16, 128, 9), fill=shine)
    draw.rectangle((117, 25, 126, 31), fill=skin)
    draw.arc((114, 30, 134, 50), 200, 320, fill=shade)
    draw.line((120, 49, 134, 44), fill=shade, width=2)

    # Le bracelet et son écran.
    draw.polygon([(84, 24), (106, 25), (106, 54), (84, 56)], fill="#241a12", outline=INK)
    draw.rectangle((86, 31, 104, 47), fill="#fbf0cf", outline="#6b5236")
    write(draw, "3", (92, 34), 2, INK)
    return arm


def draw_hand_on_shoulder() -> Image.Image:
    """La main d'Emma, posée sur l'épaule du disparu, au bout de sa manche claire."""
    hand = Image.new("RGBA", (58, 44))
    draw = ImageDraw.Draw(hand)
    knit, shade, skin = "#e2cfa6", "#a68c62", "#c79f6b"
    draw.polygon([(0, 24), (24, 6), (34, 10), (34, 27), (8, 43), (0, 43)], fill=knit, outline=INK)
    for step in range(4):
        draw.line((6 + step * 6, 21 - step * 4, 11 + step * 6, 37 - step * 3), fill=shade)
    draw.polygon([(30, 8), (40, 7), (47, 11), (47, 23), (36, 26), (31, 25)], fill=skin, outline=INK)
    for index, x in enumerate((36, 41, 46)):
        draw.rounded_rectangle((x, 12 + index, x + 6, 29 + index), 2, fill=skin, outline=INK)
    draw.line((38, 9, 45, 12), fill="#efd3a2")
    return hand


def tear(picture: Image.Image, center: Point) -> None:
    """Arrache le visage : le papier blanc apparaît, avec un bord de fibres."""
    rng = Random(317)
    x, y = center
    edge = [
        (-30, -34),
        (-14, -43),
        (4, -37),
        (17, -45),
        (31, -33),
        (28, -15),
        (37, 2),
        (29, 18),
        (31, 31),
        (15, 36),
        (3, 30),
        (-12, 38),
        (-26, 29),
        (-24, 14),
        (-36, 3),
        (-27, -14),
    ]
    outer = [(x + dx + rng.randint(-2, 2), y + dy + rng.randint(-2, 2)) for dx, dy in edge]
    inner = [(x + dx * 86 // 100, y + dy * 86 // 100) for dx, dy in edge]
    draw = ImageDraw.Draw(picture)
    draw.polygon([(px + 2, py + 3) for px, py in outer], fill="#2a1b0f")  # ombre du bord soulevé
    draw.polygon(outer, fill="#f6ead0")
    draw.polygon(inner, fill="#e6d5b0")
    for _ in range(90):  # fibres du papier
        px, py = x + rng.randint(-22, 22), y + rng.randint(-26, 24)
        length = rng.randint(1, 4)
        draw.line(
            (px, py, px + length, py + rng.randint(-1, 1)), fill=rng.choice(("#d2bd92", "#f8efd9"))
        )


def age(picture: Image.Image) -> Image.Image:
    """Vieillit le tirage : bords assombris, grain, taches et un pli."""
    rng = Random(7)
    light = Image.new("L", picture.size, 120)
    ImageDraw.Draw(light).ellipse((-30, -40, WALL_W + 30, WALL_H + 50), fill=255)
    light = light.filter(ImageFilter.GaussianBlur(34))
    toned = ImageOps.colorize(picture.convert("L"), DARK, LIGHT, mid="#8a6b46")
    aged = ImageChops.multiply(toned, Image.merge("RGB", (light, light, light)))
    draw = ImageDraw.Draw(aged, "RGBA")
    for _ in range(1500):
        spot = (rng.randrange(WALL_W), rng.randrange(WALL_H))
        draw.point(spot, fill=(255, 238, 200, 26) if rng.random() < 0.5 else (20, 10, 4, 34))
    draw.line((0, 150, 60, 96, 96, 0), fill=(248, 232, 196, 90))
    draw.line((1, 151, 61, 97, 97, 1), fill=(30, 18, 8, 90))
    return aged


def build_photo(portraits: Path, out: Path) -> None:
    """Les cinq personnes devant le mur du dortoir. Celle du milieu n'a plus de visage."""
    picture = draw_wall()

    def stand(who: str, mood: int, left: int, rise: int = 0) -> None:
        """Place un survivant ; `rise` élève les plus grands."""
        sheet = Image.open(portraits / f"{who}_portraits.png")
        bust = cut_out(sheet.crop((mood * BUST, 0, (mood + 1) * BUST, BUST)))
        if rise:  # le bas du buste est prolongé pour rester posé sur le bord
            taller = Image.new("RGBA", (BUST, BUST + rise))
            taller.paste(bust.crop((0, BUST - rise, BUST, BUST)), (0, BUST))
            taller.paste(bust, (0, 0))
            bust = taller
        toned = sepia(bust)
        picture.alpha_composite(toned, (left, WALL_H - toned.height))

    # Expressions : 0 neutre, 1 sourire.
    stand("victor", 1, 0, 26)
    stand("adrian", 0, 278, 26)
    stand("lena", 1, 212, 8)
    stand("emma", 1, 64, 30)
    picture.alpha_composite(draw_missing_person(), (118, WALL_H - 158))
    picture.alpha_composite(draw_hand_on_shoulder(), (110, WALL_H - 92))
    tear(picture, (201, WALL_H - 124))
    picture.alpha_composite(draw_offered_wrist(), (226, WALL_H - 76))

    margin = 14
    card = Image.new("RGB", (WALL_W + 2 * margin, WALL_H + 2 * margin + 18), PAPER)
    draw = ImageDraw.Draw(card)
    draw.rectangle((0, 0, card.width - 1, card.height - 1), outline="#a98f63", width=2)
    card.paste(age(picture), (margin, margin))
    draw.rectangle((margin - 1, margin - 1, margin + WALL_W, margin + WALL_H), outline="#8b7149")
    card.resize((card.width * 2, card.height * 2), Image.NEAREST).save(
        out / "photo.png", optimize=True
    )


# ---------------------------------------------------------------- la porte du souvenir

DOOR_W, DOOR_H = 236, 240


def draw_shadow(touching: bool) -> Image.Image:
    """Silhouette anonyme derrière la vitre. `touching` : la paume est contre le verre."""
    mask = Image.new("L", (DOOR_W, DOOR_H))
    draw = ImageDraw.Draw(mask)
    x = 76  # au milieu du battant gauche, loin du montant central
    draw.ellipse((x - 17, 56, x + 17, 98), fill=255)
    draw.rectangle((x - 8, 90, x + 8, 112), fill=255)
    draw.polygon(
        [
            (x - 10, 106),
            (x - 34, 116),
            (x - 42, 134),
            (x - 44, 240),
            (x + 40, 240),
            (x + 38, 134),
            (x + 30, 116),
            (x + 10, 106),
        ],
        fill=255,
    )
    if touching:  # avant-bras levé, main ouverte
        draw.line((x + 32, 128, x + 50, 146), fill=255, width=17)
        draw.line((x + 50, 146, x + 46, 104), fill=255, width=14)
        draw.ellipse((x + 34, 80, x + 58, 106), fill=255)
        for dx, top in ((36, 66), (42, 61), (48, 61), (54, 66)):
            draw.line((x + dx, 90, x + dx, top), fill=255, width=4)
        draw.line((x + 36, 98, x + 27, 88), fill=255, width=5)
    else:  # poing ramené en arrière
        draw.line((x + 32, 128, x + 44, 158), fill=255, width=17)
        draw.line((x + 44, 158, x + 36, 126), fill=255, width=14)
        draw.ellipse((x + 25, 108, x + 47, 130), fill=255)
    return mask


def build_glass_door(out: Path) -> None:
    """Deux images : la silhouette recule le poing, puis frappe la vitre."""
    sheet = Image.new("RGB", (DOOR_W * 2, DOOR_H))
    for index, touching in enumerate((False, True)):
        sheet.paste(draw_glass_door(touching), (index * DOOR_W, 0))
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(
        out / "glass_door.png", optimize=True
    )


def draw_glass_door(touching: bool) -> Image.Image:
    """La porte vue du bon côté : lumière froide derrière, ombre, verre dépoli, puis montants."""
    glow = Image.new("RGB", (DOOR_W, DOOR_H), "#1d4a5a")
    halo = Image.new("L", glow.size)
    ImageDraw.Draw(halo).ellipse((-10, 20, 176, 250), fill=255)
    halo = halo.filter(ImageFilter.GaussianBlur(30))
    glow.paste(Image.new("RGB", glow.size, "#bdf0f5"), (0, 0), halo)

    shadow = draw_shadow(touching)
    rim = shadow.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(3))
    glow.paste(Image.new("RGB", glow.size, "#effdff"), (0, 0), rim)  # contour de lumière
    glow.paste(
        Image.new("RGB", glow.size, "#0a171d"), (0, 0), shadow.filter(ImageFilter.GaussianBlur(1))
    )
    if touching:  # contact : la paume devient nette et claire contre le verre
        palm = Image.new("L", glow.size)
        ImageDraw.Draw(palm).ellipse((113, 84, 131, 103), fill=150)
        glow.paste(
            Image.new("RGB", glow.size, "#7fb9c4"), (0, 0), palm.filter(ImageFilter.GaussianBlur(3))
        )

    # Verre dépoli : grain vertical et deux reflets en biais.
    rng = Random(3)
    draw = ImageDraw.Draw(glow, "RGBA")
    for _ in range(1700):
        x, y = rng.randrange(DOOR_W), rng.randrange(DOOR_H)
        draw.line((x, y, x, y + rng.randint(1, 5)), fill=(225, 250, 255, rng.randint(10, 34)))
    for left in (18, 134):
        for start, width in ((left + 44, 16), (left + 68, 5)):
            top, bottom = start, start - 64
            band = [(top, 0), (top + width, 0), (bottom + width, 240), (bottom, 240)]
            draw.polygon(band, fill=(235, 252, 255, 28))

    draw_bars(glow)
    return glow


def draw_bars(door: Image.Image) -> None:
    """Cadre de fer, montant central, traverse, rivets, poignées et chaîne."""
    draw = ImageDraw.Draw(door)

    def beam(box: tuple[int, int, int, int]) -> None:
        """Une barre de fer, éclairée en haut à gauche."""
        left, top, right, bottom = box
        draw.rectangle(box, fill="#2b211c", outline="#0c0807")
        draw.line((left + 1, top + 1, right - 1, top + 1), fill="#67564a")
        draw.line((left + 1, top + 1, left + 1, bottom - 1), fill="#54463c")

    beam((0, 0, DOOR_W - 1, 13))
    beam((0, DOOR_H - 18, DOOR_W - 1, DOOR_H - 1))
    for x in (0, DOOR_W - 14):
        beam((x, 0, x + 13, DOOR_H - 1))
    beam((DOOR_W // 2 + 16, 13, DOOR_W // 2 + 27, DOOR_H - 18))  # jonction des deux battants
    beam((DOOR_W // 2 + 28, 13, DOOR_W // 2 + 39, DOOR_H - 18))
    for x in (4, DOOR_W - 10, DOOR_W // 2 + 19, DOOR_W // 2 + 31):
        for y in range(6, DOOR_H - 8, 38):
            draw.rectangle((x, y, x + 3, y + 3), fill="#8a7462", outline="#0c0807")
    for x in (DOOR_W // 2 + 10, DOOR_W // 2 + 40):  # poignées de laiton
        draw.rounded_rectangle((x, 126, x + 6, 172), 3, fill="#b17a2c", outline="#1c0f06")
        draw.line((x + 2, 130, x + 2, 168), fill="#f0c26a")
    for step in range(11):  # chaîne passée dans les poignées
        x, y = 128 + step * 4, 148 + (step * (10 - step)) // 3
        draw.rounded_rectangle(
            (x, y, x + 6, y + 4), 2, outline="#a7a39a" if step % 2 else "#6c6862", width=1
        )
