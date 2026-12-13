# Packaging status

Published on 2026-12-13 as the public repository [keida/chatgpt-codex-bridge](https://github.com/keida/chatgpt-codex-bridge), from the retained v0.1 runtime. This is packaging work, not a new execution engine.

## Source identity

| Source file | SHA-256 |
| --- | --- |
| `runtime/bridge.py` | `6174bfe13bee78e0ed902f52c937406119923e0518a655910bc06a861d00b8d4` |
| `runtime/observe-ui.ps1` | `8def261c970c2f177c93c410900c95ca76964c1352cd829652af1c36accedc28` |

Both source files are byte-for-byte copies of the retained runtime. The installed host Skill is not overwritten by preparing this repository. The distributable Skill replaces the machine-specific username with an existing-runtime lookup, adds a read-only prerequisite diagnostic, and carries its own interface reference so the installer does not need sibling repository files.

## Historical evidence and unresolved limits

The retained runtime's acceptance record describes one text-only request that completed and appeared in Desktop. An initial interrupted observation later reconciled to completion; the observer correction was replayed offline. That record does not establish general engineering-task success. The corrected dispatch loop was not established by that original acceptance as a fresh live pass.

Later experiments investigated reader compatibility and Desktop ownership handoff. They were frozen without a completed two-task A/B comparison. They are excluded from this repository. No speed, token-saving, or success-rate improvement is claimed.

The preserved code relies on version-sensitive Desktop project/thread/queue APIs, specific UI accessibility labels, and five existing private host control files. Read-only settings on its history reader do not control the Desktop Worker's execution policy. Writable Desktop dispatch, unattended operation, routing by project name, three-level Boss relay, hidden or busy targets, multiple roots, and clean-machine setup remain unverified.

The source-only runtime copy contains no receipt ledger. Live calls must continue to use the existing canonical host runtime. Installing this Skill does not migrate that runtime, merge histories, grant permissions, or provide private workflow dependencies.

## Packaging verification

The following checks were completed on 2026-12-13:

| Check | Result and scope |
| --- | --- |
| Skill metadata | The bundled skill-creator validator accepted the frontmatter and naming. |
| Installer layout and copy | The official local installer validated the selected skill directory, parsed its GitHub directory URL, copied all four skill files into an isolated temporary destination with identical hashes, and rejected an existing destination. No active skill was replaced. |
| Public GitHub publication | All ten files were uploaded and fetched back from commit `4f4a5e97360ec2a07f8d99cb58ba216635fb2e37`; every remote Git blob hash matched the reviewed local content. Repository visibility was verified as public. |
| Real GitHub installation | The official `install-skill-from-github.py` downloaded the public repository at that commit and installed `skills/chatgpt-codex-bridge` into a separate test destination. All four installed file hashes match, and skill metadata validation passed. No active Codex skill was overwritten. |
| Internal references | All relative Markdown references in the installed subtree resolve. |
| Source identity and syntax | Both runtime files match the retained SHA-256 values; Python parses without execution; the original observer has zero Windows PowerShell syntax errors. |
| Existing Windows host | The Python diagnostic returned `HOST_PREREQUISITES_PRESENT`, with 14 checks passing under the ordinary interactive user and Python 3.14.5. |
| Source-only runtime copy | The diagnostic returned HOLD because the repository copy lacks the canonical README and receipt directory. No ledger was created. |
| Non-Windows execution | The diagnostic returned HOLD without attempting Windows host checks. |
| Original command help | The canonical runtime's `--help` completed successfully without contacting Codex. |
| Preservation | The runtime source files, original README, four receipts, and installed host Skill retain their original hashes. |
| Publication contents | Reviewed the ten intended repository files. No known credential patterns, live UUIDs, real binding/request data, receipts, or personal username paths are included. |
| Instruction scenario | An independent skill-use check kept an inaccessible-Python / Full-access / uncertain-old-request scenario at BLOCKED/HOLD and chose read-only reconciliation instead of resubmission. |

The first proposed PowerShell diagnostic could not run under the host's script-file execution policy. It was replaced with the Python diagnostic included here; no execution policy was changed. The diagnostic's only subprocess is a bounded, read-only Codex package-metadata query. It does not start Codex or execute a PowerShell script file.

The host now reports Codex package 26.1209.5187.0. Package presence does not establish that the retained runtime's experimental APIs or UI labels remain compatible with that version. Current app-server compatibility, actual discovery in a running Codex client, live Worker permissions, and live dispatch were not tested in this packaging verification. No performance comparison or task dispatch was performed.
