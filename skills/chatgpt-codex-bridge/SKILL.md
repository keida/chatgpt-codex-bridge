---
name: chatgpt-codex-bridge
description: Inspect an existing Windows ChatGPT–Codex Bridge and transport an explicitly authorized task to its bound persistent Codex Desktop Worker. Use for explicit Bridge inspection or an already selected cross-platform Worker route. Requires an existing configured host runtime; not a default coding, role-selection, project-creation, or handoff skill.
---

# ChatGPT–Codex Bridge

Use this skill as a transport interface to the existing v0.1 host runtime. Preserve the authority of the host's AGENTS.md, boss-worker-control, its packet contract, and D-AI. Do not substitute this skill for those controls. If addressed as a Worker, do not forward work to another Worker.

## Resolve the host

1. Use the normal interactive Windows user's authorized host connection. Web ChatGPT needs a currently authorized host tool such as Desktop Commander. A skill installation does not create a connection or bypass a sandbox. If the current executor cannot access host Python or the desktop session, report BLOCKED and use the existing authorized host route when available. Do not change ACLs, install Python, elevate, or rewrite Bridge as a workaround.
2. Use `CHATGPT_CODEX_BRIDGE_HOME` when set. Otherwise check `Documents\D-AI-Handoff-Lab\chatgpt-codex-bridge-v01-20261128` under the current user's profile. Obtain another location only from the user's current approved project context. HOLD on an empty or relative path or a redirected runtime entry. Keep `bridge.py`, `observe-ui.ps1`, `README.md` and `evidence/` together in the resolved directory. Do not execute the repository's source-only `runtime/` copy, initialize another ledger, relocate runtime files, or replay acceptance requests.
3. Select an already authorized absolute Python executable path for that same Windows account, or read `CHATGPT_CODEX_BRIDGE_PYTHON`. Check [the runtime interface](references/interface.md) and use that Python to run the installed skill's `scripts/check_host.py --bridge-home <absolute-runtime>` with `-I -B -S -X utf8`. If Python cannot start, report BLOCKED without changing permissions. Continue only on exit code 0 and a single JSON report with status `HOST_PREREQUISITES_PRESENT`. Otherwise HOLD before `inspect` or any other Bridge command. Do not patch the runtime to make the check pass. A pass leaves app-server compatibility, the target Worker, idle state, and live permissions unverified.
4. Read the canonical runtime's README.md and the applicable existing host controls. If any required policy is missing, HOLD rather than generating substitute policy files. Preserve STOP and existing ownership decisions.

## Inspect the exact binding

Obtain the exact existing binding from the selected project's current approved entry or D-AI Continue. Require project ID/name, single root, Worker ID/name, account, and host identity. Do not search unrelated projects, route by title, substitute remembered IDs, or treat recovery as permission to execute.

Run the canonical `bridge.py inspect --binding <absolute-binding-json>` using the chosen host Python. Read the JSON status even on exit code 0. Require `INSPECTED` and check the returned binding and UI separately. Neither `INSPECTED` nor `notLoaded` proves live idle. Use `open --binding <...>` only for authorized navigation, then check the exact visible chat again. The bridge does not create, move, replace, archive, or select Workers.

## Send one authorized packet

Apply the existing Boss/Worker gates before dispatch: exact task/revision, current user authority, role, host/project/root/Worker identity, one writer, no unresolved or overlapping work, and STOP/HOLD. Verify the live execution permission boundary separately. A thread-creation setting, the reader's read-only flag, and project membership do not establish the Desktop Worker's current permissions. Writable Desktop execution remains unverified; do not accept Full access silently or change settings to enable it.

Require a uniquely visible, idle Codex composer, the exact visible previous reply, the expected completed baseline turn, and an empty queue. On ambiguous authority, ownership, permission, or UI state, HOLD without dispatch.

Create a request only for the newly authorized packet using the schema in [references/interface.md](references/interface.md). Preserve its exact binding, unique request ID, task/revision, authorization, baseline, and message. `noConflictOrStopConfirmed: true` attests to verification already performed; it grants nothing. Never invent those facts or reuse demonstration IDs. Do not enable pending cancellation without separate explicit authority.

Run `dispatch --binding <binding> --request <request> --wait 40` once. Keep the original request file and canonical receipt. Do not use a new ID to retry an uncertain submission. Do not dispatch concurrently or from another runtime copy.

## Read and review the result

Run `result --binding <binding> --request <same-original-request>` to read without a new submission. Permit bounded read-only polling of the same request if persisted status temporarily says interrupted. Do not resend, resume, interrupt, or substitute another Worker to force completion.

On HOLD, reconcile the original request, [receipt and exact thread](references/interface.md#receipts-and-results). A missing or unfinished receipt never authorizes a retry. If protected files changed, preserve the evidence and keep dispatch on HOLD even if a reply arrived. Treat a matching completed turn as transport evidence. Review the actual Result Packet and changed files under the existing Boss rules before accepting the task.

## Report the supported boundary

Report this as a bounded existing-host pilot. Do not promise clean-machine setup, general project-name routing, three-level Boss relay, hidden/busy or multiroot targets, unattended control, unrestricted execution, or speed/token improvements. Preserve task state, STOP, and the binding in an authorized D-AI handoff. A short `next` advances only the already authorized stage. Ordinary questions and direct coding tasks need no Bridge.
