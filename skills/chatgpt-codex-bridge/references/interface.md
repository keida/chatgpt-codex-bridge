# Existing-host interface

## Execution prerequisites

Use Windows PowerShell and the normal non-elevated interactive account that owns the Codex Desktop session. The original Python implementation uses only the standard library. The reference host used Python 3.14; this package does not establish a supported minimum version or cross-version compatibility.

The canonical runtime must contain the unchanged `bridge.py`, `observe-ui.ps1`, its README.md, and its existing `evidence/` directory. The runtime discovers Codex with `Get-AppxPackage -Name OpenAI.Codex` and expects `app/resources/codex.exe`. The UI observer assumes the `ChatGPT` process and specific English accessibility labels. New Desktop versions, language variants, and different packaging require separate compatibility verification.

The original dispatch function hashes these five files under the current user's home:

- `.codex/AGENTS.md`
- `.codex/config.toml`
- `.codex/skills/boss-worker-control/SKILL.md`
- `.codex/skills/boss-worker-control/references/packets.md`
- `.agents/skills/d-ai/SKILL.md`

These private host files are not supplied by the repository. They must already exist and remain the applicable controls. The diagnostic checks their existence, not their contents or correctness. Do not create placeholders. Runtime/source hash checks establish byte identity, not authority or correctness.

## Invocation

Resolve paths from current approved context. The following PowerShell variables are session variables, not persistent settings:

```powershell
# Substitute the confirmed existing runtime and executable paths.
$bridgeRoot = $env:CHATGPT_CODEX_BRIDGE_HOME
$bridgePython = $env:CHATGPT_CODEX_BRIDGE_PYTHON

& $bridgePython -I -B -S -X utf8 '<installed-skill-directory>\scripts\check_host.py' --bridge-home $bridgeRoot
& $bridgePython -I -B -X utf8 (Join-Path $bridgeRoot 'bridge.py') inspect --binding '<absolute-binding.json>'
```

If the environment variables are unset, explicitly supply the confirmed paths. The diagnostic also recognizes the legacy runtime directory under the current user's Documents when `--bridge-home` is omitted. It reports the Python interpreter actually running it; it does not guess an installation. If Python cannot start under the caller's identity, report BLOCKED and use the already authorized host route. Do not treat successful diagnosis as authorization to dispatch. This entry point does not require enabling PowerShell script-file execution.

| Action | Effect |
| --- | --- |
| `inspect --binding PATH` | Read exact project/thread/account/history/queue, inspect Desktop UI. |
| `open --binding PATH` | Perform binding checks and request the exact-thread `codex://` deep link; it does not prove successful loading. |
| `dispatch --binding PATH --request PATH --wait 40` | Reserve receipt, recheck baseline/UI/queue, submit once, observe result. |
| `result --binding PATH --request PATH` | Read the original request's matching result without submission. |

`--wait` accepts 5–120 seconds and controls the result observation window. Individual RPC and process calls have separate timeouts, so it is not a total wall-clock deadline. JSON is the outcome contract; an exit code of zero can accompany HOLD.

## Binding schema

Use exact values obtained from the approved existing project, not these placeholders:

```json
{
  "projectId": "<canonical lowercase project UUID>",
  "projectName": "<exact current project name>",
  "threadId": "<canonical lowercase Worker UUID>",
  "chatName": "<exact current Worker name>",
  "cwd": "<absolute existing single project root>"
}
```

Only a single project root is supported. The runtime resolves `cwd`; the embedded request binding must equal the resolved binding exactly. Obtain that resolved form from inspection instead of hand-editing path spelling or case.

## Request schema

Keep request files and their content outside the repository. This deliberately non-executable example conveys types, not authorization:

```json
{
  "binding": "<replace with the exact resolved binding object>",
  "requestId": "<fresh canonical lowercase UUID for newly authorized work>",
  "taskId": "<approved task identity>",
  "revision": 1,
  "authorization": "<actual user authorization for this exact task/revision>",
  "noConflictOrStopConfirmed": false,
  "previousTurnId": "<exact last completed turn ID>",
  "previousReply": "<exact last assistant reply>",
  "message": "<approved Task Packet>"
}
```

Replace `binding` with an object, not a string. Set `noConflictOrStopConfirmed` to true only after all ownership and STOP checks actually pass. The message must be nonempty, contain no NUL, and be at most 12,000 characters. Optional `expectedReply` must be a nonempty exact expected final reply. Omit `cancelOwnPendingOnHold` by default.

The runtime appends `Bridge request ID: <requestId>` to the message. Match the original baseline, full message, and exact request ID. A new request ID must not conceal or retry uncertain older work.

## Receipts and results

Each request reserves `evidence/<requestId>.json` exclusively. Preserve failed and uncertain receipts too. The repository intentionally contains no receipts and cannot replace the canonical ledger.

- `HOLD_RECEIPT_EXISTS`: reconcile the existing receipt; do not resubmit.
- `TURN_COMPLETED`: matching turn completed and passed any specified exact-reply check. This is not business acceptance or a guarantee of the current Desktop UI state.
- `HOLD_REPLY_MISMATCH`: transport observed a reply that did not match the requested exact value.
- `HOLD_PENDING_OR_UNVERIFIED`, `HOLD_TURN_NOT_COMPLETED`, `HOLD_NO_RETRY`: preserve the request, inspect its original receipt and exact thread, and report uncertainty.
- `RESULT_READ_ONLY`: interpret the returned turn status, reply, and queue details; this status alone does not mean the task completed.

The reader subprocess's `sandbox_mode="read-only"` governs that reader. The queue command does not set the Desktop Worker's execution policy. Verify the live permission boundary externally before authorizing any submission; HOLD if that proof is unavailable.
