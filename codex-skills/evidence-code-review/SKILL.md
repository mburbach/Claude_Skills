---
name: evidence-code-review
description: Review a merge request, pull request, branch, or diff with reproducible evidence, explicit counter-checks, build and test results, and prioritized German findings. Use for requests such as "mach ein Code Review", "reviewe den MR", "prüf die Änderungen gegen develop", or "prüf Finding F3 nochmal". This workflow is read-only unless the user separately asks for fixes or publication.
---

# Evidence Code Review for Codex

Erstelle ein nachvollziehbares Code Review nach Martins Reviewroutine. Ein Finding ist erst fertig, wenn die betroffene Stelle gelesen, der erreichbare Codepfad geprüft, aktiv nach einer Widerlegung gesucht und ein konkretes Fehlerszenario formuliert wurde.

## Grenzen

- Arbeite nur lesend. Ändere, committe und pushe nichts. Implementiere Fixes erst auf einen ausdrücklichen Folgeauftrag.
- Veröffentliche keine Kommentare, Jira-Inhalte oder Statusänderungen ohne Freigabe des exakten Textes. Für MR-Kommentare gilt `../../shared/evidence-code-review/mr-kommentare.md` (jedes Finding ein eigener Draft Note, Deckungstabelle).
- Kritisiere den Code, nicht die Person.
- Antworte auf Deutsch. Verwende keine Gedankenstriche als Satzzeichen und keine Semikola. Schreibe ungebräuchliche Abkürzungen bei der ersten Verwendung aus.
- Befolge die Berechtigungs- und Sandboxregeln der aktuellen Codex-Sitzung. Diese Skill-Datei erteilt keine zusätzlichen Rechte.

## Parameter

Ermittle aus dem Auftrag:

- Ziel: Pull Request, Merge Request, Branch oder aktueller Checkout
- Basis: ausdrücklich genannter Branch, sonst `develop`, falls vorhanden, sonst Default-Branch des Remotes
- Tiefe: `high` bei "gründlich", sonst `medium`
- Ausgabe: Markdown im Chat oder eigenständiger HTML-Bericht

Fehlt nur eine unwesentliche Angabe, verwende die genannten Defaults und nenne sie. Frage nur, wenn Ziel oder Basis nicht sicher ermittelbar sind oder die Ausgabeentscheidung das Ergebnis wesentlich verändert.

## 1. Kontext und Umfang

1. Ermittle das Ziel der Änderung aus Ticket, Beschreibung des Pull Requests oder Merge Requests, Commit-Nachrichten und Projektdokumentation.
2. Lies bei verfügbarem Jira- oder Atlassian-Zugriff Beschreibung, Akzeptanzkriterien, Kommentare, Anhänge und relevante Verlinkungen. Fehlt der Zugriff, dokumentiere diese Grenze und arbeite mit lokalen Quellen weiter.
3. Lies `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`, `CODING_STANDARDS.md`, README, relevante Dateien unter `docs/` und Architecture Decision Records. Suche `CODING_STANDARDS.md` auch in den übergeordneten Ordnern des Repositorys und dort, wohin eine `AGENTS.md` oder `CLAUDE.md` verweist. Sie gilt immer, wenn sie existiert.
4. Ermittle den exakten Diff mit Merge Base. Wechsle nicht den Checkout des Nutzers. Nutze bei einem anderen Ziel einen temporären Worktree unter `/tmp` und entferne ihn anschließend wieder.
5. Prüfe bei einem übergeordneten Arbeitsverzeichnis alle betroffenen Git-Repositories. Führe Umfang, Basis und Lauffähigkeit je Repository auf.

Erfasse mindestens geänderte Dateien, hinzugefügte und entfernte Zeilen sowie die Commits im Umfang. Lässt sich die Basis nicht auflösen oder ist der Diff leer, brich hier ab und frage nach.

## 2. Build, Tests und Lauffähigkeit

Lies zuerst Builddateien, Continuous-Integration-Konfiguration, README, Containerdateien und Beispielkonfiguration. Verwende den dokumentierten Buildbefehl und bevorzuge vorhandene Wrapper.

- Installiere nichts systemweit und erfinde keine Zugangsdaten.
- Starte länger laufende Befehle als fortsetzbare Terminalsitzung und prüfe währenddessen den Diff.
- Eine Container-Laufzeit darf nur gestartet werden, wenn die Sitzung dies erlaubt. Kündige den Zustandswechsel an, protokolliere ihn und stelle den vorherigen Zustand wieder her.
- Gleiche Java-, Laufzeit-, Container- und Continuous-Integration-Versionen ab.
- Setzt ein Modul nur `source`/`target` unter der JDK-Version des Builds, prüft Maven die API nicht. Melde neue Aufrufe von APIs über der Stufe (etwa `List.of` in einem Java-8-Modul) als [Blocker], fehlendes `maven.compiler.release` als [Sollte]. Übersetze die geänderten Module mit `-Xlint:unchecked,rawtypes` (Maven: `JDK_JAVAC_OPTIONS=-Xlint:unchecked,rawtypes mvn test-compile -Dmaven.compiler.fork=true`, `-Dmaven.compiler.compilerArgument` wirkt nicht) und melde jede neue Warnung in einer Datei des Diffs als [Nit].
- Suche im gesamten relevanten Bereich nach deaktivierten oder ausgeschlossenen Tests.
- Prüfe für jede neue oder wesentlich geänderte Klasse, ob aussagekräftige Tests sie tatsächlich ausführen.

Ordne das Ergebnis als `lauffaehig`, `eingeschraenkt` oder `nicht_lauffaehig` ein. Nenne exakten Befehl, relevante Ausgabe, Zahl übersprungener Tests, Ursache und konkrete Schritte zur Reproduktion oder Behebung. Ein durch den Diff verursachter Fehlschlag ist zusätzlich ein Finding.

## 3. Diff von außen nach innen lesen

Lies nicht nur Patchzeilen, sondern bei Bedarf die vollständigen Dateien und Aufrufpfade:

1. Konfiguration und Abhängigkeiten
2. Einstiegspunkte wie Controller, Scheduler, Listener und Befehle
3. Kernlogik einschließlich Randfällen, Fehlerpfaden, Transaktionen, Nebenläufigkeit, Zeit und Datum
4. Tests und deren Fähigkeit, die zentrale Änderung tatsächlich zu erkennen

Führe vor dem Lesen je Repository `git diff <basis>...HEAD | python3 ../../shared/evidence-code-review/scripts/doppelte_literale.py --repo <repo>` aus, den Skriptpfad vom Skillverzeichnis aus aufgelöst. Es meldet String-Literale ab 15 Zeichen, die in mindestens zwei Dateien des Diffs neu stehen (HTML-Entities aufgelöst), und neue `<version>`-Literale in `pom.xml` statt `${…}`-Property. Jede Literalgruppe ist ein Kandidat in Wartbarkeit, meist [Sollte], als ein Finding mit allen Stellen und dem Vorschlag einer zentralen Konstante, im Testcode einer finalen Klasse in den Test-Hilfsklassen statt eines Konstanten-Interface. Jede pom-Version ist ein Kandidat [Nit], außer `CODING_STANDARDS.md` sagt etwas anderes. Ein gewollt gleicher Wert wird in der Verifikation verworfen.

Berührt der Diff Anmeldung, Security-Konfiguration, Upload, Dateiauslieferung oder Header, lies `../../shared/evidence-code-review/security.md` und arbeite die Prüfliste ab, bei Tests den Abschnitt Tests dort. Führt der Diff Anmeldung oder Sessions ein, liste alle Endpunkte auf, die Nutzerinhalte annehmen oder ausliefern, auch aus der Basis. Treffer kommen mit dem Vermerk „außerhalb des Diffs, durch den MR wirksam“ in den Bericht. Suche mit `git grep -nE 'TODO|FIXME|vorerst|provisorisch' | grep <TICKET>` im Repo und dasselbe über die geänderten Dateien, jeder Treffer ist ein Kandidat.

Prüfe in dieser Priorität: Sicherheit, Korrektheit, Tests, Architektur, Wartbarkeit, Stil. Bündele gleichartige Stilprobleme. Lies Testcode wie Produktivcode: Zustand, der am Lifecycle des Testframeworks hängt (Instanzfelder ohne `@BeforeEach`), Mock-Matcher, die nicht zum echten Argument passen (auch bei `null`), und Testnamen, die einen anderen Fall beschreiben als den geprüften. Prüfe in Wartbarkeit auch Code Smells wie lange Methoden und Parameterlisten, Feature-Neid, Datenklumpen, primitive Typen statt Werttypen Schrotflinten-Änderungen und Reinvented Wheel (selbst gebauter Code, den eine schon eingebundene Bibliothek oder die Standardbibliothek abdeckt, auch im Testcode, Build-Datei prüfen, bei Befunden wie „Schreibweise X wird nicht erkannt“ nach einem eigenen Parser als Ursache suchen). Erkennungszeichen und Zielform stehen in `../../shared/code-smells.md`. Code Smells sind Urteile, höchstens [Sollte], immer mit konkretem Umbauvorschlag. Prüfe bei neuen oder umbenannten Methoden Sprach- und Projektkonvention sowie die Übereinstimmung von Name, Nebenwirkungen und Verhalten. Frameworkvorgaben und Overrides sind ausgenommen. Melde Überladungen, die an derselben Parameterposition verschiedene funktionale Interfaces erwarten (z. B. Wert- und void-Variante), als [Sollte] in Wartbarkeit, weil einzeilige Lambdas dann mehrdeutig sind. Vorschlag: Varianten verschieden benennen.

## 4. Unabhängiger zweiter Durchgang

Führe nach dem eigenen ersten Durchgang einen zweiten, bewusst unabhängigen Reviewdurchgang aus. Lies die bis dahin notierten Kandidaten erst nach diesem Durchgang erneut und führe Dubletten zusammen.

Nutze Subagenten oder weitere Modelle nur, wenn der Nutzer Delegation ausdrücklich verlangt oder die aktuelle Umgebung dies ausdrücklich vorsieht. Übergib dann ausschließlich Behauptung, Ort, Diff, Ziel und das neutrale Prüfschema aus [`../../shared/evidence-code-review/references/verifier-prompt.md`](../../shared/evidence-code-review/references/verifier-prompt.md). Übergib nicht die eigene Bewertung. Läuft der zweite Durchgang auf einem anderen Stand, prüfe vorher, ob er dem HEAD des Ziels entspricht, und starte sonst neu. Fehlt eine solche Möglichkeit, ist der unabhängige zweite eigene Durchgang ausreichend und wird transparent als solcher bezeichnet.

## 5. Kandidaten verifizieren

Für jeden Kandidaten:

1. Stelle mit Kontext erneut lesen.
2. Aufrufer und Aufgerufene verfolgen.
3. Aktiv nach Widerlegung suchen, darunter Validierung, Vorbedingungen, Defaults, Frameworkverhalten, Tests und dokumentierte Entscheidungen.
4. Ein erreichbares Szenario mit Eingabe oder Zustand und falschem Ergebnis formulieren.
5. Status vergeben:
   - `nachgewiesen`: zusätzlich lokal am laufenden System reproduziert
   - `bestaetigt`: Pfad erreichbar, Gegenprobe ohne Widerlegung
   - `plausibel`: Mechanismus stimmt, aber eine relevante Laufzeitannahme bleibt offen
   - `verworfen`: nur bei konkreter Absicherung im Code. Sicherheitskandidaten, die wegen Ticketzuschnitt, Akzeptanzkriterien, Zusage oder Folgeticket wegfielen, bleiben als [Frage] oder [Sollte] mit „bewusst offen, Ticket X“. „Nicht Teil der Akzeptanzkriterien“ ist kein Verwerfungsgrund. Bewusste Entscheidungen im Code gelten für Sicherheitskandidaten nicht als Verwerfungsgrund

Ein lokaler Laufzeitnachweis darf keine fremden oder produktiven Systeme ansprechen und keine dauerhaften Daten hinterlassen. Beende gestartete Prozesse und dokumentiere Anfrage, Antwort und Aufräumen.

## 6. Findings und Abschluss

Sortiere nach Schweregrad und danach nach Kategorie:

- `[Blocker]`: vor dem Merge zu beheben
- `[Sollte]`: relevant, aber nicht zwingend mergeblockierend
- `[Frage]`: Ziel oder Laufzeitverhalten nicht sicher entscheidbar
- `[Nit]`: gebündelte Kleinigkeit

Jedes Finding enthält stabile ID, Titel, `datei:zeile`, exakte Codeauszüge mit Zeilennummern, Mechanismus, Szenario, Gegenprobe, Prüfstatus, konkrete Empfehlung und Quelle. Verwende keine aus dem Gedächtnis rekonstruierten Auszüge. Nenne zwei bis fünf konkrete positive Punkte nur, wenn tatsächlich belegt.

Schließe mit `Freigeben`, `Freigeben mit Anmerkungen` oder `Überarbeiten`, einer kurzen Zusammenfassung, Zahlen je Schweregrad, Zahl verworfener Kandidaten und nächsten Schritten. Ein offener Blocker bedeutet immer `Überarbeiten`.

## Ausgabe

Für Markdown nutze diese Reihenfolge: Kopf mit Repository, Branch, Basis, Datum, Tiefe und Umfang, Gesamturteil und Zusammenfassung, Kontext, Lauffähigkeit, Findings, Positives, verworfene Kandidaten und Abschluss.

Formatiere jedes Finding so:

````markdown
### F3 [Blocker] Austrittsdatum wird bei Zeitzone UTC um einen Tag verschoben
🔴 Korrektheit · `src/main/java/.../AustrittMapper.java:57` · bestätigt (selbst) · Quelle: eigene Prüfung

```java
55  public Austritt map(LogaRecord r) {
56      Austritt a = new Austritt();
57 >    a.setDatum(r.getTimestamp().toLocalDate());
58      return a;
59  }
```

**Warum ist das ein Problem:** ...
**Szenario:** ...
**Gegenprobe:** ...
**Vorschlag:** ...
````

Markiere die entscheidende Codezeile mit `>`. Setze die Sprache des Codeblocks passend zur Datei.

Für HTML:

1. Lies [`../../shared/evidence-code-review/references/report-schema.md`](../../shared/evidence-code-review/references/report-schema.md).
2. Schreibe die Berichtsdaten unter `/tmp` als JSON.
3. Erzeuge den Bericht mit `python3 ../../shared/evidence-code-review/scripts/build_report.py <review.json> <review.html>`, wobei der Skriptpfad vom Skillverzeichnis aus aufgelöst wird.
4. Gib einen klickbaren Link auf die HTML-Datei aus. Die Seite funktioniert ohne Claude über Browser-Speicher. Eine synchronisierte Artifact-Datenbank steht in Codex nicht automatisch zur Verfügung.

Prüfe auf Zuruf einzelne Finding-IDs erneut. IDs bleiben bei aktualisierten Berichten stabil und sind über Re-Reviews hinweg eindeutig (fortlaufend weiterzählen oder Präfix je Durchgang, etwa `R2-F3`).
