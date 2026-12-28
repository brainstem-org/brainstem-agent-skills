# BrainSTEM Agent Skills

Agent Skills that let AI agents work with [BrainSTEM](https://www.brainstem.org), the electronic lab
notebook and metadata platform for experimental neuroscience, through its REST API. Ask in plain
language ("find sessions with hippocampal silicon-probe recordings", "add a virus injection for
mouse M04") and the agent finds the right records, builds valid API calls, and shows every change for
your approval before writing.

## Install

The easiest way is to paste this into your agent:

```text
Install the BrainSTEM skills from https://github.com/brainstem-org/brainstem-agent-skills
```

Or install it yourself using the option that fits your setup:

**Any supported agent** (Claude Code, Codex, Cursor, GitHub Copilot, Pi, and
[more](https://github.com/vercel-labs/skills/blob/main/docs/agents.md); requires Node.js 22.20+):

```sh
npx skills add brainstem-org/brainstem-agent-skills -g
```

Omit `-g` to install in the current project only. For an unattended install of all BrainSTEM skills
for Claude Code only, add `--skill '*' -a claude-code -y`. Use `--all` only if you want every
skill installed for every supported agent.

**Claude Code plugin** (no Node.js required; exposes `/brainstem:brainstem-search`, etc.):

```text
/plugin marketplace add brainstem-org/brainstem-agent-skills
/plugin install brainstem@brainstem
```

The plugin also connects Claude Code to the BrainSTEM MCP server (`https://www.brainstem.org/mcp`). Run
`/mcp`, choose `plugin:brainstem:brainstem` and sign in: BrainSTEM opens in the browser (two-factor
authentication applies) and asks what to allow. Reading is always allowed; creating, changing and deleting
records as a contributor is an option that is off by default, and so is full access on top of it (changing
or deleting a project or lab resource itself, making records public, changing who has access). There is no
token to copy, and the connection is listed, and can be ended, on your
[token page](https://www.brainstem.org/private/users/tokens/). If you already use BrainSTEM through a
claude.ai connector or `claude mcp add` with the same address, Claude Code connects once.

**Manual / Bash** (no Node.js required; any OS): download or clone this repository and copy the
`brainstem-*` folders from `skills/` into your agent’s skills directory (keeping each folder’s
`SKILL.md` and `references/` together). From Bash, choose one of these examples:

```bash
tools/install.sh claude --project  # Claude Code, current project
tools/install.sh codex             # Codex, all projects
tools/install.sh ./my-skills       # Custom destination
```

Only `claude` and `codex` accept `--project`.

## Connect to BrainSTEM

With the Claude Code plugin, signing in through `/mcp` (above) is enough to search, create, update and
delete records. The MCP server cannot write files, so the setup below is still needed for exports saved
to disk and for NWB conversion, and it is the only connection for agents that installed the skills any
other way. A token has the same access levels as the connection: choose the level on the approval page
of `brainstem login`, or when you create the token.

| What you want to do | Setup |
|---|---|
| Explore BrainSTEM or search public projects | None — start asking right away |
| Read/write private records or export JSON | `pip install "brainstem_python_api_tools>=2.1.0"`, then run `brainstem login` in your terminal |
| Convert projects or sessions to NWB | `pip install brainstem-nwb` (also installs the Python client), then run `brainstem login` |

- **Authenticate in your own terminal**, not through the agent: `brainstem login` opens the browser,
  supports two-factor authentication, and caches credentials for terminals and IDE agents.
- **No browser / headless / CI:** create a token at
  <https://www.brainstem.org/private/users/tokens/> and set `BRAINSTEM_API_TOKEN` before starting
  the agent (`export BRAINSTEM_API_TOKEN=...`, or `$env:BRAINSTEM_API_TOKEN="..."` in PowerShell).
- **Another server** (for example a local instance): set `BRAINSTEM_API_URL` (for example
  `http://127.0.0.1:8000`, no trailing slash). The plugin's MCP connection follows the same variable;
  leave it unset, not empty, for www.brainstem.org.

Agents never ask for your password and are instructed never to print or store your token. You can read
the reference yourself at `<server>/reference/` or with `brainstem reference index.md`, and the JSON
Schemas of every type and version at `<server>/schemas/`.

## Use

Ask naturally; the matching skill loads on its own:

- "Which subjects in project X received optogenetic stimulation of the medial septum?"
- "Create a session for rat R02 on 2 March 2026 with a 64-channel recording at 30 kHz."
- "Add the tag 'reviewed' to session Y."
- "Help me set up BrainSTEM for our new two-photon project."
- "Export project X."
- "Convert project X to NWB files."

Every write is shown first as a change plan; nothing is written until you say yes. Deletes and bulk
changes ask twice. More walkthroughs: [examples/](examples/README.md).

## Skills

| Skill | Use it to |
|---|---|
| `brainstem-overview` | learn how BrainSTEM organizes data, where something is recorded, how permissions work |
| `brainstem-search` | find, list and compare records by species, brain region, probe, acquisition type, procedure, behavior, date or numeric parameters (read-only) |
| `brainstem-create` | add projects, subjects, sessions, procedures, recordings, interfaces, materials, specimens and logs |
| `brainstem-update` | correct, link, tag or delete existing records safely |
| `brainstem-project-setup` | onboard a lab or set up a new project, reusing existing resources |
| `brainstem-export` | export a project or session as JSON, or convert it to NWB files with [`brainstem-nwb`](https://github.com/brainstem-org/brainstem-nwb) |

## About the skills

The skills follow the open [Agent Skills](https://agentskills.io) format. They hold agent behavior only:
how to connect, stay safe and confirm writes. Everything about BrainSTEM itself (resources, fields,
relationships, schemas, guides) comes from the **agent reference** that each BrainSTEM server publishes
at `/reference/` (public), generated from its own code. An agent therefore always works from
the description of the exact server it talks to, and nothing in this repository can drift from it.

> **Status: 0.3.0 (preview).** The skills need a server whose agent reference has format 1.x and the
> `specimen-1` data model, and the Python client 2.1.0 or later for writes and exports.
> www.brainstem.org meets these requirements. See [COMPATIBILITY.md](COMPATIBILITY.md).

## Troubleshooting

| Symptom | Cause and fix |
|---|---|
| "the skills do not match this server" | the server has no agent reference, or a different data model; the skills stay read-only there |
| 401 | token missing or expired: run `brainstem login` in your terminal |
| 403 | your role does not allow it, or the connection or token was not given the access (changing or deleting a project or lab resource itself, publishing and changing members need full access): the message says which (see the server's `guides/permissions.md`) |
| results look incomplete | the agent reports truncation and unreadable scopes; public-portal searches only see public projects |

## How it works

- **Skills** (`skills/`) describe the workflow for each task and cite pages of the server's agent
  reference (for example `guides/query-planning.md`, `resources/session.md`).
- **Behavior files** (`references/`): connecting and checking compatibility, safety, the
  plan → confirm → execute → verify protocol for writes, and the NWB export workflow with `brainstem-nwb`. `tools/vendor_references.py` copies them into
  each skill, so each skill works when installed alone.
- **Tests** (`tests/`): static checks that every cited reference page exists on the server, a mock API
  that serves the server's reference and schema URLs (downloaded with `tools/fetch_fixtures.py`, not
  committed) and the demo project, contract tests that compare the mock with a real server, and agent
  scenarios graded on the API calls made (`tests/harness/run.py`).
- **Server check** (`tools/check_server.py`): confirms a live server's reference format, data model and
  pages match what the skills cite.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

The skills, references and tools are released under the [MIT License](LICENSE). The demo project fixtures
listed in [LICENSE-DATA](LICENSE-DATA) are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The BrainSTEM agent reference and JSON Schemas are not part of this repository. They belong to BrainSTEM, and
their terms are on each server at `/reference/license.md`; the tests download them with
`tools/fetch_fixtures.py`.
