# Lessons on model choice

## Saving

Save with `memory_lesson_save` in project `global`, tags: the task type and the project name. One line, starting with a task type from the table in `SKILL.md`:

`<task type>: <short description> | <model> + <effort> | <result> | <what decided>`

Example: `Live-System-Analyse: nftables Produktivserver | Sonnet + default | korrekt, nur Rollback fehlerhaft | Aussperr-Risiko`.

If no task type fits, use the closest and say in the report to the user that the table may need a new one.

## Searching older lessons

Matches are in the "Lessons" part of the `am-search` output. Older lessons do not start with a task type, search for these words instead:

| Task type | Search words |
|---|---|
| `Recherche` | Fakten-Recherche, Bestandsaufnahme |
| `Analyse` | Inhaltsvergleich |
| `Live-System-Analyse` | Firewall |
| `Klassifizieren` | Tickets |
| `Mechanisch` | toten Code |
| `Refactor` | God-Funktion |
| `Fix` | Fehlerbehebung, Review fixer |
| `Umsetzung` | Schnittstellenumbau, merge way, Parallel |
