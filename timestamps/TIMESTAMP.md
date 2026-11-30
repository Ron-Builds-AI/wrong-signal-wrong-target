# Timestamps

One fingerprint list sits in this folder, beside its OpenTimestamps proof.

- `SHA256SUMS_v1.0_2026-11-30.txt` lists the SHA-256 of the 9 files of version 1.0 as released. Its proof, `SHA256SUMS_v1.0_2026-11-30.txt.ots`, was made on 2026-11-30 and is complete: Bitcoin block 978,242. The other calendars' attestations were still pending when this was written.

To check a copy: run `ots verify timestamps/SHA256SUMS_v1.0_2026-11-30.txt.ots` with the list beside its proof, then, from the repository's root, `sha256sum -c timestamps/SHA256SUMS_v1.0_2026-11-30.txt`.

Drafted with AI assistance. Reviewed and approved by Ron Hampton.
