# AI Profiles

```mermaid
flowchart TD
    Suite[AI Workflow Suite]
    Profile[Selected organization or personal profile]
    Workflows[Enabled and tuned workflows]
    Commands[Command settings and overrides]
    Projects[Projects, sources, and knowledge]
    Runtime[Personalized Agent runtime]

    Suite --> Profile
    Profile --> Workflows
    Profile --> Commands
    Profile --> Projects
    Workflows --> Runtime
    Commands --> Runtime
    Projects --> Runtime
```

An AI profile is the organization-specific or personal configuration that tunes the AI Workflow Suite for one working
context. Reusable commands and workflows remain profile-agnostic; the selected profile tells them where and how they are
allowed to operate. It makes the suite personal to its user or organization without hardcoding those details into shared
commands or workflow packages.

A profile can select or configure:

- the registered agent platform that realizes logical workflow agents;
- the workflows available to the user and the default workflow;
- the commands available to each workflow and profile-specific command settings or templates;
- projects, source folders, expected Git remotes, external knowledge, and other working context;
- Agent runtime and login defaults;
- organization domains, service URLs, environments, and application layout settings;
- credential requirements and local credential references required by commands or integrations, never secret values.

The reusable catalog defines what a command or workflow can do. The profile supplies organization-specific values,
narrows what is enabled, and may override supported settings. Repository-local instructions and current source files
remain authoritative for work inside a selected project.

## Referential configuration

```mermaid
flowchart TD
    Catalog[Established suite catalogs and contracts]
    Workflow[Registered workflow]
    Neutral[Registered provider-neutral command]
    Provider[Registered provider command]
    Project[Declared project]
    Profile[AI Profile references and supported overrides]
    Effective[Resolved working context]

    Catalog --> Workflow
    Catalog --> Neutral
    Catalog --> Provider
    Profile --> Workflow
    Profile --> Neutral
    Neutral --> Provider
    Profile --> Project
    Workflow --> Effective
    Neutral --> Effective
    Provider --> Effective
    Project --> Effective
```

An AI Profile is primarily referential configuration. It selects established objects in the AI Workflow Suite and
supplies values through extension points those objects already declare. It is not a second command catalog, workflow
catalog, Agent definition store, provider implementation, or copy of project source configuration.

For example:

- a workflow entry references an existing workflow package and selects its allowed projects and commands;
- a command entry references an existing registered command and supplies only supported profile-owned overrides;
- `source-control` references the existing `git` provider command instead of embedding Git behavior in the profile;
- `ticket-tracker` resolves an existing Jira or Trello provider command instead of defining a tracker implementation;
- a project entry references one project definition and may attach profile-owned knowledge that cannot live in the
  project repository.

Every reference must resolve unambiguously within the selected catalog and ownership boundary. Unknown command IDs,
workflow paths, provider bindings, project references, unsupported override keys, escaping paths, and duplicate bindings
must fail closed in the consuming runtime. Directory placement alone never creates or activates an object.

Profile-owned files contain configuration values, policies, templates, references, and supplemental knowledge. They must
not duplicate reusable command instructions, workflow behavior, provider mechanics, source code, or credentials. When a
new capability is required, define it in the appropriate reusable catalog first; then reference and tune it from the
profile.

## Profile boundary

Each immediate child of an `ai-profile/` catalog is one self-contained profile. Its `<profile-id>-work-profile.yml` is the entry point for that profile's work context. Operational profiles may remain in a private repository or home directory; they need not move into this public catalog. By default, the repository `./ai-fleas` launcher offers valid profiles from this public catalog, an optional sibling `../ai-fleas-platform/ai-profile/` catalog, and an optional one-line absolute path pointer at `~/.config/ai-fleas/config-bundle-root`. An absent sibling is silently skipped. The human selects a profile; a discovered candidate alone grants no authority. Duplicate IDs are labeled by source in interactive selection and require an explicit source for noninteractive selection.

`--config-bundle-root PATH` or `AI_CONFIG_BUNDLE_ROOT` exclusively selects one profile catalog or one profile bundle. These explicit source selectors take precedence over default discovery. The private sibling is optional and is not required to use AI Fleas.

```text
ai-profile/
└── <profile-id>/
    ├── <profile-id>-work-profile.yml
    ├── commands/       # Overrides that apply to the complete profile
    ├── workflows/      # Workflow resources and workflow-scoped command overrides
    ├── projects/       # Project mappings, knowledge, and project-scoped command overrides
    └── .creds/         # Local credentials; always ignored and never committed
```

The work-profile file commonly defines `default_agent`, `agent_login_method`, `default_workflow`, `workflows`, project
bindings, catalog locations, organization metadata, environments, and app-mode settings. Runtime selection may use
`WORK_PROFILE_ID`, and session state remains scoped under `session-root/<work-profile>/...`.

Lifecycle platform selection follows profile `platforms.default`, workflow `platform`, then profile-owned
workflow `agent_overrides[agentId].platform`. `platforms.available` is a whitelist; every declared selection,
including overridden values, must be registered and available. `ai_platforms_root` selects the registry. Missing or
conflicting selection fails closed; an initializer command verifies the resolved adapter rather than overriding it.
The typed host exposes `platformFor(workflowId, agentId)`. Mixed-platform roster orchestration is unsupported;
single-agent selection resolves only the requested logical role. See [dispatch contract](../platforms/DISPATCH_PLAN.md).
A platform means the selected application plus its bundled harness. Model and provider settings are separate and do not
change platform selection. Legacy `agent_platform`/`agent_platforms` and separately selected workflow harnesses are rejected.
The sanitized Dev example selects `platform: codex-app` to match its GPT adapter; its former `harness: pi` was not a registered application.

See [example model bindings by inference location](#example-model-bindings-by-inference-location). For role-level candidate lists and capacity-based selection, see [delegate model routing](../ai-workflows/_common/agents/delegate-model-routing.md).

The consuming host reads this entry point through one typed profile reader. It parses YAML once, rejects duplicate keys,
malformed workflow/project collections, unsupported top-level project placement, missing workflow paths, unsafe alias
expansion, and oversized profile files before repositories or the UI consume profile data. Repositories use the normalized
reader model for workflow paths, command lists, platform selections, and project references; they must not independently reinterpret
the same YAML structure.

```mermaid
flowchart TD
    File[Profile YAML and project files]
    Reader[ProfileReader infrastructure adapter]
    Factory[WorkProfileFactory mapping boundary]
    Aggregate[WorkProfileAggregate domain model]
    Repository[WorkProfileRepository]
    Consumers[Projects, workflows, commands, and UI]

    File --> Reader
    Reader --> Factory
    Factory --> Aggregate
    Aggregate --> Repository
    Repository --> Consumers
```

`ProfileReader` owns safe YAML decoding, `WorkProfileFactory` translates decoded configuration into domain language, and
`WorkProfileAggregate` enforces profile invariants and owns workflow-scoped command, platform, and project-reference
queries. `WorkProfileRepository` owns discovery and loading only; consumers should ask the aggregate for scoped data
instead of indexing its configuration maps directly.

Use `example/` as the publication-ready, sanitized template. It contains explicit TODO projects plus non-secret
ticket-tracker, Git, and Hermes override patterns; replace every placeholder before using a copied profile. The Hermes
example uses recognizable hardware-based provider names, reserved documentation endpoints, illustrative model mappings,
context-window settings, and `${AI_COMMANDS_ROOT}` command access without exposing an operational host. Operational profiles,
project bindings, provider settings, credentials, and platform implementation-root bindings belong in the consuming
private platform. Run `./ai-profile/validate-example.sh` before publishing the example.

The sanitized human example in `humans/jonathan-example/profile.yml` explicitly lists the profiles its Governor may inspect
and the profile-qualified workflows it may use. These authorizations belong to the human profile rather than the reusable
Governor role or its runtime binding. Profile authorization and workflow authorization are independent: access to a profile
does not implicitly grant access to all workflows in that profile. When an authorized work profile adds or removes a
workflow, update the human allowlist deliberately and run the example validator.

### Example model bindings by inference location

The **platform** runs the agent. The **workspace** is where its tools operate.
The **provider** serves the model. The **connection** determines how the
platform reaches that provider, and **reasoning effort** is a separate model
setting where the platform supports it.

| Dev role | Platform | Workspace | Inference location | Provider and model | Reasoning |
|---|---|---|---|---|---|
| Coder | Pi CLI | Local checkout | Local, on the workstation | Example workstation provider and `example-workstation-coder` | Inherit |
| Reviewer | Pi CLI | Local checkout | Self-hosted remote, on a separate GPU host | Example GPU provider and `example-gpu-reviewer` | Low, if supported |
| Reviewer | Codex App | Local checkout | Managed cloud | OpenAI and `gpt-6.2-sol` | Low |

These rows are illustrative alternatives. Each platform uses its own
configuration format. A local Codex workspace can use cloud inference, and a
local Pi process can use a model on a separate machine.

For self-hosted providers, a role binding can select a provider ID, a named
connection, and a model alias. The provider catalog resolves the connection
to an endpoint and the alias to the exact model ID sent to that endpoint. In
the [example provider catalog](example/local-ai-providers.yml), `local`
selects the LAN endpoint and `remote` selects the external endpoint for the
same self-hosted provider. Both routes reach inference on a separate host.

For a Pi delegation setup that supports inheritance, an inherited binding
uses the calling Pi session’s active provider and exact model ID. This allows
several roles to share one model while each delegated Pi process has its own
conversation. A role can select a different provider and model where the
adapter supports that override. Check that the selected connection is
reachable and that the provider exposes the exact configured model before
using the binding. See the [example with multiple routes per role](example/delegate-model-routing.md) for the proposed configuration shape.

## Command override scopes

Profiles activate portable capabilities by referencing real registered commands. Provider-neutral commands own intent and
policy, while provider commands own mechanics. For example, a profile binds `source-control` to `git` rather than defining
a special `source_control` profile concept:

```yaml
commands:
  - id: source-control
    config: commands/source-control/config.yml
```

The referenced config declares `capability: git`, `registered_command: git`, the provider command path, identity, and
allowed remote policy. Credentials remain outside committed configuration. This follows the same composition model as
`ticket-tracker` selecting Jira or Trello: profile configuration selects and tunes a real command; it does not introduce a
parallel capability schema.

Command configuration may be owned at three scopes:

```text
<profile-id>/commands/<command-id>/
<profile-id>/workflows/<workflow-id>/commands/<command-id>/
<profile-id>/projects/<workflow-id>/<project-id>/commands/<command-id>/
```

- **Profile scope** applies to every use of that command in the selected profile.
- **Workflow scope** applies only while that workflow is active.
- **Project scope** applies only while that exact workflow project is active.

Resolution proceeds from reusable command defaults to profile, workflow, and then project scope. A narrower scope may
override only values the command contract declares overridable; it cannot replace the command's safety rules or execution
ownership. Credentials remain local regardless of scope.

Directory placement describes ownership but does not activate an override by itself. The profile, workflow, or project
configuration must explicitly reference the policy, template, or supported override values. This makes the effective
configuration auditable and prevents an unrelated workflow or project from inheriting a nearby file accidentally.
For destination commands, a workflow may reference a profile-relative override through its active
`destinations[].config` entry; that override applies only to the named destination in that workflow. The command's
profile-wide `commands[].config` remains the default. The command contract defines which values may be overridden.
For a writing workflow, `article_store.project_ref` identifies one registered filesystem project. Each configured
editor and destination references that same project through its workflow-owned override (`editors[].config` or
`destinations[].config`). The project supplies the local path for the active device; an editor vault name and a
destination account URL are separate identities, not substitutes for that path. External file synchronization may
make the same logical archive available on another device with a different local path.
The writing workflow may also set a `destinations[].release_policy` per platform/account. For example,
`time_zone: Etc/UTC`, `max_posts_per_local_day: 1`, and `min_posts_per_local_week: 2` cap Medium releases at
one post per local day while aiming for at least two posts per local week in the public example. Another destination can use
its own values. This is a workflow strategy override, separate from the
provider command config, and does not by itself authorize scheduling. A proposed day must be checked against
verified publication history and any queue before handoff. A profile may also express preferred days or a time
window. The daily cap is only a ceiling, not a requirement to publish daily.
An optional `min_posts_per_local_week` sets a planning target for each Monday–Sunday week in the configured time zone.
The Release Coordinator proposes enough eligible days to reach that target when reviewed articles are available, while
respecting the daily cap and verified queue. An unmet target remains visible; it never waives review or authorizes an
agent to publish. To permit Release Coordinator to schedule an accepted Medium article without a second approval,
set that workflow destination and its command override to `draft-and-schedule`, and set
`release_policy.scheduling` with `enabled: true`, `allowed_role: release-coordinator`,
`requires_human_article_acceptance: true` or `false`, and `per_item_approval_required: false`. With `false`, a complete
independent review of the exact destination draft authorizes native future scheduling without a separate article
acceptance; any enabled listen-through, the publication target, account, eligible slot, and Medium's scheduled-state
read-back remain required.
Set `publication_target: profile-home` in that scheduling policy only when the human has explicitly selected the
configured author's profile as the standing target. Otherwise resolve the target for each article before scheduling.
The profile-wide command default
and other workflows can remain `draft-only`. This permits Medium native future scheduling only; it does not create a
recurring agent trigger or permit immediate publication or submission.
The writing workflow may set `review_preferences.default_template` (relative to `ai-workflows/`) and
`review_preferences.method_emphasis` as profile-owned defaults for independent article review. Emphasis values are
`high`, `normal`, and `low`; the effective article brief may mark a method `not_applicable` with a reason or change
its emphasis for the actual article type. The Reviewer uses the selected template and methods, not a universal
rubric or an aggregate score. These preferences do not grant an agent role or publication authority.
The same `review_preferences` mapping may independently set `listen_through` with `enabled`, an authorized `tts`
command, a catalog `voice_profile`, and `autoplay`. A listen-through setting does not require editorial template or
method defaults. When enabled, Reviewer must offer the exact narrated revision and wait for the author's confirmation
that they listened before release. This is separate from `requires_human_article_acceptance`: a profile may require
listening while allowing a successful independent review to authorize scheduling without editorial acceptance.
The profile-owned `tts` command config may select an `article_audio_subdirectory` and
`article_audio_filename_prefix`. The caller supplies the exact archived article with `--article-file`; each run saves
a distinct WAV under that article's `audio` folder. `default_output_dir` remains optional
for non-article runs.
`listen_through.online_synthesis` may record the human author's approved external `service` and
`default_for_publication_intended_articles: true`. That default covers articles the human intends to publish publicly,
including unpublished review drafts. It is standing authorization for the named service and the prepared narration
text, so Reviewer does not ask for the same consent on every public-intended article. It does not cover private notes,
unrelated metadata, or other content; those still need a separate decision before transmission. Host approval review
may independently block a network action; report that result rather than treating it as a missing human consent.

## Credentials and sensitive configuration

Credentials belong only in the selected profile's local `.creds/` directory. The entire directory is ignored by Git;
do not commit credentials, tokens, private URLs containing secrets, private keys, or populated credential examples. A
profile may describe which credential scope or provider is required, but secret values must remain local.

Operational command configuration also belongs to the selected profile and should be ignored in operational/private
repositories when it contains organization, machine, endpoint, identifier, or credential values. A public example may
show the supported shape only with unmistakably fictional placeholders. Command launchers resolve `commands[].config`
and pass its absolute path as `AI_COMMAND_CONFIG_PATH`; reusable command folders never own operational overrides.

The committed `ai-profile/example/` directory is the deliberate exception for documentation: it may contain complete,
realistic configuration shapes so users can understand and copy them, but every value must be fictional, non-secret,
non-operational, and clearly labeled as an example. A copied operational profile must not be committed. Keep its
`commands/**/config.yml`, `config.yaml`, `config.env`, and `config.conf` files ignored, especially when they contain real
identities, paths, endpoints, account IDs, or credentials.

In domain language, an Agent is the configured work-running instance the operator talks to. A Work Profile supplies that
Agent's defaults, allowed workflow and project context, login method, and app-mode settings.

## Specifications and knowledge

```mermaid
flowchart TD
    Context[Profile, workflow, project, command, or Agent]
    Spec[spec.md]
    Knowledge[knowledge/*.md]
    Contract[Required behavior, constraints, and acceptance]
    Background[Supporting facts, terminology, examples, and guidance]

    Context --> Spec
    Context --> Knowledge
    Spec --> Contract
    Knowledge --> Background
```

Specifications and knowledge are both contextual documents, but they have different authority:

- `spec.md` is normative. It defines what its owner is supposed to do, the constraints it must preserve, and the evidence
  by which its behavior can be accepted.
- `knowledge/*.md` is descriptive. It supplies facts and guidance that help an Agent understand the context, but it does
  not create executable behavior or silently override a specification.

The distinction is not limited to projects. A profile, workflow, project, command, or Agent may conceptually own a
specification, knowledge, or both. Keep each document at the narrowest scope that owns it. More-specific knowledge may
extend broader context; it must not contradict or replace a higher-level contract. When sources disagree, current source
and repository-local instructions remain authoritative, followed by applicable specifications; supplemental knowledge
does not win a conflict merely because it is more specific.

The current typed profile implementation loads explicitly referenced project knowledge. The broader ownership model above
is the convention for extending profiles to workflow-, command-, profile-, or Agent-level knowledge without treating every
Markdown file as an executable command. A UI may present specifications and knowledge together as contextual information,
but it should preserve their labels and authority instead of merging them into one undifferentiated document.

## Workspace projects and external knowledge

Inside a Work Profile, each `workflows[].projects[]` entry references a project definition under the profile's `projects/`
directory. Organize definitions by workflow when that makes ownership clear, for example
`projects/dev/example-service/project.yml`. The referenced file identifies the project folder visible to that workflow,
its canonical path, and, for Git projects, its expected remote. Project configuration belongs in these files rather than
being embedded as a large block in the Work Profile.

The first directory below `projects/` should match the owning workflow ID: `projects/dev/` contains project definitions
used by `dev.workflow.md`, while `projects/financial-insights/` contains definitions used by `financial-insights.workflow.md`. This folder
name is a human-readable organization convention; it does not create the relationship automatically. The explicit `ref`
under that workflow's `projects:` list is the authoritative mapping. A project is available to a workflow only when that
workflow references its definition.

A project may optionally declare profile-owned knowledge that should not or cannot be stored in that repository:

```yaml
# <profile-id>-work-profile.yml
projects:
  - ref: projects/dev/example-service/project.yml

# projects/dev/example-service/project.yml
id: organization/example-service
repo_path: ~/projects/example-workspace/example-service
remote_url: https://example.invalid/organization/example-service.git
knowledge:
  - id: local-development
    kind: instructions
    ref: knowledge/local-development.md
    applies_to: [build, validation]
```

Project paths may be absolute or home-relative with `~/`. Consumers must expand `~/` against the active host user's home
directory before validation or execution. Prefer home-relative paths when the same profile is used on macOS and Linux;
keep task IDs, host IDs, scheduler IDs, credentials, and other runtime state in platform-owned local bindings.

Each project is a directory whose `project.yml` is its entry point. Optional `commands/` and `knowledge/` directories sit
beside it, keeping every project-specific resource inside one ownership boundary. Knowledge references resolve relative
to `project.yml`. Give every knowledge item a stable ID and use optional `applies_to` topics to avoid loading irrelevant
context.

When a workflow selects one exact project for command execution, the host
exports that resolved definition as `AI_PROFILE_PROJECT_FILE`. Commands consume
that single profile-owned `project.yml`; they must not scan or maintain a
project registry under `ai-commands/`. If a workflow exposes multiple projects,
the host or caller must select one before invoking a project-dependent command.

The consuming host reads each referenced knowledge file through the typed project-definition reader and exposes it on the
resolved Project model as `knowledge[]`. Every entry includes its `id`, `kind`, relative `ref`, resolved source path,
`appliesTo` topics, and bounded text content. Consumers should select only entries whose `appliesTo` value matches the
current activity; an empty list means general project knowledge. Missing files, duplicate IDs, malformed lists, oversized
content, and references escaping the project profile directory fail closed while loading the profile.

Knowledge is context, not executable behavior. For example, a project knowledge file may explain which validation tasks
to run and what evidence to inspect, while a registered command remains responsible for executing those tasks. This keeps
organization/project facts in the profile without turning every project into a separate reusable command.

```text
projects/
└── <workflow-id>/
    └── <project-id>/
        ├── project.yml
        ├── commands/
        │   └── <command-id>/
        └── knowledge/
```

Do not put workflow-wide overrides in `projects/<workflow-id>/commands/`; that path is ambiguous with a project named
`commands`. Put them in `workflows/<workflow-id>/commands/`. Everything beneath a project directory is scoped only to that
project unless an explicit configuration reference says otherwise.
Use `kind: instructions` for prose guidance such as build procedures, review conventions, architecture notes, and local
environment knowledge. A knowledge entry is not a registered command and does not create an execution route; executable
work still uses the workflow's existing capabilities and command ownership. Profile-specific command policies and
templates belong at their narrowest applicable command-override scope; workflow-specific resources belong under
`workflows/`.
Knowledge is supplemental: repository-local instructions and current source/build files remain authoritative. Do not put
credentials, tokens, or other secrets in knowledge files. Client-specific knowledge belongs here, never in a reusable
workflow or command.
