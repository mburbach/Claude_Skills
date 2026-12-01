#!/usr/bin/env python3
"""Tests für doppelte_literale.py. Aufruf: python3 -m unittest test_doppelte_literale.py"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import doppelte_literale as dl  # noqa: E402

SKRIPT = Path(__file__).resolve().parent / "doppelte_literale.py"

XSS = '<img src=x onerror=alert(1)>'


def datei_diff(pfad, zeilen, start=1):
    """Baut einen Diff-Abschnitt, der eine neue Datei mit den gegebenen Zeilen anlegt."""
    kopf = [
        f"diff --git a/{pfad} b/{pfad}",
        "new file mode 100644",
        "--- /dev/null",
        f"+++ b/{pfad}",
        f"@@ -0,0 +{start},{len(zeilen)} @@",
    ]
    return "\n".join(kopf + ["+" + z for z in zeilen]) + "\n"


class LiteraleFinden(unittest.TestCase):
    def test_gleiches_literal_in_zwei_dateien_wird_gemeldet_mit_ort(self):
        diff = datei_diff("src/test/java/ATest.java", ["class A {", f'  String X = "{XSS}";', "}"]) + \
            datei_diff("src/test/java/BTest.java", ["class B {", "", f'  check("{XSS}");', "}"])
        gruppen = dl.literale_finden(diff)
        self.assertEqual(len(gruppen), 1)
        self.assertEqual(gruppen[0]["wert"], XSS)
        self.assertEqual(gruppen[0]["stellen"],
                         [("src/test/java/ATest.java", 2), ("src/test/java/BTest.java", 3)])

    def test_html_entities_zaehlen_als_derselbe_wert(self):
        diff = datei_diff("ATest.java", [f'String X = "{XSS}";']) + \
            datei_diff("BTest.java", ['String Y = "&lt;img src=x onerror=alert(1)&gt;";'])
        gruppen = dl.literale_finden(diff)
        self.assertEqual(len(gruppen), 1)
        self.assertEqual(len(gruppen[0]["stellen"]), 2)
        self.assertIn("&lt;img src=x onerror=alert(1)&gt;", gruppen[0]["varianten"])
        self.assertIn(XSS, gruppen[0]["varianten"])

    def test_mehrfach_in_nur_einer_datei_wird_nicht_gemeldet(self):
        diff = datei_diff("ATest.java", [f'a("{XSS}");', f'b("{XSS}");'])
        self.assertEqual(dl.literale_finden(diff), [])

    def test_kurze_literale_unter_15_zeichen_werden_ignoriert(self):
        diff = datei_diff("A.java", ['x("kurzer wert");']) + datei_diff("B.java", ['y("kurzer wert");'])
        self.assertEqual(dl.literale_finden(diff), [])

    def test_genau_15_zeichen_zaehlen(self):
        wert = "a" * 15
        diff = datei_diff("A.java", [f'x("{wert}");']) + datei_diff("B.java", [f'y("{wert}");'])
        self.assertEqual(len(dl.literale_finden(diff)), 1)

    def test_entfernte_und_kontextzeilen_zaehlen_nicht(self):
        diff = (
            "diff --git a/A.java b/A.java\n--- a/A.java\n+++ b/A.java\n"
            "@@ -1,2 +1,2 @@\n"
            f' alt("{XSS}");\n'
            f'-weg("{XSS}");\n'
            '+neu();\n'
        ) + datei_diff("B.java", [f'x("{XSS}");'])
        self.assertEqual(dl.literale_finden(diff), [])

    def test_zeilennummer_folgt_dem_hunk_kopf_und_kontext(self):
        diff = (
            "diff --git a/A.java b/A.java\n--- a/A.java\n+++ b/A.java\n"
            "@@ -40,2 +40,3 @@\n"
            " kontext();\n"
            "-alt();\n"
            f'+neu("{XSS}");\n'
            " kontext();\n"
        ) + datei_diff("B.java", [f'x("{XSS}");'])
        gruppen = dl.literale_finden(diff)
        self.assertEqual(gruppen[0]["stellen"][0], ("A.java", 41))

    def test_escapte_anfuehrungszeichen_beenden_das_literal_nicht(self):
        wert = r'<a href=\"javascript:x\">'
        diff = datei_diff("A.java", [f'x("{wert}");']) + datei_diff("B.java", [f'y("{wert}");'])
        gruppen = dl.literale_finden(diff)
        self.assertEqual(len(gruppen), 1)
        self.assertEqual(gruppen[0]["wert"], wert)

    def test_keine_codedatei_wird_ignoriert(self):
        wert = "http://maven.apache.org/POM/4.0.0"
        diff = datei_diff("a/pom.xml", [f'<project xmlns="{wert}">']) + \
            datei_diff("b/pom.xml", [f'<project xmlns="{wert}">'])
        self.assertEqual(dl.literale_finden(diff), [])

    def test_haeufigste_gruppe_zuerst(self):
        selten = "selten benutzter wert"
        diff = datei_diff("A.java", [f'a("{selten}");', f'a("{XSS}");']) + \
            datei_diff("B.java", [f'b("{selten}");', f'b("{XSS}");']) + \
            datei_diff("C.java", [f'c("{XSS}");'])
        gruppen = dl.literale_finden(diff)
        self.assertEqual([g["wert"] for g in gruppen], [XSS, selten])


POM = """<project>
  <modelVersion>4.0.0</modelVersion>
  <parent>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-parent</artifactId>
    <version>3.3.0</version>
  </parent>
  <artifactId>demo</artifactId>
  <version>1.0.0-SNAPSHOT</version>
  <properties>
    <jsoup.version>1.17.2</jsoup.version>
  </properties>
  <dependencies>
    <dependency>
      <groupId>org.jsoup</groupId>
      <artifactId>jsoup</artifactId>
      <version>${jsoup.version}</version>
    </dependency>
    <dependency>
      <groupId>org.owasp</groupId>
      <artifactId>encoder</artifactId>
      <version>1.2.3</version>
    </dependency>
  </dependencies>
  <build>
    <plugins>
      <plugin>
        <artifactId>maven-surefire-plugin</artifactId>
        <version>3.2.5</version>
      </plugin>
    </plugins>
  </build>
</project>
"""


class PomVersionen(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name)
        (self.repo / "modul").mkdir()
        (self.repo / "modul" / "pom.xml").write_text(POM)
        self.diff = datei_diff("modul/pom.xml", POM.rstrip("\n").split("\n"))

    def tearDown(self):
        self.tmp.cleanup()

    def test_literale_version_in_dependency_und_plugin_wird_gemeldet(self):
        treffer = dl.pom_versionen_finden(self.diff, self.repo)
        self.assertEqual([(t["datei"], t["zeile"], t["element"]) for t in treffer],
                         [("modul/pom.xml", 22, "dependency"), ("modul/pom.xml", 29, "plugin")])
        self.assertEqual(treffer[0]["text"], "<version>1.2.3</version>")

    def test_nur_hinzugefuegte_zeilen_zaehlen(self):
        diff = (
            "diff --git a/modul/pom.xml b/modul/pom.xml\n--- a/modul/pom.xml\n+++ b/modul/pom.xml\n"
            "@@ -21,3 +21,3 @@\n"
            "       <artifactId>encoder</artifactId>\n"
            "-      <version>1.2.2</version>\n"
            "+      <version>1.2.3</version>\n"
            "     </dependency>\n"
        )
        treffer = dl.pom_versionen_finden(diff, self.repo)
        self.assertEqual([(t["zeile"], t["element"]) for t in treffer], [(22, "dependency")])

    def test_andere_xml_dateien_werden_ignoriert(self):
        diff = datei_diff("modul/other.xml", ["<dependency>", "<version>1.0.0</version>", "</dependency>"])
        self.assertEqual(dl.pom_versionen_finden(diff, self.repo), [])


class Aufruf(unittest.TestCase):
    def test_liest_diff_von_stdin_und_gibt_beide_teile_aus(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "pom.xml").write_text(POM)
            diff = datei_diff("A.java", [f'x("{XSS}");']) + datei_diff("B.java", [f'y("{XSS}");']) + \
                datei_diff("pom.xml", POM.rstrip("\n").split("\n"))
            erg = subprocess.run([sys.executable, str(SKRIPT), "--repo", tmp],
                                 input=diff, capture_output=True, text=True)
        self.assertEqual(erg.returncode, 0, erg.stderr)
        self.assertIn(XSS, erg.stdout)
        self.assertIn("A.java:1", erg.stdout)
        self.assertIn("B.java:1", erg.stdout)
        self.assertIn("pom.xml:22", erg.stdout)

    def test_ohne_treffer_eine_klare_zeile(self):
        erg = subprocess.run([sys.executable, str(SKRIPT)], input=datei_diff("A.java", ["x();"]),
                             capture_output=True, text=True)
        self.assertEqual(erg.returncode, 0, erg.stderr)
        self.assertIn("Keine doppelten Literale", erg.stdout)
        self.assertIn("Keine literalen Versionen", erg.stdout)


if __name__ == "__main__":
    unittest.main()
