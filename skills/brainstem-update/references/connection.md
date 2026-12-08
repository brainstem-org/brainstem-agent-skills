# Connecting to BrainSTEM and its agent reference

Run these checks once per session, before the first BrainSTEM operation. Do not assume a tool, a
login, or a permission level exists.

Everything BrainSTEM-specific (resources, fields, relationships, schemas, rules, guides) comes from the
server's **agent reference**, generated from the server's own code. In these skills, a page named
without a `references/` prefix (for example `rules.md` or `guides/query-planning.md`) is a page of
that reference.

## 1. Which server

- Default: `https://www.brainstem.org`.
- If `BRAINSTEM_API_URL` is set, use it (for example a local server `http://127.0.0.1:8000`). Ask the
  user if they mention another server.
- Before using an available MCP connector, verify from the host's configured endpoint URL or a trusted
  host-provided connector mapping that it points to this server. Neither `index.md` nor a server's
  self-reported metadata (such as `initialize.serverInfo.websiteUrl`) alone establishes the target. If
  the connector points elsewhere or its target cannot be verified from the host, stop and ask, or use
  an explicitly agreed matching connection.

## 2. Read the agent reference (public, no token)

The reference lives at `<server>/reference/`. Read a page with the first method that works:

- **BrainSTEM MCP server** (when available): `read_reference("index.md")` (and `get_schema` for JSON Schemas).

```bash
brainstem reference index.md          # Python client 2.1.0 or later
```

```python
client.agent_reference("index.md")    # same, from Python (client as in section 4)
```

```bash
curl -sSf --compressed "${BRAINSTEM_API_URL:-https://www.brainstem.org}/reference/index.md"
```

Then:

1. **Check compatibility** in the *Versions* section of `index.md`: these skills support
   `format_version` **1.x** and `data_model` **`specimen-1`**.
   - Different major format or data model: tell the user the skills do not match this server; offer
     read-only help and do not write.
   - 404 on `index.md`: the server predates the agent reference; same as above.
2. **Read `rules.md`**, then the guide for the task (listed in `index.md`).
3. **Load other pages only when needed** (`resources/<resource>.md`, `schemas/<Family>/<Type>.md`,
   `relationships.md`, `vocabulary.md`), and do not fetch the same page twice in a session.
4. Treat the reference as the authority on this server. If it contradicts these skills on a BrainSTEM
   fact, follow the reference and mention the difference.

The JSON Schemas behind type-specific payloads are public too, at stable URLs:
`<server>/schemas/<Family>/<Type>.json` (current version), `<server>/schemas/<Family>/<Type>/` (version
list) and `<server>/schemas/<Family>/<Type>/<version>.json` (one exact version). Schema pages in the
reference link the exact version they describe.

## 3. Credentials for data (never expose them)

Reading or writing records needs a token, except public data under `/api/public/...`. If a BrainSTEM
MCP server is available for the verified target, it handles its own authentication (see
`guides/client-usage.md`); skip the shell token checks below. An authenticated MCP connection can still
be read-only (no write tools listed): check its scope/connection settings, explain the limitation, and
never silently switch credential paths. Ask before changing access or using another credential path.

Otherwise, check that a token exists without reading or printing it:

```bash
[ -n "$BRAINSTEM_API_TOKEN" ] && echo "token in environment"
test -s ~/.config/brainstem/token && echo "cached token present"
```

- Never print, echo, log or paste a token, and never put one in a file you create. Never inspect the
  token file's contents or print the environment variable; let the client load credentials internally.
- When guiding local authentication, explain once, before asking the user to log in: browser login
  saves a token at `~/.config/brainstem/token`, or the client can use `BRAINSTEM_API_TOKEN`. An agent
  with access to that file or environment may be able to read it. These instructions do not enforce
  isolation. Offer MCP as an alternative, with stronger separation only when the host keeps credentials
  outside the agent's accessible environment; do not claim every MCP host does so.
- Never run `brainstem login` yourself: it opens a browser login meant for the user. If there is no
  token and the task needs private data, ask the user to run `brainstem login` in their own terminal,
  or to create a token at `<server>/private/users/tokens/` and export it as `BRAINSTEM_API_TOKEN`. Then
  continue.
- Do not construct a logged-in `BrainstemClient()` or call data commands of the `brainstem` CLI when
  neither check passed: they start a browser login and wait up to 15 minutes. `BrainstemClient(anonymous=True)`
  and `brainstem reference` never log in.
- Without a token you can still answer from public data (`/api/public/...`); say that only public
  projects were searched. When the user asks for public data only, send data requests only to
  `/api/public/...`, not to private endpoints, not even to test access.

### Helping the user configure MCP

Only when the user chooses MCP, identify the assistant/client being configured and read
`guides/client-usage.md` for current setup instructions. Explain the proposed changes and ask before
installing anything or editing configuration. Perform supported setup steps, or guide the user through
UI-only steps; leave browser sign-in and consent to the user. Verify that the connector's tools are
available without inspecting credentials. Installing these skills alone does not configure MCP.

## 4. Which tool for data

Use the first one available that supports the operation:

1. **A BrainSTEM MCP server**, if its target was verified in section 1 and the environment lists tools
   for it (handles its own authentication;
   check `guides/client-usage.md` for its tools and limits—it caps `per_page` at 100, runs synchronous
   exports only, and intentionally omits deletes and access/membership writes). If a task needs an
   operation MCP does not expose (background export jobs or online `brainstem-nwb` fetches),
   tell the user before switching to a local client or direct them to the web app; never fall back to
   another credential path silently. The MCP sign-in does not carry over to a local client
   (`guides/client-usage.md`): check for a local token as in section 3 and, if there is none, ask the
   user to run `brainstem login` in their own terminal. Never try to read or reuse the MCP connection's
   own token.
2. **The Python client** `brainstem_python_api_tools`
   (`python -c "import importlib.metadata as m; print(m.version('brainstem_python_api_tools'))"`):

   ```python
   import os
   from brainstem_api_tools import BrainstemClient

   client = BrainstemClient(
       token=os.environ.get("BRAINSTEM_API_TOKEN"),   # None -> the cached token
       url=os.environ.get("BRAINSTEM_API_URL"),       # None -> https://www.brainstem.org/
   )
   ```

   Install it with `pip install brainstem_python_api_tools` only if the user agrees.
3. **The `brainstem` CLI** (installed with the client), for single-record reads and writes.
4. **Plain HTTPS** with the header `Authorization: Bearer <token>`.

How to use each one on this server, and the known limits of each client version, is in
`guides/client-usage.md`.

With MCP, stop and explain that whole-record deletes are intentionally unsupported, and direct the user to
the BrainSTEM web app. Do not offer or switch to a local REST/CLI client to delete in a session that
uses MCP, even if the user approves. Deletes are available only in sessions that already work through
the user's own token (Python client, CLI or plain HTTPS), under the full delete double-confirmation rules.

## 5. Report what you found

Before the first operation, tell the user in one line: server, data model, tool, whether you are
authenticated, and (for writes) that changes will be shown for approval first.
