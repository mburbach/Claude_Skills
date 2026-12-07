# MR-Kommentare

Gilt erst nach Freigabe des genauen Textes. Für GitHub-PRs gelten dieselben Regeln, die Mechanik unten ist nur für GitLab beschrieben.

## Regeln

- Jedes Finding wird ein eigener Kommentar, auch Nits. Mehrere Findings nie bündeln. Ein gebündeltes Stil-[Nit] mit mehreren Fundstellen ist ein Finding, also ein Kommentar.
- Immer als Draft Note anlegen, der User schickt selbst ab.
- Folgetickets formuliert der Kommentar als optionalen Vorschlag an den Maintainer. Der Reviewer legt sie nicht selbst an.
- Vor dem Anlegen eine Deckungstabelle: jede Finding-ID aus allen Quellen (Vorreview, eigene Prüfung, Zweitprüfung, Nits) gegen den Kommentar, der sie abdeckt. Bewusst ausgelassene Findings mit Grund.
- Vor dem Anlegen prüfen, ob `new_line` eine hinzugefügte Zeile im MR-Diff ist. Sonst eine nahe hinzugefügte Zeile nehmen und die Zielzeile im Text nennen, oder einen allgemeinen Kommentar.
- Nach dem Anlegen die Draft Notes per GET auf denselben `draft_notes`-Pfad abrufen und Anzahl und Positionen prüfen.

## Mechanik (GitLab)

`glab` und `glab api` immer mit Arbeitsverzeichnis im Git-Repo des MR starten. Außerhalb des Repos nimmt glab gitlab.com statt des eigenen GitLab-Servers und alle Aufrufe enden mit 401.

`base_sha`, `start_sha`, `head_sha` stehen in `diff_refs`: `glab api projects/<pfad-url-kodiert>/merge_requests/<iid>`.

```bash
glab api -X POST projects/<pfad-url-kodiert>/merge_requests/<iid>/draft_notes --input - <<'JSON'
{
  "note": "Kommentartext",
  "position": {
    "base_sha": "<base_sha>",
    "start_sha": "<start_sha>",
    "head_sha": "<head_sha>",
    "position_type": "text",
    "old_path": "src/Datei.java",
    "new_path": "src/Datei.java",
    "new_line": 42
  }
}
JSON
```

Gelöschte Zeilen über `old_line` statt `new_line`.

Warnung: `--raw-field 'position[new_line]=..'` legt still einen allgemeinen Kommentar ohne Position an. Immer JSON über `--input -`.
