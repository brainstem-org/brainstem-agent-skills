# Writing to BrainSTEM: plan → confirm → execute → verify

BrainSTEM holds shared research records. Every write follows these steps, with no exceptions.
Pages named without `references/` are pages of the server's agent reference (`references/connection.md`).

## 1. Understand the request

- Name each record to create or change and its resource (`data-model.md`, `resources/<resource>.md`).
- For typed records, find the type code and its schema (`schemas/<Family>/<Type>.md`), including
  required properties, units, allowed codes and, for procedures, specimen procedures and interfaces,
  the material policy.

## 2. Resolve and reuse

- Resolve every reference to an id by lookup: projects, subjects, sessions, specimen sets, setups,
  equipment, stocks, protocols, licenses, regions, species, strains, consumables. Ask when a name
  matches several records.
- Reuse existing records. Before creating, search for an existing one:
  - named records: `filter{name.iexact}=<name>` (`query-syntax.md`). The resource page lists which names must be unique and
    where. A name unique across all of BrainSTEM also covers records you cannot see, so a create can
    still fail with a uniqueness error; report it and ask for another name.
  - unnamed records (procedures, recordings, logs): look for the same parent, type and date, and the
    same file name or key details. Include planned records (`include_planned=true`, `query-syntax.md`)
    when checking for duplicates of sessions, procedures, specimen procedures, breedings or episodes.
    If one exists, ask whether to update it instead.
- Never create a taxonomy or catalog entry when an existing one fits (`guides/taxonomies.md`).

## 3. Find missing information

- List every required field (`resources/<resource>.md`, *Required*, plus any form inputs it lists as
  required on create; formats in `guides/validation.md`)
  and every required schema property that has no value yet.
- Ask the user for them. Never invent scientific values (coordinates, doses, dates, sex, species,
  sampling rates, file names) to complete a record. Omit optional fields you do not know.
- For a type-specific payload, check it against the type's JSON Schema before showing the plan:
  fetch `<server>/schemas/<Family>/<Type>.json` (public, or via MCP `get_schema`) and validate with a
  JSON Schema validator if one is available (for example Python `jsonschema`). Fix what it reports with
  the user; the server validates again on write.

## 4. Show a change plan

Present the plan and wait for an explicit yes. Use this shape (an illustration checked against the
reference by `tests/static`; take field names and requirements from the resource and schema pages):

```yaml
change_plan:
  summary: "Create 1 session with 2 data acquisitions in project 'Place cells'"
  experimental: false            # true if any record is in an experimental schema family
  operations:
    - step: 1
      op: create                 # create | update | delete
      resource: session
      request: POST /api/private/stem/session/
      payload: {name: "M03_2026-03-02", status: performed, projects: ["<uuid>"], session_type: subject,
                subjects: ["<uuid>"], date_time: "2026-03-02T10:00:00Z"}
      references: {projects: "Place cells <uuid>", subjects: "M03 <uuid>"}
    - step: 2
      op: create
      resource: dataacquisition
      payload: {session: "<from step 1>", type: ExtracellularEphys, interfaces: ["<uuid>"],
                details: {sr: {value: 30000, unit: Hz}, nChannels: 64}}
  reused: ["interface 'M03 silicon probe' <uuid>"]
  side_effects: ["none"]         # e.g. an implant procedure creates an experimental interface
  missing: []                    # anything still unknown; the plan cannot run until this is empty
```

- For updates, show the current value next to the new one for every changed field. When using MCP,
  name the MCP tool (`create_record`, `update_record`, `log_entry`, `set_visibility`, `delete_record`)
  instead of a raw HTTP request line.
- **Making a record public (`is_public: true`)**: never bundle publishing into a generic create or
  update. Only change visibility when the user explicitly asks; name the record and what becomes public
  in its own confirmation step, and publish through `set_visibility` (`guides/client-usage.md`; requires
  full access, `references/connection.md`, section 3).
- **Access and membership writes** (accounts, groups, laboratories, invitations, and `users`/`groups`
  membership fields): never change access unless the user explicitly asked. Whether the token's access
  level allows them is in `references/connection.md`, section 3. Where it does, show an itemised
  confirmation naming every affected user, group and role.
- **Deletes** (any count; whether the token's access level allows them is in `references/connection.md`,
  section 3): list every affected record by name and id (plus any linked records that
  will be deleted with it), state that deletion cannot be undone from the API, and after initial plan
  approval request a second, explicit confirmation naming the count ("yes, delete these 3 records").
- **Bulk changes** (more than 5 records): itemise every operation—using plan/step labels and proposed
  names for new records (which do not have ids yet) and real names and ids for existing records—and
  after initial plan approval request a second, explicit confirmation naming the count ("yes, create
  these 6 records", "yes, update these 6 records").
- **A table of records** (a spreadsheet, a CSV, another system's export): creating its rows is the
  `brainstem-import` skill's task. There the import plan (mapping, counts, samples, the file holding
  every row) takes the place of the itemised list, and the count is still confirmed explicitly. Do not
  turn a table into single writes to avoid that plan, and do not use an import to skip this protocol
  for a few records.
- **Experimental families** (`rules.md`): label the plan `experimental: true` and say so in one
  sentence.
- If the user changes anything, show the revised plan and ask again.

## 5. Execute

- Run the steps in dependency order (parents before the records that link to them; the order for a
  new project is in `guides/project-setup.md`).
- Before sending an update (`PATCH`), re-read the target record without `include[]`
  (`guides/api-guide.md`) and check that the fields you plan to change—especially any replaced list
  or JSON payload—still match the approved plan. If they changed while approval was pending, stop
  and show a revised plan instead of overwriting concurrent edits.
- Check the status code of every response. Stop at the first failure.
- On failure (including `400` or `409`), report exactly what was created or changed before it (ids)
  and what was not. Do not retry with altered values, links or fields, or after a stale-write `409`,
  without showing a revised plan and getting approval again. Offer to clean up only what you created
  (noting any auto-created side-effect records the reference describes), following the delete
  confirmation rules above. When the current token cannot delete, list those records with ids and links so
  the user can remove them in the BrainSTEM web app.
- A response with an `*_approval` key means an approval request was filed, not that the record exists
  (`guides/api-guide.md`). Stop any later steps that depend on that record's id, never pass an
  approval id as a record id, and report it as a pending approval request rather than a created
  record.

## 6. Verify and report

- For created or updated records, re-read each record by id and compare every planned field with the
  plan. Report any difference.
- For deleted records, confirm a 2xx response on `DELETE` and re-read by id to verify a 404 response
  (do not try to compare fields).
- For pending approval requests (`*_approval`), report the pending approval status instead of claiming
  the record exists.
- Report each created or updated record's name, id and link, in the form `guides/query-planning.md`
  gives (`<server>/private/<app>/<resource>/<uuid>/`), and each deleted record's name and id.
- Never say a write succeeded without a 2xx response and the matching verification re-read.
