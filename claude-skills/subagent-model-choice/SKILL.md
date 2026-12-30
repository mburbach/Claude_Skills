---
name: subagent-model-choice
description: Work as orchestrator and choose the model (Haiku, Sonnet, Opus, Fable only after asking the user) and effort for every subagent. Use this as the first step of every coding, fix, research or data task (such as sorting tickets), before changing code, files or data yourself. Also use it before any Agent call with a model choice, when splitting work across subagents, delegating analysis of servers or infrastructure, starting multi-step work yourself (refactoring, cleanup, many similar edits), or defaulting to Sonnet or Opus "to be safe", and for requests like "verteil das auf Subagents", "nimm Haiku dafür", "welches Modell soll das machen", "du bist Orchestrator" or a prompt file that assigns you the orchestrator role.
---

# Subagent Model Choice

Pick the model by the quality of the brief and the cost of checking the result, not by the kind of task. Ask "can Haiku do this with my brief, and will I notice if it fails?", not "can Haiku do this alone?".

Read only when needed: `parallel.md` (before starting two or more agents at once), `pipeline.md` (coding task split across several subagents), `boundaries.md` (live systems, MCP services, read-only work), `fable.md` (before suggesting Fable), `cache.md` (waits over 5 minutes or a large orchestrator context), `lessons.md` (before saving a lesson, or when the lesson search finds nothing).

## Orchestrator as default

The main agent reads and cuts the task, writes the briefs and, where useful, the red tests, checks every result and talks to the user. Implementation, fixes, refactors and mechanical changes go to subagents.

- **Do it yourself:** about one to ten lines in one place, where the brief would have to contain the code anyway. Also reading pre-work, when a few commands are cheaper than the brief and narrow the task.
- **Delegate:** once red tests exist, even for 20 to 30 lines of logic, the tests are most of the brief. For logic without tests, write the red tests first. A precise list, for example from a linter, is an ideal Haiku brief. Before making more than a few edits yourself, stop and check whether the rest should be delegated.
- **Keep for yourself:** changes to production systems and writing back to live data. Subagents analyse and propose, you apply after the user agrees (`boundaries.md`).

**Set `model` on every Agent call.** Without it the agent may inherit Opus. Forks (`/code-review`, `subagent_type: "fork"`) always run on the main agent's model, so run `/code-review` at review level `medium` unless the user asks for more. Long implementation work stays off Opus, with `Gestaltung mit Augenurteil` as the only exception.

**Keep the own context small.** It is paid again on every turn. It is the largest cost of a session, unless many long Opus subagents run, then they are.

- Large reading, searching and log digging goes to `Explore` or Haiku with a short report.
- Check results by test result, build output and `git diff --stat`, and read only the hunks that matter.
- When a story or task is done, save the state (memory, lessons) and suggest `/clear` before the next one.

## Choose the model

1. Find the task type in the table and search for lessons: `am-search -p global "<task type>"`, then one or two short words from the task. A matching lesson outweighs the table.
2. Start with the model in the table and go up one level, at most to Opus, if one of these applies. The table already accounts for interacting files in `Umsetzung` and for the security risk in `Live-System-Analyse`, both stay on Sonnet:
   - The brief is not clear: the agent first has to find out *what* to do.
   - Several interacting files, side effects or module dependencies are needed at once.
   - A mistake could slip through the checks and be expensive (migrations, data changes, security, concurrency).
3. Trade-offs such as fetch strategy, caching, API design or architecture go to Opus, or you discuss them with the user.
4. If build, tests or a short diff check the result cheaply, try Haiku first. After two failures on the same piece, Sonnet.
5. **Opus needs a reason.** The first line of every Opus brief is `Opus because: <reason>`. Valid reasons are a table row that names Opus, a condition from step 2 that lifts a Sonnet row, a trade-off from step 3 or a matching lesson. Without one, use the model from the table.

| Task type | Model | Notes |
|---|---|---|
| `Recherche`: look up facts on the web or in code | Haiku | Fixed list of questions. Sonnet if it needs judgement |
| `Analyse`: compare or judge content | Sonnet | Example: is this diff already in the target branch in another form? |
| `Live-System-Analyse` | Sonnet | Read `boundaries.md` |
| `Klassifizieren` by given rules | Haiku | JSON proposal, one or two examples per class, class `unklar` instead of guessing, batches of 40 to 60. Check a sample per batch and every `unklar`. Sonnet if classes overlap a lot |
| `Green-Step`: make red tests pass | Haiku | Tests stay unchanged |
| `Tests schreiben` | Sonnet | |
| `Mechanisch`: renames, boilerplate, same fix in many places | Haiku | |
| `Refactor`: behavior unchanged | Haiku | Exact places and target shape named, otherwise Sonnet |
| `Fix`: cause known | Haiku or Sonnet | |
| `Umsetzung`: new feature or changed behavior | Sonnet | |
| `Gestaltung mit Augenurteil`: shape, material or light towards a target image | Opus | Only if the agent has to judge the look itself. With fixed dimensions and values it is `Umsetzung` |
| `Fehlersuche`: cause unclear | Opus | Fable after two failed attempts and asking the user |
| `Zweitmeinung` | Opus | Fable after asking the user |
| `Architektur` | not delegated, or Opus | Only well-bounded work such as an independent analysis |
| `Text schreiben`: docs, tickets, descriptions | Haiku | Facts are in the brief. Sonnet if code must be understood |

- **Haiku** writes working code that is often not clean. One collected refactor after the review catches that, not one per slice. Keep its context below 100,000 tokens, above that the price is five times as high.
- **Opus 5.6** tends to read more than a research task needs. Name the sources and when to stop.
- **Agent type:** `Explore` for read-only search in the codebase (reads excerpts, can not write files). `general-purpose` for web research, whole files, diffs, result files or changes. Both have Bash and all MCP tools.
- **Effort:** `low` for mechanical, self-checking briefs, `high` for a well-specified piece that needs more reasoning, otherwise leave it out.

## Writing a brief

**Every brief** contains:

- **One goal in one sentence** and its done criterion (tests that turn green, command that must pass, questions answered). Several goals, such as look and performance, become several briefs.
- **Exact files or systems** to read and to change, and what must not be touched (tests, public interfaces).
- **For code and tests:** libraries already in the project that fit, with their purpose ("jsoup: parse HTML and XML, escape"), and the absolute path of the project's `CODING_STANDARDS.md`, named as binding. It may live outside the repo, where a `CLAUDE.md` points.
- **Checks the agent runs itself:** typecheck, build, affected tests, linter, fixed before reporting. Name the slow ones that stay with you: full test suites, end-to-end runs, visual comparison, anything on a live system. For `Gestaltung mit Augenurteil` the agent compares its own images with the target, the final look stays with you.
- **Report format:** changed files, test result, assumptions, everything unclear, failed or not tested. No file contents or long logs, a result file for long results.
- **Current state when handing over mid-work:** name uncommitted changes. Add: keep them, do not commit, no git commands that change state (`checkout`, `stash`, `reset`).
- **Boundaries and abort conditions** (`boundaries.md` for live systems).

**For Haiku** add:

- **A reference example** from the codebase: "follow the structure of `XyzService`". Small models copy examples far better than they follow rules.
- **Style rules that can be checked:** method length, nesting depth, naming with one right and one wrong example, language of comments.
- **For research:** a source for every answer and the rule "write `unbelegt` instead of guessing".

**For Sonnet** add: make the smallest change that fully meets the goal, propose anything beyond it in the report.

## Check and finish

- Read the report and the relevant hunks, then run the slow checks, before passing a result on.
- **Corrections:** fix a few exact lines yourself. Send it back to the same agent via `SendMessage` when it misread a rule or repeats a mistake. Start a new agent only when the model should change or the old context went wrong.
- **Save a lesson** when a model choice was wrong in either direction, worked in a case that was not obvious, and after every Fable run (format in `lessons.md`).
