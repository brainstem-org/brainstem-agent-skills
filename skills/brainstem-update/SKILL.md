---
name: brainstem-update
description: Safely change existing BrainSTEM records through the API, such as correcting a procedure, adding notes, tags or links, attaching subjects or interfaces to sessions, editing type-specific details, or deleting records. Use when the user asks to edit, fix, correct, rename, link, unlink, tag or delete BrainSTEM metadata. Reads the current record first, preserves unrelated data, shows a before/after change plan for approval, and verifies the result.
license: MIT
metadata:
  version: "0.3.0"
---

# BrainSTEM update

## Before you start

1. Follow `references/connection.md`: writes need a token, the private portal, and a supported
   `data_model` in the agent reference's `index.md`. Read `rules.md`.
2. Follow `references/safety.md`.
3. Follow `references/write-protocol.md` for every write: plan → confirm → execute → verify.

## Steps

1. **Identify the exact record.** Resolve it by id or by an unambiguous lookup. If several records
   match, list them and ask. Never update "the most likely" record.
2. **Read its current state** without `include[]` (`GET .../<resource>/<uuid>/`, per
   `guides/api-guide.md`, so unreadable linked records are not dropped from relation lists).
3. **Check the change is possible** on the resource page (`resources/<resource>.md`: which fields are
   writable, which are locked) and, for type-specific details, on `schemas/<Family>/<Type>.md`.
   `guides/validation.md` describes how updates behave. A record stores the schema version its details
   were validated against (`*_schema_version`); read its details with that version
   (`<server>/schemas/<Family>/<Type>/<version>.json`) and build the new details against the current
   one. If migrating to the current schema requires new scientific values or changes codes/units not
   present on the old record, ask the user (never invent defaults) and highlight the migration changes
   in the plan.
4. **Build the minimal change.**
   - Send only changed fields.
   - When a list or a JSON payload is replaced as a whole (`guides/validation.md`), start from the
     current value (read without `include[]`), change only what was asked, and send the complete value.
   - Keep values and units exactly as the user gave them.
5. **Show a before/after change plan** with each changed field's current and new value, and wait for
   an explicit yes. Deletes and bulk updates (more than 5 records) require an itemised list and a
   second confirmation naming the count (`references/write-protocol.md`).
6. **Recheck and execute** with `PATCH` (or `DELETE`), checking the response: before `PATCH`, re-read
   without `include[]` to confirm affected fields still match the approved plan
   (`references/write-protocol.md`); on `409`, re-read and re-plan; on `403`, report "no permission"
   and stop.
7. **Verify** the outcome (`references/write-protocol.md`): re-read updated records to confirm every
   planned field (report id and link), or re-read deleted records to confirm `404` (report name and
   id).

- **Special update paths**:
  - **Log entries** (`subjectlog`, `procedurelog`): entries are added, edited or removed through the
    log's custom entry actions (`resources/subjectlog.md`, `resources/procedurelog.md`; MCP `log_entry`),
    not by patching `entries`.
  - **Visibility (`is_public`) and access/membership**: follow the guardrails in
    `references/write-protocol.md` (over MCP, publishing uses `set_visibility`, and membership writes stay
    in the web app per `guides/client-usage.md`).

## Deleting

With MCP, stop and explain that whole-record deletes are intentionally unsupported, and direct the user to
the BrainSTEM web app. Do not offer or switch to a local REST/CLI client to delete in a session that
uses MCP, even if the user approves. Deletes are available only in sessions that already work through
the user's own token (Python client, CLI or plain HTTPS), under the full delete double-confirmation rules.

- Prefer correcting over deleting. Delete only when the user asks for it explicitly.
- Before deleting, read the resource page's *Deleting* line: it says which linked records are deleted
  with it and which links block the deletion. List those records in the plan.
- Deletion cannot be undone through the API.
