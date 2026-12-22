# Context readiness — notes

By Aventure Cloud.

- An agent is only as trustworthy as the context it reads. Readiness is
  therefore scored per source, per dimension, before any model sees data.
- Three classic failure modes: **stale** (true once, not now),
  **siloed** (no shared key to join on), **conflicting** (two systems,
  two answers). Each needs a different fix, so each is flagged by name.
- Weakest-link scoring mirrors operations: one conflicting source
  poisons answers even when four others are perfect. Averages hide this.
- Readiness is a gate, not a dashboard: NOT_READY should block agent
  grounding on that source until a steward clears the named flag.
