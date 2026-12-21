#!/usr/bin/env python3
"""Copy-only inventory and organizer for AXIOME Stitch exports (Python 3.10+)."""

import argparse
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
from html import unescape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import subprocess
import unicodedata


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "design"
OUTPUT = ROOT / "design_organized"
FLOORS = [
    ("le_reveil", "coffres_personnels", "porte_double_verrou"),
    ("les_secrets", "broyeuse", "bureau_archiviste"),
    ("le_dilemme", "tableau_consequences", "pupitre_veto"),
    ("le_marche", "marche_noir", "banque_dettes"),
    ("le_labyrinthe", "salle_miroirs", "brouilleur"),
    ("la_penurie", "reserve_cachee", "tableau_donateurs"),
    ("le_tribunal", "banc_temoin", "salle_deliberations"),
    ("la_verite", "registre_cameras", "serveur_supprime"),
    ("le_sacrifice", "salle_refroidissement", "tableau_testaments"),
    ("le_jugement", "miroir_memoire", "siege_axiome"),
]
BOARDS = ["planche_personnages", "fiche_personnages", "marche", "actions",
          "portraits", "reactions", "integration_moteur"]
CHARACTERS = ["victor", "lena", "adrian", "emma"]


def slug(text: str) -> str:
    text = unicodedata.normalize("NFKD", unescape(text)).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")


def words(text: str) -> str:
    return "_".join(w for w in slug(text).split("_")
                    if w not in {"de", "des", "du", "la", "le", "les", "a", "l", "d"})


def date(ns: int) -> str:
    return datetime.fromtimestamp(ns / 1e9, timezone.utc).isoformat(timespec="seconds")


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        h = hashlib.sha256()
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def snapshot(root: Path) -> dict:
    result = {}
    for p in sorted(root.rglob("*")):
        if p.is_symlink():
            raise RuntimeError(f"Lien symbolique non pris en charge : {p}")
        st = p.stat()
        result[p.relative_to(root).as_posix()] = {
            "kind": "file" if p.is_file() else "directory",
            "mtime_ns": st.st_mtime_ns, "mode": st.st_mode,
            **({"size": st.st_size, "sha256": digest(p)} if p.is_file() else {}),
        }
    return result


class Document(HTMLParser):
    def __init__(self, text: str):
        super().__init__()
        self.refs = []
        self.title = []
        self.text = []
        self.in_title = False
        self.hidden = 0
        self.feed(text)
        self.refs.extend(re.findall(r"url\(\s*['\"]?([^)'\"]+)", text))
        self.refs.extend(re.findall(r"@import\s+['\"]([^'\"]+)", text))

    def handle_starttag(self, tag, attrs):
        if tag == "title":
            self.in_title = True
        if tag in {"script", "style"}:
            self.hidden += 1
        for key, value in attrs:
            if value and key in {"src", "href", "poster", "data"}:
                self.refs.append(value)
            if value and key == "srcset" and not value.startswith("data:"):
                self.refs.extend(part.strip().split()[0] for part in value.split(",") if part.strip())

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        if tag in {"script", "style"}:
            self.hidden = max(0, self.hidden - 1)

    def handle_data(self, data):
        if self.in_title:
            self.title.append(data)
        if not self.hidden and data.strip():
            self.text.append(data.strip())


def local_refs(text: str) -> list[str]:
    from urllib.parse import unquote, urlsplit
    refs = set()
    for ref in Document(text).refs:
        parsed = urlsplit(ref.strip())
        if not parsed.scheme and not parsed.netloc and parsed.path:
            refs.add(unquote(parsed.path))
    return sorted(refs)


def floor_path(number: int) -> str:
    return f"01_etages/etage_{number:02}_{FLOORS[number - 1][0]}"


def classify(title: str, text: str, folder: str) -> tuple[str, str]:
    normalized = words(title)
    if "bilan" in normalized:
        return "02_bilan/bilan_epreuve", ""
    if "ten_story_spire" in slug(title):
        return f"_non_classe/{slug(folder)}", "Prototype anglais : Astrolabe Lock, personnages Rowan/Vesper/Cairn/Lira ; aucun défi AXIOME correspondant."
    for board in BOARDS:
        if (f"_{words(board)}_" in f"_{normalized}_"
                and "etage" not in normalized and "epreuve" not in normalized):
            char = next((c for c in CHARACTERS if c in normalized), None)
            suffix = f"/{char}" if char and board in {"marche", "actions", "portraits", "reactions"} else ""
            return f"03_personnages/{board}{suffix}", ""
    match = re.search(r"(?:etage|floor)_0?(\d+)(?:_|$)", slug(title + " " + text))
    if match and 1 <= int(match[1]) <= 10:
        number = int(match[1])
        for challenge in FLOORS[number - 1][1:]:
            if words(challenge) in normalized:
                return f"{floor_path(number)}/challenges/{challenge}", ""
        if "epreuve" not in normalized:
            return f"{floor_path(number)}/map", ""
    return f"_non_classe/{slug(folder)}", "Titre non reconnu : classement manuel nécessaire."


def inventory() -> tuple[list[dict], list[Path]]:
    screens = []
    owned = set()
    htmls = sorted(p for p in SOURCE.rglob("*") if p.suffix.lower() in {".html", ".htm"})
    if len({p.parent for p in htmls}) != len(htmls):
        raise RuntimeError("Plusieurs HTML dans un même dossier : préciser le fichier principal.")
    for html in htmls:
        files = sorted(p for p in html.parent.rglob("*") if p.is_file())
        if owned.intersection(files):
            raise RuntimeError("Dossiers d'écrans imbriqués : attribution ambiguë.")
        owned.update(files)
        doc = Document(html.read_text(encoding="utf-8"))
        title = " ".join(doc.title) or " ".join(doc.text[:3]) or html.parent.name
        slot, note = classify(title, " ".join(doc.text), html.parent.name)
        pngs = sorted(html.parent.glob("*.png"))
        preview = next((p for p in pngs if p.name in {"screen.png", "preview.png"}), None)
        if preview is None and len(pngs) == 1:
            preview = pngs[0]
        notes = [note] if note else []
        notes.append("Aperçu PNG absent ; statut visuel indéterminable." if preview is None
                     else "Aperçu à examiner manuellement avant de valider le statut.")
        screens.append({
            "source": html.parent.relative_to(ROOT).as_posix(),
            "html": html.name, "png": preview.name if preview else None,
            "title": title, "slot": slot, "status": "A_VERIFIER",
            "mtime_ns": max(p.stat().st_mtime_ns for p in files),
            "files": [{"path": p.relative_to(html.parent).as_posix(),
                       "mtime": date(p.stat().st_mtime_ns), "sha256": digest(p)} for p in files],
            "notes": notes, "reason": note,
        })
    extras = sorted(p for p in SOURCE.rglob("*") if p.is_file() and p not in owned)
    return screens, extras


def plan(screens: list[dict]) -> dict:
    groups = defaultdict(list)
    for screen in screens:
        groups[screen["slot"]].append(screen)
    for slot, group in groups.items():
        # Exact date tie: prefer the explicitly branded AXIOME map, then path.
        group.sort(key=lambda s: (s["mtime_ns"], "| AXIOME" in s["title"], s["source"]), reverse=True)
        used = set()
        for index, screen in enumerate(group):
            screen["main"] = index == 0
            screen["destination"] = slot
            if index:
                stamp = datetime.fromtimestamp(screen["mtime_ns"] / 1e9, timezone.utc).strftime("%Y%m%d_%H%M")
                candidate = stamp
                count = 2
                while candidate in used:
                    candidate = f"{stamp}_{count:02}"
                    count += 1
                used.add(candidate)
                screen["destination"] = f"{slot}/_anciennes_versions/{candidate}"
            if len(group) > 1 and abs(group[0]["mtime_ns"] - screen["mtime_ns"]) <= 120 * 10**9:
                screen["notes"].append("Dates identiques ou proches (≤ 2 min) : approbation incertaine. À égalité, titre explicitement AXIOME prioritaire, puis chemin décroissant ; toutes les versions sont conservées.")
    return dict(groups)


def write(path: Path, text: str) -> None:
    if not path.resolve().is_relative_to(OUTPUT):
        raise RuntimeError(f"Écriture hors destination refusée : {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_text(encoding="utf-8") != text:
        path.write_text(text, encoding="utf-8")


def copy(source: Path, destination: Path) -> None:
    if not destination.resolve().is_relative_to(OUTPUT):
        raise RuntimeError(f"Copie hors destination refusée : {destination}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    if not destination.exists() or digest(source) != digest(destination):
        shutil.copy2(source, destination)


def table(slots: list[str], groups: dict) -> list[str]:
    rows = ["| Écran / chemin | Statut | Dernière modification (UTC) |", "|---|---|---|"]
    for slot in slots:
        screen = groups.get(slot, [None])[0]
        rows.append(f"| [{slot}]({slot}/) | {screen['status'] if screen else 'MANQUANT'} | {date(screen['mtime_ns']) if screen else '—'} |")
    return rows


def readme(screens: list[dict], groups: dict, extras: list[dict], broken: list[str], report: dict) -> str:
    lines = ["# AXIOME — Index des exports", "",
             "AXIOME – « Le Tour des Dix Épreuves » est un RPG français 2D pixel-art sur dix étages, avec Victor (VOUS), Lena, Adrian et Emma. Ce dossier rassemble des copies des exports Google Stitch : cartes, défis, bilan et planches de personnages. Le dossier original `design/` reste intact. Chaque `source.txt` donne la provenance, le titre, les fichiers, les dates et les réserves ; `_tools/inventory.json` contient l’inventaire exhaustif.", "", "## Arborescence", "", "```text", "design_organized/", "  README.md", "  01_etages/"]
    for n, (name, first, second) in enumerate(FLOORS, 1):
        lines.extend([f"    etage_{n:02}_{name}/", "      map/", "      challenges/", f"        {first}/", f"        {second}/"])
    lines.extend(["  02_bilan/bilan_epreuve/", "  03_personnages/"])
    for board in BOARDS:
        lines.append(f"    {board}/")
        if board in {"marche", "actions", "portraits", "reactions"}:
            lines.extend(f"      {c}/" for c in CHARACTERS)
    lines.extend(["  _non_classe/", "    classic_rpg_dialogue_interface/", "    main_game_screen_floor_03/", "    fichiers_annexes/", "  _tools/", "    organize.py", "    inventory.json", "    verification.json", "```", "",
                  "Dans chaque emplacement : `index.html`, `source.txt` et assets aux chemins originaux. `preview.png` est copié uniquement si un véritable aperçu existe. Les anciennes versions se trouvent dans `_anciennes_versions/YYYYMMDD_HHMM/` (suffixe numérique en cas de collision).", "", "## Étages"])
    for n, (_, first, second) in enumerate(FLOORS, 1):
        base = floor_path(n)
        lines.extend(["", f"### Étage {n:02}", ""] + table([f"{base}/map", f"{base}/challenges/{first}", f"{base}/challenges/{second}"], groups))
    lines.extend(["", "## Personnages", ""] + table(sorted(s for s in groups if s.startswith("03_personnages/")), groups))
    lines.extend(["", "## Bilan", ""] + table(["02_bilan/bilan_epreuve"], groups))
    lines.extend(["", "## Non classé", "", "| Chemin | Motif |", "|---|---|"])
    for s in screens:
        if s["slot"].startswith("_non_classe/"):
            lines.append(f"| [{s['destination']}]({s['destination']}/) | {s['reason']} |")
    for extra in extras:
        lines.append(f"| `{extra['destination']}` | {extra['reason']} |")
    lines.extend(["", "## Versions", "", "Date de référence : maximum des dates de modification des fichiers du dossier (UTC), sans utiliser la date du dossier créée à l’extraction. Les dates d’export ne prouvent pas l’ordre de génération dans Stitch.", ""])
    for slot, group in sorted(groups.items()):
        if len(group) > 1:
            lines.append(f"- **{slot}** : principale `{group[0]['source']}` ({date(group[0]['mtime_ns'])}).")
            lines.extend(f"  - Ancienne : `{s['source']}` → `{s['destination']}` ({date(s['mtime_ns'])})." for s in group[1:])
    lines.extend(["", "## Points d’attention", "",
                  f"- {sum(s['png'] is None for s in screens)} aperçus PNG absents : aucun `preview.png` ne peut être copié pour ces écrans. Les PNG dans `images/` sont des assets, pas des captures complètes. Les quatre ZIP ont également été inspectés : aucun aperçu complet.",
                  "- Statuts : OK = artwork visible ; VIDE = cadres sans artwork ; PARTIEL = cadres remplis et vides ; A_VERIFIER = indéterminable. Faute d’aperçus, aucun écran n’est déclaré VIDE ou PARTIEL ; tous restent A_VERIFIER. Le contenu HTML ne constitue pas une validation visuelle.",
                  "- Écrans attendus manquants : " + (", ".join(report["missing"]) or "aucun (10 cartes, 20 défis, 7 catégories de planches et bilan présents)."),
                  "- La carte de l’étage 03 a deux dates strictement identiques : la variante au titre « Étage 03 – Le Dilemme | AXIOME » est retenue par préférence explicite de marque ; approbation à confirmer.",
                  "- La fiche HD-2D est plus récente que la fiche du projet sprites et devient principale conformément à la règle de date, même si les rôles et costumes diffèrent (Lena technicienne/protectrice). La fiche sprites reste archivée.",
                  "- Des dépendances distantes (Tailwind CDN, polices Google) nécessitent Internet ; elles ne sont pas téléchargées. Les scripts et URL externes sont conservés à l’identique.",
                  "- Références locales HTML/CSS manquantes : " + (str(len(broken)) if broken else "aucune ; toutes les références statiques détectées sont présentes dans leur emplacement."),
                  *[f"  - `{item}`" for item in broken],
                  "", "## Vérification", "",
                  f"- Écrans trouvés : {len(screens)} ; placés : {len(screens)} ({report['main']} principaux classés, {report['old']} anciennes versions, {report['unclassified']} non classés). Chaque dossier source apparaît exactement une fois dans l’inventaire.",
                  f"- {len(extras)} fichiers annexes copiés séparément (4 ZIP et une documentation) ; aucun contenu d’archive n’est recompté comme écran.",
                  f"- Original : {report['source_files_before']} fichiers avant/après ; noms, tailles, SHA-256, modes et dates de modification des fichiers/dossiers identiques. État Git de `design/` identique avant/après.",
                  "- HTML et assets copiés vérifiés octet pour octet. Résultats détaillés dans `_tools/verification.json`.",
                  "", "## Conventions et réexécution", "",
                  "- Dossiers de classement en ASCII snake_case ; noms internes des assets conservés pour les liens relatifs. HTML copié sous `index.html` ; aucun HTML réécrit.",
                  "- Version la plus récente à la racine de l’emplacement ; versions précédentes dans `_anciennes_versions/`. Aucune suppression de fichier ni déduplication.",
                  "- Ajouter un nouvel export dans la collection source lors d’un import distinct, puis lancer les commandes ci-dessous. Le script lui-même ne modifie jamais `design/`. Vérifier le classement proposé ; ajuster `classify()` pour un nouveau type d’écran. Les nouveaux aperçus demandent une inspection humaine avant validation du statut.",
                  "- Le script ne supprime rien à la réexécution ; à sources identiques, fichiers, contenu et dates restent identiques. Les fichiers non gérés de destination sont conservés.",
                  "", "```sh", "python3 design_organized/_tools/organize.py --dry-run", "python3 design_organized/_tools/organize.py", "```", ""])
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="Afficher le plan sans aucune écriture")
    args = parser.parse_args()
    before = snapshot(SOURCE)
    git_args = ["git", "status", "--porcelain=v1", "--untracked-files=all", "--", "design/"]
    git_before = subprocess.run(git_args, cwd=ROOT, capture_output=True, text=True)
    screens, extra_paths = inventory()
    groups = plan(screens)
    if sum(s["slot"].startswith("_non_classe/") for s in screens) > 10:
        raise RuntimeError("Plus de dix écrans non classés : clarification nécessaire.")
    extras = []
    for p in extra_paths:
        relative = p.relative_to(SOURCE)
        # Preserve relative structure for supplemental files; normalize directories.
        dest = Path("_non_classe/fichiers_annexes").joinpath(*(slug(v) for v in relative.parts[:-1]), relative.name)
        extras.append({"source": p.relative_to(ROOT).as_posix(), "destination": dest.as_posix(),
                       "reason": "Archive source conservée sans réextraction." if p.suffix == ".zip" else "Documentation de conception transversale, hors écran."})
    print("| Chemin original → | Destination | Statut |")
    print("|---|---|---|")
    for s in screens:
        print(f"| {s['source']} | design_organized/{s['destination']} | {s['status']} |")
    for e in extras:
        print(f"| {e['source']} | design_organized/{e['destination']} | ANNEXE |")
    if args.dry_run:
        assert before == snapshot(SOURCE), "Source modifiée pendant l’inventaire"
        print(f"Simulation : {len(screens)} écrans, {len(extras)} annexes ; aucune écriture.")
        return
    if len({s["destination"] for s in screens}) != len(screens):
        raise RuntimeError("Collision de destinations")
    broken = []
    copied = []
    for s in screens:
        origin = ROOT / s["source"]
        target = OUTPUT / s["destination"]
        for file in s["files"]:
            name = file["path"]
            out_name = "index.html" if name == s["html"] else "preview.png" if name == s["png"] else name
            copy(origin / name, target / out_name)
            copied.append((origin / name, target / out_name))
        # Preserve aliases only when an original-name reference actually needs one.
        for file in s["files"]:
            if Path(file["path"]).suffix.lower() not in {".html", ".htm", ".css"}:
                continue
            original_file = origin / file["path"]
            output_file = target / ("index.html" if file["path"] == s["html"] else file["path"])
            for ref in local_refs(original_file.read_text(encoding="utf-8")):
                resolved = (output_file.parent / ref).resolve()
                original_ref = (original_file.parent / ref).resolve()
                if not resolved.is_relative_to(target.resolve()):
                    broken.append(f"{s['destination']}/{output_file.name} → {ref} (hors emplacement)")
                elif not resolved.is_file() and original_ref.is_file() and original_ref.is_relative_to(origin.resolve()):
                    copy(original_ref, resolved)
                    copied.append((original_ref, resolved))
                elif not resolved.is_file():
                    broken.append(f"{s['destination']}/{output_file.name} → {ref}")
        metadata = {**s, "last_modified": date(s["mtime_ns"]),
                    "assets": [f["path"] for f in s["files"] if f["path"] not in {s["html"], s["png"]}]}
        write(target / "source.txt", json.dumps(metadata, ensure_ascii=False, indent=2) + "\n")
    for e in extras:
        copy(ROOT / e["source"], OUTPUT / e["destination"])
        copied.append((ROOT / e["source"], OUTPUT / e["destination"]))
        write(OUTPUT / (e["destination"] + ".source.txt"), json.dumps(e, ensure_ascii=False, indent=2) + "\n")
    assert all(digest(a) == digest(b) for a, b in copied), "Copie non identique"
    after = snapshot(SOURCE)
    assert before == after, "Le dossier source a changé pendant la copie"
    git_after = subprocess.run(git_args, cwd=ROOT, capture_output=True, text=True)
    assert (git_before.returncode, git_before.stdout) == (git_after.returncode, git_after.stdout)
    expected = [f"{floor_path(n)}/{suffix}" for n, (_, a, b) in enumerate(FLOORS, 1)
                for suffix in ["map", f"challenges/{a}", f"challenges/{b}"]]
    expected += ["02_bilan/bilan_epreuve"]
    expected += [f"03_personnages/{b}" for b in BOARDS]
    missing = [slot for slot in expected if not any(s == slot or s.startswith(slot + "/") for s in groups)]
    report = {
        "found": len(screens), "placed": len(screens),
        "main": sum(s["main"] and not s["slot"].startswith("_non_classe/") for s in screens),
        "old": sum(not s["main"] for s in screens),
        "unclassified": sum(s["slot"].startswith("_non_classe/") for s in screens),
        "source_files_before": sum(v["kind"] == "file" for v in before.values()),
        "source_files_after": sum(v["kind"] == "file" for v in after.values()),
        "source_unchanged": True, "git_status_unchanged": True,
        "git_available": git_before.returncode == 0,
        "byte_identical_copies": len(copied), "missing": missing,
        "missing_previews": [s["source"] for s in screens if s["png"] is None],
        "broken_local_references": broken, "source_snapshot": before,
    }
    write(OUTPUT / "_tools/inventory.json", json.dumps({"screens": screens, "extras": extras}, ensure_ascii=False, indent=2) + "\n")
    write(OUTPUT / "_tools/verification.json", json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    write(OUTPUT / "README.md", readme(screens, groups, extras, broken, report))
    print(f"Vérifié : {len(screens)}/{len(screens)} écrans ; {report['main']} principaux, {report['old']} anciens, {report['unclassified']} non classés ; {len(broken)} références locales cassées ; source inchangée.")


if __name__ == "__main__":
    main()
