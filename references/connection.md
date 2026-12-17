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

Read the reference and public schemas without credentials, even when logged in. For a reference page,
use the first method that works:

- **BrainSTEM MCP server** (when available): `read_reference("index.md")` (and `get_schema` for JSON Schemas).

```bash
brainstem reference index.md          # Python client 2.1.0 or later
```

```python
from brainstem_api_tools import BrainstemClient
BrainstemClient(anonymous=True).agent_reference("index.md")  # uses BRAINSTEM_API_URL if set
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

## 3. Credentials and routes

This section is the one place that says which credential a task uses and when the route may change.
Other files point here.

### The two credentials

| | MCP sign-in | Personal token |
|---|---|---|
| Comes from | the host's MCP connection: the user signed in and chose what to allow | `brainstem login`, or `<server>/private/users/tokens/` |
| Used by | the BrainSTEM MCP tools | the Python client, the `brainstem` CLI, plain HTTPS |
| Reaches | what the MCP tools offer, within the connection's access level (`guides/client-usage.md`) | the REST API within the token's access level (`guides/client-usage.md`) |

Neither stands in for the other. An MCP sign-in does not authenticate a local client, and working
through MCP needs no local token. A user who wants the Python client, the CLI or plain HTTPS needs a
personal token and does not need MCP. Never try to read or reuse the MCP connection's token.

### Which route a task runs on

1. If the user, unprompted, names a route (MCP, the Python client, the CLI or plain HTTPS), use it. A
   local route needs the token check below to pass first.
2. Otherwise use the first one available that supports the required access mode: a BrainSTEM MCP
   server whose target was verified in section 1 and whose tools the environment lists; then the
   Python client; then the CLI; then plain HTTPS.
3. Keep the whole task on that route, and name it in the report of section 5.

Public data needs neither credential. For public-only reads, skip the credential checks and send data
requests only to `/api/public/...`, without sending credentials. Never probe private endpoints, not
even to test access. Without a credential you can still answer from `/api/public/...`; say that only
public projects were searched.

### When the route or token cannot do the operation

Stop and say what is missing. Never change route or credential silently.

Check access before considering a missing tool. **Access limits take precedence over missing tools.**
If access is uncertain, stop and clarify it. Never try another credential to find out.

- **A read-only connection or token** cannot authorize a write. If the user asks for an import while
  connected read-only through MCP, stop here even when the import tool is also missing.
- **An operation beyond the token's access level** follows the same rule. Explain the required access
  from `guides/client-usage.md` and direct the user to the BrainSTEM web app or to manage their own access.
  Do not offer, suggest or start a switch to another route or credential for them. The user's
  approval of a switch you raised does not count.
- **An operation MCP does not offer** can use a fallback only if the current access level already permits
  the operation and the missing tool is the only obstacle. Check `guides/client-usage.md` and, for a
  table, `batch-import.md`. Tell the user what is unavailable. Continue on a local route only if they
  agree and the token check below passes. Keep the same server and account and repeat the access check.
- **A local route with no token**: ask the user to run `brainstem login` in their own terminal, or to
  create a token at `<server>/private/users/tokens/` and export it as `BRAINSTEM_API_TOKEN`. Then
  continue.

### Handling a personal token (never expose it)

For private records only, check that a token exists without reading or printing it:

```bash
[ -n "$BRAINSTEM_API_TOKEN" ] && echo "token in environment"
test -s ~/.config/brainstem/token && echo "cached token present"
```

- Never print, echo, log or paste a token, and never put one in a file you create. Never inspect the
  token file's contents or print the environment variable; let the client load credentials internally.
- Before asking the user to log in locally, explain once: browser login saves a token at
  `~/.config/brainstem/token`, or the client can use `BRAINSTEM_API_TOKEN`. An agent with access to
  that file or environment may be able to read it, and these instructions do not enforce isolation.
  MCP gives stronger separation only when the host keeps credentials outside the agent's reach; do not
  claim every MCP host does so.
- Never run `brainstem login` yourself: it opens a browser login meant for the user.
- Do not construct a logged-in `BrainstemClient()` or call data commands of the `brainstem` CLI when
  neither check passed: they start a browser login and wait up to 15 minutes. `BrainstemClient(anonymous=True)`
  and `brainstem reference` never log in.

### Helping the user configure MCP

Only when the user chooses MCP, identify the assistant/client being configured and read
`guides/client-usage.md` for current setup instructions. Explain the proposed changes and ask before
installing anything or editing configuration. Perform supported setup steps, or guide the user through
UI-only steps; leave browser sign-in and consent to the user. Verify that the connector's tools are
available without inspecting credentials. Installing these skills alone does not configure MCP.

## 4. Using each route

Which route applies is decided in section 3. How to use each one on this server, with its tools and
limits and the known limits of each client version, is in `guides/client-usage.md`.

- **A BrainSTEM MCP server** (the Claude Code plugin brings one): call its tools as the environment lists
  them. It needs no token: the user signs in to it. If its tools answer that an account is needed, ask
  the user to sign in to the BrainSTEM server in the client (`/mcp` in Claude Code) instead of treating
  private data as unreachable. What to do when it is read-only or cannot do an operation is in section 3.
- **The Python client** `brainstem_python_api_tools`
  (`python -c "import importlib.metadata as m; print(m.version('brainstem_python_api_tools'))"`):

  ```python
  import os
  from brainstem_api_tools import BrainstemClient

  # Private requests only.
  client = BrainstemClient(
      token=os.environ.get("BRAINSTEM_API_TOKEN"),   # None -> the cached token
      url=os.environ.get("BRAINSTEM_API_URL"),       # None -> https://www.brainstem.org/
  )
  ```

  Install it with `pip install brainstem_python_api_tools` only if the user agrees.
- **The `brainstem` CLI** (installed with the client), for single-record reads and writes.
- **Plain HTTPS**. Add `Authorization: Bearer <token>` only for private requests.

## 5. Report what you found

Before the first operation, tell the user in one line: server, data model, route, which credential it
runs on (the MCP sign-in or a personal token), and (for writes) that changes will be shown for
approval first.
