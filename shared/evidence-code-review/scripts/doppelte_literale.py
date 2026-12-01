#!/usr/bin/env python3
"""Findet doppelte String-Literale und literale Versionen in pom.xml im Diff.

Aufruf: git diff <basis>...HEAD | doppelte_literale.py [--repo <repo-ordner>]

Ausgabe: Abschnitt "Doppelte Literale" (Literale ab 15 Zeichen in mindestens
2 Dateien) und Abschnitt "Versionen in pom.xml" (fest eingetragene Versionen
in dependency, plugin oder extension). Die Zeilennummern stammen aus dem Diff.
"""
import argparse
import html
import re
import sys
from pathlib import Path

CODE_ENDUNGEN = {".java", ".kt", ".kts", ".groovy", ".scala", ".js", ".jsx",
                 ".ts", ".tsx", ".py", ".cs", ".go", ".php", ".rb", ".swift"}
LITERAL = re.compile(r'"((?:[^"\\]|\\.)*)"')
HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")
TAG = re.compile(r"<(/?)([\w.:-]+)[^>]*?(/?)>")
VERSION = re.compile(r"<version>.*?</version>")
UMGEBUNG = {"dependency", "plugin", "extension"}


def _dateipfad(kopf):
    pfad = kopf[4:]
    if pfad == "/dev/null":
        return None
    return pfad[2:] if pfad.startswith("b/") else pfad


def diff_parsen(diff_text):
    """Liefert (datei, zeile, text) für jede hinzugefügte Zeile im Diff."""
    treffer = []
    datei, zeile, vorige = None, 0, ""
    for roh in diff_text.splitlines():
        kopf, vorige = vorige.startswith("--- ") and roh.startswith("+++ "), roh
        if kopf:
            datei = _dateipfad(roh)
        elif roh.startswith("@@"):
            zeile = int(HUNK.match(roh).group(1)) if HUNK.match(roh) else 0
        elif datei and roh.startswith("+"):
            treffer.append((datei, zeile, roh[1:]))
            zeile += 1
        elif datei and roh.startswith(" "):
            zeile += 1
    return treffer


def _ist_code(datei):
    return Path(datei).suffix in CODE_ENDUNGEN


def literale_finden(diff_text, min_laenge=15, min_dateien=2):
    gruppen = {}
    for datei, zeile, text in diff_parsen(diff_text):
        if not _ist_code(datei):
            continue
        for treffer in LITERAL.finditer(text):
            roh = treffer.group(1)
            if len(roh) < min_laenge:
                continue
            gruppe = gruppen.setdefault(html.unescape(roh),
                                        {"wert": roh, "stellen": [], "varianten": set()})
            gruppe["stellen"].append((datei, zeile))
            gruppe["varianten"].add(roh)
    passend = [g for g in gruppen.values()
               if len({d for d, _ in g["stellen"]}) >= min_dateien]
    return sorted(passend, key=lambda g: -len(g["stellen"]))


def _umgebendes_element(zeilen, zeile):
    """Gibt das oberste offene Element vor dem <version>-Tag in der Zeile `zeile` zurück."""
    kopf = zeilen[:zeile]
    kopf[-1] = kopf[-1][:kopf[-1].find("<version>")]
    text = re.sub(r"<!--.*?-->|<\?.*?\?>", "", "\n".join(kopf), flags=re.S)
    stack = []
    for m in TAG.finditer(text):
        schliessend, name, selbst = m.groups()
        if schliessend:
            if stack:
                stack.pop()
        elif not selbst:
            stack.append(name)
    return stack[-1] if stack else None


def pom_versionen_finden(diff_text, repo_dir):
    treffer = []
    for datei, zeile, text in diff_parsen(diff_text):
        if Path(datei).name != "pom.xml" or "${" in text or not VERSION.search(text):
            continue
        pfad = Path(repo_dir) / datei
        if not pfad.is_file():
            continue
        zeilen = pfad.read_text(encoding="utf-8").splitlines()
        element = _umgebendes_element(zeilen, zeile)
        if element in UMGEBUNG:
            treffer.append({"datei": datei, "zeile": zeile,
                            "text": text.strip(), "element": element})
    return treffer


def _literal_abschnitt(gruppen):
    if not gruppen:
        return ["Keine doppelten Literale (ab 15 Zeichen in mindestens 2 Dateien)."]
    zeilen = []
    for g in gruppen:
        dateien = {d for d, _ in g["stellen"]}
        zeilen.append(f'Literal "{g["wert"]}" in {len(dateien)} Dateien, '
                      f'{len(g["stellen"])} Stellen')
        if len(g["varianten"]) > 1:
            zeilen.append("  Schreibweisen: " + " | ".join(sorted(g["varianten"])))
        zeilen += [f"  {d}:{z}" for d, z in g["stellen"]]
    return zeilen


def _pom_abschnitt(treffer):
    if not treffer:
        return ["Keine literalen Versionen in pom.xml."]
    return [f'{t["datei"]}:{t["zeile"]} {t["text"]} in {t["element"]}' for t in treffer]


def main():
    parser = argparse.ArgumentParser(description="Doppelte Literale und pom.xml-Versionen im Diff")
    parser.add_argument("--repo", default=".", help="Repo-Ordner, Standard: .")
    args = parser.parse_args()
    diff = sys.stdin.read()
    print("## Doppelte Literale")
    print("\n".join(_literal_abschnitt(literale_finden(diff))))
    print()
    print("## Versionen in pom.xml")
    print("\n".join(_pom_abschnitt(pom_versionen_finden(diff, args.repo))))


if __name__ == "__main__":
    main()
