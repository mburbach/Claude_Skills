# Parallel agents

Read this before starting two or more agents at once.

- Start independent pieces in ONE message with several Agent calls.
- **Shared interface:** if parallel agents build against the same interface, fix it yourself first, with types and units. In practice an agent that knew the interface only from another agent's tests passed a duration object where seconds were expected.
- **Writing agents** in the same repo get their own worktree each (`isolation: "worktree"`), so edits, builds and tests do not collide. Merge the results yourself.
