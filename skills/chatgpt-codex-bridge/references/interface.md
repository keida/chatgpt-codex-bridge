# Existing-host interface

## Execution prerequisites

Use Windows PowerShell and the normal non-elevated interactive account that owns the Codex Desktop session. The original Python implementation uses only the standard library. The reference host used Python 3.14; this package does not establish a supported minimum version or cross-version compatibility.

The diagnostic uses `--bridge-home` first, then `CHATGPT_CODEX_BRIDGE_HOME`. Only omission of both selects the original directory under Documents. An empty or relative selection returns HOLD. The runtime locates its observer and ledger relative to the resolved `bridge.py`. The diagnostic resolves the root once and rejects redirection of any of its four required entries, `bridge.py`, `observe-ui.ps1`, `README.md` and `evidence/`. A link to the whole directory still requires confirmation that its target is the authorized installation.

The runtime discovers Codex with `Get-AppxPackage -Name OpenAI.Codex` and expects `app/resources/codex.exe`. The UI observer assumes the `ChatGPT` process and specific English accessibility labels. New Desktop versions, language variants, and different packaging require separate compatibility verification.

The original dispatch function hashes these five files under the current user's home:

- `.codex/AGENTS.md`
- `.codex/config.toml`
- `.codex/skills/boss-worker-control/SKILL.md`
- `.codex/skills/boss-worker-control/references/packets.md`
- `.agents/skills/d-ai/SKILL.md`

These private host files are not supplied by the repository. They must already exist and remain the applicable controls. The diagnostic checks readability without evaluating policy. Do not create placeholders. The source hashes verify byte identity only.

## Invocation

For a prerequisite check alone, run `scripts/check_host.py` as described in [Resolve the host](../SKILL.md#resolve-the-host) and stop after reading the report. The diagnostic can return `HOLD_HOST_PREREQUISITES` with exit code 0.

For an authorized inspection, first review the runtime README and host controls and confirm the exact binding. Substitute the approved absolute paths, then run the entire PowerShell block together. It checks the host before calling `inspect` and stops on a process error, an unreadable report, or any status other than `HOST_PREREQUISITES_PRESENT`.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $bridgeRoot = $env:CHATGPT_CODEX_BRIDGE_HOME
    $bridgePython = $env:CHATGPT_CODEX_BRIDGE_PYTHON

    $raw = & $bridgePython -I -B -S -X utf8 '<installed-skill-directory>\scripts\check_host.py' --bridge-home $bridgeRoot
    if ($LASTEXITCODE -ne 0 -or $raw -isnot [string] -or $raw -notmatch '^\s*\{') {
        throw 'Host check failed or did not return a single JSON object.'
    }
    $report = ConvertFrom-Json -InputObject $raw
    if ($report.status -isnot [string] -or $report.status -cne 'HOST_PREREQUISITES_PRESENT') {
        $report.checks | Where-Object { -not $_.passed }
        throw 'Host prerequisites unverified. Inspection stopped.'
    }

    & $bridgePython -I -B -X utf8 (Join-Path $bridgeRoot 'bridge.py') inspect --binding '<absolute-binding.json>'
}
```

If the environment variables are unset, explicitly supply the confirmed paths. If Python cannot start under the caller's identity, report BLOCKED and use the already authorized host route. A failed identity check stops before runtime, policy and package checks. Successful diagnosis grants no dispatch authority. This entry point does not require enabling PowerShell script-file execution.

| Action | Effect |
| --- | --- |
| `inspect --binding PATH` | Check the project and current-account thread listing, then report history, queue and Desktop UI. `INSPECTED` can include zero visible target documents. |
| `open --binding PATH` | Request the exact-thread `codex://` deep link. The UI snapshot in `OPEN_REQUESTED` predates navigation. Verify the target again after loading. |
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

Use the app-server project ID verified by `project/read`. The Desktop frontend may use a different ID. Only a single project root is supported. The runtime resolves `cwd`. Copy the exact resolved binding from inspection into the request.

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

Replace `binding` with the resolved object. Set `noConflictOrStopConfirmed` to true only after all ownership and STOP checks pass. The message must be nonempty, contain no NUL, and be at most 12,000 characters. Optional `expectedReply` must be a nonempty exact expected final reply. If that text already appears in the target document, even offscreen, the observer can block dispatch. Omit `cancelOwnPendingOnHold` by default.

The runtime appends `Bridge request ID: <requestId>` to the message. Match the original baseline, full message, and exact request ID. A new request ID must not conceal or retry uncertain older work.

## Receipts and results

Dispatch attempts to reserve `evidence/<requestId>.json` exclusively before queue submission. Earlier checks can fail before reservation. An interruption can leave a missing or incomplete receipt, or an intermediate state such as `RESERVED`, `QUEUE_REQUESTED` or `QUEUED`. Preserve the original request and available evidence. Reconcile the exact thread and queue before drawing conclusions about submission. Never infer permission to retry from a missing receipt.

- `HOLD_RECEIPT_EXISTS`: `submitted: false` describes only the duplicate invocation. Reconcile the original receipt without resubmitting.
- `HOLD_PROTECTED_FILE_DRIFT`: the final comparison detected a change in the five host controls. This status overrides even a completed turn. Preserve the evidence and keep dispatch on HOLD pending authorized review.
- `TURN_COMPLETED`: matching turn completed and passed any specified exact-reply check. This is not business acceptance or a guarantee of the current Desktop UI state.
- `HOLD_REPLY_MISMATCH`: transport observed a reply that did not match the requested exact value.
- `HOLD_PENDING_OR_UNVERIFIED`, `HOLD_TURN_NOT_COMPLETED`, `HOLD_NO_RETRY`: preserve the request, inspect its original receipt and exact thread, and report uncertainty.
- `RESULT_READ_ONLY`: `result` reads the thread and queue without reading or updating the receipt. Check the turn status, reply, expected-reply match and queued IDs. With more than one turn after the baseline, v0.1 rejects ownership as ambiguous. A later reply cannot clear an earlier HOLD by itself.

The reader subprocess's `sandbox_mode="read-only"` governs that reader. The queue command does not set the Desktop Worker's execution policy. Verify the live permission boundary externally before authorizing any submission; HOLD if that proof is unavailable.
