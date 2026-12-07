# Hölderlin

A private, local Git graph. Each prompt or task is a separate Git subtree: its
own `body.txt` and `node.json` under `trees/<app>/<node>/`. The central
`index.json` lists all apps and nodes and resolves explicit links in both
directions. Each app also provides links by theme. No service, auto-sync,
telemetry, or publishing. Python 3.10+ and Git suffice; Ollama is optional.

| App | Theme |
| --- | --- |
| Espeon | Creative work and publishing |
| Eevee | Family and home |
| Porygon | Tools, archives and infrastructure |
| Noctowl | Research and reading |
| Ditto | General and uncategorized |

## Open, add and play

```sh
python3 holderlin.py render                  # then open dashboard.html in a local browser
python3 holderlin.py add task --text 'Review the next Grace cut' --app espeon
python3 holderlin.py add prompt --file prompt.txt --link EXISTING_NODE_ID
python3 holderlin.py link SOURCE_NODE_ID TARGET_NODE_ID
python3 holderlin.py check
python3 holderlin.py play espeon             # preview only; no network
python3 holderlin.py play NODE_ID --run --model qwen2.5:7b-instruct
```

`play` accepts a node or app. By default it prints the exact request JSON.
`--run` sends it only to a loopback Ollama server (default port 11434), with
proxies and redirects disabled. It gives the model up to 12,000 characters of
the node and small excerpts from up to five neighbors. Model output is plain
text. It is never passed to a shell or applied to the graph. The dashboard is
offline; it contains the node text, so keep it private.

IDs use kind, exact content and source identity; rerunning the same import is
deduplicated. Source distinguishes identical messages at different timestamps.
Explicit links are additive. Thematic assignment uses local keywords or
`--app`; it doesn't call a model. The same text can be used for a separate task
by using a distinct `--source`. Use `check` before committing and stage only
reviewed files:

```sh
git add -- trees index.json
git commit -m 'Add reviewed prompt and task nodes'
python3 holderlin.py tree-id NODE_ID
```

`tree-id` returns the immutable Git tree ID for a node at HEAD; use
`git ls-tree TREE_ID` to inspect it. There are no submodules or remotes.

## Connect the private chat archive

Use the sanitized archive JSONL with `at`, `speaker`, and `text` fields.
The archive remains a separate repository. This app ships only with three
non-sensitive sample nodes; the following commands do not run automatically:

```sh
python3 holderlin.py import /path/to/chat.jsonl --dry-run
python3 holderlin.py import /path/to/chat.jsonl --sanitized
```

Review the archive's sanitization **before** importing. The flag acknowledges
that check; it is not a secret scanner. Import accepts owner/user rows by
default. Add `--include-replies` if desired. No automatic watcher captures
future prompts: use `add` for new prompts/tasks or explicitly re-import a later
sanitized archive. Never add credentials, raw history, or private material
you do not intend to retain in Git; deleting a working file does not erase
commit history. Keep generated dashboards and bundles local.

Run tests: `python3 -m unittest discover -s tests -v`.
