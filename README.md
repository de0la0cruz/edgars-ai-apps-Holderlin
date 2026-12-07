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

## VM gallery and Mac mirrors

The cloud VM is the working home. Keep original video, audio, scripts, planning
and production assets outside the Git repository on the VM. The tracked
`gallery.json` contains a seed inventory with asset IDs and verified checksums
where the actual file is present. `gallery-local.json` is a private, ignored
VM file that maps those IDs to real VM paths; it is not part of the bundle or
Mac mirror. Neither gallery manifest nor dashboard embeds video.

```sh
python3 gallery.py list
python3 gallery.py verify-local grace-01-video
python3 gallery.py stage grace-01-video --directory /private/local/transfer/folder
```

The staging command copies exactly one verified asset, refuses overwrite, and
writes a checksum receipt. That receipt does **not** prove any Photos import.
Transfer the chosen file using a private authorized file-transfer route, verify
its SHA-256 and bytes on the receiving Mac, and import with Photos → File →
Import. Confirm the imported video opens and the intended album contains it
before recording an import receipt. Preserve the original VM file. For
assets stored elsewhere, first retrieve the exact approved cut; do not
substitute an older or similar edit.

To mirror the **app only**, first review Git status and commit only intended
app/index files. Generate a new dated bundle on the VM and verify it:

```sh
git bundle create Holderlin-app-YYYYMMDD.bundle main HEAD
git bundle verify Holderlin-app-YYYYMMDD.bundle
```

Transfer that file privately to **Studio first**, then Mini and Air.
On each connected Mac, choose a private local project directory. For a first
mirror:

```sh
git clone --branch main Holderlin-app-YYYYMMDD.bundle Holderlin
cd Holderlin
git remote remove origin  # optional: avoid a stale transfer-file remote
python3 holderlin.py check
python3 gallery.py check
git rev-parse HEAD
```

For updates, preserve local work. Check that the working tree is clean, then:

```sh
git fetch /path/to/Holderlin-app-YYYYMMDD.bundle main
git merge --ff-only FETCH_HEAD
python3 holderlin.py check
git rev-parse HEAD
```

Compare that SHA to the VM main SHA on every host. If the mirror diverged,
stop rather than reset/force. Copy only a clean app bundle built **before**
importing any sensitive history (or intentionally keep approved private
history in a separate local repository). No public Git remote is needed.

See [TEAM-SOP.md](TEAM-SOP.md) for the six-worker operating procedure.

## Operations snapshot

```sh
python3 crew_dashboard.py operations.html
```

Open `operations.html` to see the seven lane assignments, status filters,
and next steps. `crew.json` is a manually verified snapshot, not worker
telemetry. Update the timestamp and corresponding facts together.
The names Hölderlin 1–6 are worker roles, Hölderlin 7 is the coordinator,
and Pokémon names apply only to the mini-apps.

See [EVENT-LOG.md](EVENT-LOG.md) for the private local hash-chained event journal and the optional Cosmos design.
