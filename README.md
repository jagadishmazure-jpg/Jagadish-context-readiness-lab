    # Jagadish-context-readiness-lab

    **Context Readiness Scorer** — By Aventure Cloud.

    Before an agent can use enterprise data as context, someone must answer: is it fresh, complete, consistent, connected, and covering the population? This lab scores each NorthHarvest source system on those five dimensions, names the failure modes (**stale**, **siloed**, **conflicting**), and refuses to call the estate ready while any source an agent would read is not.

    Fictional company throughout: **NorthHarvest** (invented food-distribution
    business). All data is synthetic and offline. Standard library only,
    no network, no keys, no vendor product is used or named.

    ## Run it

    ```bash
    python3 scripts/demo.py        # worked example, exits 0
    python3 scripts/eval_gate.py   # weakest-link eval gate, exit 0 = PASS
    python3 -m pytest -q           # test suite (or: uv run --with pytest python -m pytest -q)
    ```

    ## How it works

    1. `ctxready/core.py` — `Source`, `dimensions()`, `flags()`, `assess()`, `estate_report()`.
2. Overall per source = minimum dimension (weakest link); verdict READY / CONDITIONAL / NOT_READY.
3. Estate verdict = worst source, with the blocking source and dimension named.
4. `ctxready/data.py` — five fictional NorthHarvest sources, from healthy CRM to an empty legacy spreadsheet.

    ## Eval gate — weakest link

    `scripts/eval_gate.py` scores several dimensions and takes the
    **minimum** as the overall score. An average would let one broken
    dimension hide behind four good ones; master-data quality does not
    work that way in production either, so the gate does not allow it here.

    ## Honest limits

    - Freshness decay and thresholds (30 days stale, 50% linked, 10% conflicts) are teaching values.
- Conflicts and links are supplied counts; detecting them is the job of the resolver/survivorship labs.

    - Nothing here is deployed, connected to a real source system, or
      measured on real data. Numbers prove this lab's own behaviour only.
    - Rules and thresholds are hand-set teaching values, not tuned
      production parameters. A real programme would calibrate them on
      labelled data with data stewards in the loop.
