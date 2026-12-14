---
name: brainstem-import
description: Import a table of records into BrainSTEM, such as a lab spreadsheet, a CSV file or the export of another system holding tens to thousands of subjects, sessions, procedures, recordings or other records. Maps the table's columns and values to BrainSTEM's import models, checks every row without writing, then creates the records in small resumable batches. Use when the user wants to import, bulk-add, batch-create or migrate records from a file. Every import is shown as a plan with its mapping, counts and samples, and needs the user's explicit approval first.
license: MIT
metadata:
  version: "0.3.0"
---

# BrainSTEM import

Follow `references/connection.md` and `references/safety.md`. Check access before considering a route
change. Read `rules.md`, `batch-import.md` and `guides/client-usage.md` for this server.

Use `references/import-protocol.md` for the workflow and plan template.

1. Inspect the source with a script. Keep the original file unchanged.
2. Show which kinds of records the columns describe and ask which kinds to create. Resolve ambiguous
   matches and missing scientific values with the user.
3. Save a reproducible mapping and transformation. Split dependent records into stages.
4. Validate every row in the stage. Show creations, changes to existing records and skips separately.
   Wait for explicit approval naming the count for this stage.
5. Run with the supported Python client or its CLI. Keep the same state file when resuming.
   Stop and reconcile partial or uncertain writes before continuing.
6. Verify records, reconcile the counts and report what changed and what was left out.

For a few records the user dictates, use `brainstem-create`. For edits outside the actions described
on `batch-import.md`, use `brainstem-update`.
