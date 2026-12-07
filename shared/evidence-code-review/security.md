# Sicherheitsprüfung

Auslöser: Der Diff berührt Anmeldung, Security-Konfiguration, Upload, Dateiauslieferung oder Header. Jeden Punkt abarbeiten, Treffer sind Kandidaten für die Verifikation.

- **Rechte je Endpunkt.** Alle Mappings aufzählen (Methode, Pfad). Für jedes die wirksame Regel aus Klasse, Methode und Filterkette bestimmen, nicht nur die Annotation lesen.
- **fail-open in Filtern.** Lässt ein else- oder Fehlerzweig die Anfrage durch?
- **Session-Ablauf und Widerruf.** Back-Channel-Logout, Höchstdauer der Session.
- **Cookie-Flags.** Secure, HttpOnly, SameSite. Bei Proxy `forward-headers` prüfen und ob ein Proxy `X-Forwarded-Proto` überschreibt.
- **Sicherheitsheader.** CSP (Content Security Policy), HSTS (HTTP Strict Transport Security), X-Frame-Options, auch am Proxy für die SPA (Single Page Application).
- **Upload.** Typ-Whitelist am Inhalt, nicht am mitgeschickten Content-Type. Dateiname im Pfad: `normalize` und `startsWith` gegen das Zielverzeichnis.
- **Auslieferung.** `inline` gegenüber `attachment`. Wird text/html ausgeliefert oder werden Fehlertexte als HTML ausgegeben?

## Tests

Bei Security-Diffs prüfen:

- Nutzen die Tests die echte Filterkette und nicht eine eigene Testkonfiguration?
- Laufen Rollen über den produktiven Mapper?
- Wird CSRF (Cross-Site Request Forgery) so getestet, wie der Client es schickt (Header, Multipart)?
- Sind anonyme schreibende Aufrufe getestet (401 gegenüber 403)?
- Deckt ein Konventionstest (etwa ArchUnit) alle Mapping-Arten ab (`@RequestMapping`, `@Controller`, nicht nur `@GetMapping` usw.) und hat er eine Selbstprüfung mit absichtlich falschem Beispiel?
