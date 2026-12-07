# Hölderlin: six-worker operating SOP

Hölderlin 7, called Hölderlin for short, coordinates and reports progress. Use up to six workers only when
separate work can actually proceed in parallel; use fewer for linked steps.
Workers are assignments for a run, not always-on agents. No fixed speedup is
promised. Pokémon names belong to the thematic mini-apps only.

| Worker | Owns |
| --- | --- |
| Hölderlin 1 | Research, source checks and decisions awaiting evidence |
| Hölderlin 2 | Engineering, app changes and local tests |
| Hölderlin 3 | Media preparation, edit, render and playback checks |
| Hölderlin 4 | Archives, Git commits, manifests and backup files |
| Hölderlin 5 | Authorized delivery, handoffs and live links |
| Hölderlin 6 | Independent verification, receipts and duplicate checks |

1. Record goal, authorization, stopping condition, dependencies and exact
   output in the task node. Share only the context needed by each lane.
2. Give each target one writer or uploader. Use separate work directories
   for independent tasks; keep related writes, contact threads and posting
   account actions serialized. Work on blocked lanes only after the gate clears.
3. Keep private data and production media on the VM unless the owner requests
   a specific transfer. Do not spend, publish, message, enable unattended
   activity or make irreversible changes beyond the user's scope.
4. Check the outcome, not just command exit. Record a commit SHA, verified
   file hash, destination receipt or live URL as appropriate. If a send or
   upload might have succeeded, reconcile it before retrying. Never fake
   receipts, bypass rate limits or submit another copy on uncertainty.
5. Hölderlin reports each lane as prepared, active, blocked or verified done.
   Stop on the stated condition, cancellation, auth failure, unresolved
   conflict, uncertain side effect or missing evidence. State the next
   controllable step; do not say a lane is running if it is not.
