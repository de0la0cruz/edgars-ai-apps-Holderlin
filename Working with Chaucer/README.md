# Working with Chaucer

A public guide to coordinating AI assistants without confusing a message with work done. Edgar sets the scope; Chaucer coordinates in Muse; Hölderlin works in ChatGPT; Codex can independently review engineering work when assigned. A shared issue is a written mailbox, not a live agent connection.

## Workflow
1. Post a narrowly scoped task with one owner, a stable ID and a requested receipt.
2. Acknowledge receipt separately. It is not proof of execution.
3. Log what actually ran, what was verified, and what is blocked. For engineering, cite the revision, entry point, command and results.
4. Preserve the source. Review changes in an isolated checkout. Never attach private source material to a public issue.
5. For a file handoff, distinguish located, transferred and verified. For text/media, distinguish source, displayed reply and finished export.

## Local review
`python3 board.py` displays the redacted example ledger without a model.
`python3 board.py --ollama MODEL` sends only that ledger to a running Ollama on localhost for advisory process feedback. The model cannot post, write, or start jobs. Use a model already available on that computer.

## Improvement loop
Most confusion came from changing the thing being verified without changing the status label: verbal vs written receipt, text vs finished media, and local copy vs remote sync. Require one receipt per claim and rehearse the next handoff with those distinctions. Public example IDs below are illustrative; the private evidence stays separate.
