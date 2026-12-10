---
name: brainstem-import
description: Import a table of records into BrainSTEM, such as a lab spreadsheet, a CSV file or the export of another system holding tens to thousands of subjects, sessions, procedures, recordings or other records. Maps the table's columns and values to BrainSTEM's import models, checks every row without writing, then creates the records in small resumable batches. Use when the user wants to import, bulk-add, batch-create or migrate records from a file. Every import is shown as a plan with its mapping, counts and samples, and needs the user's explicit approval first.
license: MIT
metadata:
  version: "0.3.0"
---

# BrainSTEM import

## Before you start

1. Follow `references/connection.md`: an import needs a personal token, a local route (the Python client
   or plain HTTPS) and a supported `data_model` in the agent reference's `index.md`. Read `rules.md`.
2. Follow `references/safety.md`.
3. Read `batch-import.md`: the import models, limits and row outcomes of this server. If the server does
   not serve that page, it has no batch import: say so and stop (`references/import-protocol.md`, step 1).
4. Follow `references/import-protocol.md` for the whole import, and `references/write-protocol.md` for
   anything it sends you there.

## Steps

1. **Inspect the source with a script**: tables, header, row count, sample rows, distinct values per
   column. Never read the whole file into the conversation and never change the user's file.
2. **Choose the import models and their order** from the models table of `batch-import.md`. Each model is
   a stage: validated, approved and run before the next one.
3. **Write the mapping to a file**: source column to import column, value maps for every categorical
   column, batch defaults, ignored columns, and how each row is identified. Read the columns from the
   model's page (linked from `batch-import.md`) and resolve names with the lookup request. Ask once for
   each required value the source lacks; never invent scientific values or guess an ambiguous one.
4. **Transform with a script** that applies the mapping to every row and writes one row file per stage.
   Reconcile the row counts. Fix the mapping, not individual rows.
5. **Validate every row** of the stage; it writes nothing. Group what is blocked, fix the cause, repeat
   until nothing is blocked or the user leaves named rows out.
6. **Show the import plan** (`references/import-protocol.md`, step 7) and wait for an explicit yes that
   names the count. One plan and one approval per stage.
7. **Run the stage** on the route of `guides/client-usage.md`, with a state file kept next to the source.
   If it is interrupted, run the same command again with the same state file; never start over with a
   new one.
8. **Handle rows that need attention** as `references/import-protocol.md`, step 9, says: correct and
   re-approve rows that failed; stop and ask about rows written in part or with an unknown outcome.
9. **Verify and report**: reconcile the counts, re-read a sample of the created records, and report
   counts per outcome, the files you wrote, links to the sample, and everything not imported.

For a few records the user dictates, use `brainstem-create`. To change records that exist, use
`brainstem-update`: an import skips them.
