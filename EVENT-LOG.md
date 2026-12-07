# Private local event log

The website is a manually maintained, timestamped snapshot. The VM has a
private journal for explicitly recorded stage changes; it is **not** a live
website feed, a message capture system, or a blockchain. A single writer
role uses the VM as the source of truth. The implementation serializes
cooperating local writers; do not write to the same log from multiple Macs,
a synced filesystem, or Git.

```sh
python3 eventlog.py record 2 verified  # only after confirming the work
python3 eventlog.py verify
python3 eventlog.py snapshot         # local safe status projection, not a Site update
python3 eventlog.py anchor > checkpoint.json  # local checkpoint only; no transaction
python3 eventlog.py verify-anchor checkpoint.json
```

A row accepts only a lane number and a fixed status. The journal adds
sequence, UTC time, a private random nonce, the previous hash and a SHA-256
digest of the canonical row. No captions, prompts, files, account IDs,
message IDs, audio, or transcript text enter the journal. No free-form notes
or file hash arguments are accepted. Repeating a lane's current state does
not add another row. Corruption blocks new writes. A verified old checkpoint
detects tampering or truncation that changes its prefix, but a controller
able to rewrite the journal *and* every checkpoint can forge a replacement.
The journal is not signed and is not an independent receipt for the action
recorded. Keep verified checkpoints in separate owner-controlled storage.

Keep written chat and call transcripts, even when redacted, in a separate
private archive. Do not paste them into a ledger, blockchain memo, transaction,
Site, or app mirror. A redacted transcript is still personal information.

## Optional private Cosmos / CometBFT path (design only)

A future, separately authorized **private** application chain could accept
an anchor transaction containing only the schema version, local sequence
height, and the journal's head digest. Those are the only fields produced
by the local anchor command. Do not put the event rows, nonce, timestamp,
contacts or transcript-derived digests in the network payload. Standard
transaction fields such as signer and chain metadata may still be exposed
to network participants. Even the height reveals the event count.

For a Cosmos SDK application, define a restricted anchor message and a
query for the accepted commitment; use the application to validate the
signer, enforce monotonic height, and reject conflicting hashes at the same
height. Use the chosen private chain's authenticated transaction path and
verify final inclusion using its actual chain ID, transaction result,
committed height, and returned commitment. Then compare that commitment
with a local `verify-anchor` run. Store the actual receipt locally without
recording keys. A single local file (or a single-validator test chain) does
not establish multi-operator Byzantine fault tolerance.

References: [Cosmos SDK documentation](https://docs.cosmos.network/sdk/latest/)
and [CometBFT ABCI specification](https://docs.cometbft.com/v0.38/spec/abci/).
No supported Cosmos application binary or CometBFT binary was found in
the VM PATH, so no integration was installed, no validator was started,
and no transaction, wallet access, fees, or public deployment took place.
