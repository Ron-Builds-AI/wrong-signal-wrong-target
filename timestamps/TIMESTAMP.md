# Timestamps

Three fingerprint lists sit in this folder, each beside its OpenTimestamps proof.

- `SHA256SUMS_v1.1_2026-12-02.txt` lists the SHA-256 of the 9 root files of version 1.1, 2 December 2026. Its proof, `SHA256SUMS_v1.1_2026-12-02.txt.ots`, was made on 2026-12-02 and is complete: Bitcoin blocks 978,449 and 978,451. The other calendars' attestations were still pending when this was written.
- `SHA256SUMS_reproduce_v1.1_2026-12-02.txt` lists the SHA-256 of the 37 data, script, output, license and README files in `reproduce/` for version 1.1. Its proof, `SHA256SUMS_reproduce_v1.1_2026-12-02.txt.ots`, was made on 2026-12-02 and is complete: Bitcoin blocks 978,449 and 978,451. The other calendars' attestations were still pending when this was written.
- `SHA256SUMS_v1.0_2026-11-30.txt` lists the SHA-256 of the 9 files of version 1.0 as released. Its proof, `SHA256SUMS_v1.0_2026-11-30.txt.ots`, was made on 2026-11-30 and is complete: Bitcoin block 978,242. The other calendars' attestations were still pending when this was written.

To check version 1.1: run `ots verify timestamps/SHA256SUMS_v1.1_2026-12-02.txt.ots` and `ots verify timestamps/SHA256SUMS_reproduce_v1.1_2026-12-02.txt.ots` with each list beside its proof, then `sha256sum -c timestamps/SHA256SUMS_v1.1_2026-12-02.txt` from the repository's root and `sha256sum -c ../timestamps/SHA256SUMS_reproduce_v1.1_2026-12-02.txt` from inside `reproduce/`.

Drafted with AI assistance. Reviewed and approved by Ron Hampton.
