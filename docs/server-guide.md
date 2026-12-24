# QRF Agent server guide

[Back to the visual overview](../README.md) · [Default config](../src/main/resources/config.yml) · [Example config](../example-config.yml) · [Staging checklist](https://github.com/whimc/qrf-agent/issues/45)

| I want to… | Start here |
| --- | --- |
| Set up a server or check access | [Installation](#installation) · [Commands](#commands) · [Permissions](#permissions) |
| Customize the guide | [Skins](#skins) · [Movement](#movement) |
| Configure how the guide answers | [Dialogue](#dialogue) · [Providers](#providers) · [Prompts and reference files](#prompts-and-reference-files) |
| Connect destinations or learner data | [Journey](#journey) · [Learner activity](#learner-activity) · [Research records](#research-records) |
| Maintain an older installation | [Legacy features](#legacy-features) |

## Installation

Use a staging server and synthetic accounts for the first run. The agent can write to MySQL even with all language model features turned off.

1. **Choose a compatible Paper server and Java runtime.** The [Maven build](../pom.xml) targets Java 21 and compiles against Paper API 1.21.1. Use the Java version required by your Paper build.
2. **Install Citizens and ProtocolLib.** Both appear under `softdepend` in the [manifest](../src/main/resources/plugin.yml). The [entry point](../src/main/java/edu/whimc/overworld_agent/OverworldAgent.java) disables QRF Agent without Citizens. It also initializes a [ProtocolLib packet listener](../src/main/java/edu/whimc/overworld_agent/dialoguetemplate/SignMenuFactory.java) at startup.
3. **Install one QRF Agent JAR** from [GitHub releases](https://github.com/whimc/qrf-agent/releases) in the server's `plugins/` directory. For a source build, keep the supplied `lib/` directory in place, run `sh mvnw -B -ntp verify` at the repository root and use `target/WHIMC-QRF-Agent-<version>.jar`. Published and local version numbers can differ. See [CI and releases](ci-and-releases.md).
4. **Configure MySQL before starting the plugin.** Copy the [default configuration](../src/main/resources/config.yml) to `plugins/WHIMC-QRF-Agent/config.yml` for a new installation. Set `mysql.host`, `port`, `database`, `username` and `password` in the `mysql` section. Use an existing database and an account that can read, write and migrate the plugin's tables. Keep credentials out of Git. On upgrade, back up the database and plugin data together. The [migration manager](../src/main/java/edu/whimc/overworld_agent/utils/sql/migration/SchemaManager.java) tracks progress in the data folder's `.schema_version` file.
5. **Start with local discussion.** Keep `llm.provider: none`, `llm.use-for-reply: false` and `builder.enabled: false`. Check the server console for dependency, database and migration errors. Give the test player the [chat permission](#permissions). Run `/agent about`, then `/agent chat`. Choose **I want to discuss something**, say hello and type `stop`.

The rest of this guide uses paths relative to `plugins/WHIMC-QRF-Agent/`. Restart after editing `config.yml`. The prompt reload command only refreshes world prompt files.

## Commands

The command root is `/agent`. The alias `/agents` takes the same subcommands. Use the explicit `/agent chat` form to open the menu. The bare root currently passes an empty argument array to a [subcommand handler](../src/main/java/edu/whimc/overworld_agent/commands/AbstractSubCommand.java) that expects a subcommand.

| In-game command | Result |
| --- | --- |
| `/agent chat` | Open the clickable guide menu without a physical NPC. |
| `/agent chat test` · `/agent chat end` | Start or end the separate [provider chat](#dialogue). |
| `/agent spawn player astronaut Nova` | Create a player-shaped guide using a configured skin. |
| `/agent spawn bee Buzz` | Create a hovering guide if the server allows bees and the player has permission. |
| `/agent spawn` | Bring back an owned guide that despawned. An active guide stays in place. A new guide needs an appearance and name. |
| `/agent despawn [player or all]` | Temporarily hide the guide. Omit the target for your own. |
| `/agent reactivate <player or all>` | Respawn guides for online players and restore following. |
| `/agent destroy [player or all]` | Remove a guide. Omit the target for your own. Check the target before removing anyone else's. |
| `/agent skin_type <pack>` | Select the server's active skin pack. Set `agent_type` in the config for startup. |
| `/agent about` | Display the installed plugin's name, version and description. |
| `/agent reload_llm_prompt [world]` | Reload all world prompt files and inspect the result for a world. |
| `/agent rebuilderspawn` · `/assess-habitat <online-player>` | See [legacy features](#legacy-features) before using these commands. |

In this table, `player or all` means a single player name or the literal word `all`. The internal `/oacallback` command handles clickable chat options. Each option belongs to one player and can be used once. Reopen the menu if an option has expired.

## Permissions

Prefix every node in this table with `whimc-agent.agent.`. For example, grant `whimc-agent.agent.chat` for the menu command. This also grants the model test and end commands. Right-clicking an owned guide follows a separate interaction path.

| Node suffix | Default or scope |
| --- | --- |
| `about` | Available to players by default. |
| `chat`, `reactivate`, `skin_type`, `reload_llm_prompt`, `rebuilderspawn` | Operator by default. The builder switch still applies. |
| `spawn`, `spawn.player` | The spawn command and player appearance are enabled by default. |
| `spawn.animal` | Off by default. Also check the configured mob list. |
| `despawn.self`, `destroy.self` | Enabled by default. |
| `despawn.other`, `despawn.all`, `destroy.other`, `destroy.all` | Off by default. Grant only the scope needed. |
| `edit.name`, `edit.skin`, `edit.type` | Off by default. The edit option appears for eligible owners who right-click their guide. |
| `edit.type.animal` | Changing to a mob also requires `edit.type`. |

Operators bypass granular agent checks. Parent grants such as `spawn`, `despawn`, `destroy` and `edit` can include child permissions. Review inherited grants when limiting access. Older `whimc-agent.agents.*` grants use the previous plural namespace. See [permission registration](../src/main/java/edu/whimc/overworld_agent/utils/AgentPermissions.java) and the [command dispatcher](../src/main/java/edu/whimc/overworld_agent/commands/AgentCommand.java).

## Skins

Each player can have one active guide. Use tab completion after `/agent spawn` to see available types. Names may contain spaces. The spawn command truncates names after 25 characters.

| Appearance | Syntax |
| --- | --- |
| Pack skin | `/agent spawn player <skin> <name>` |
| Custom skin | `/agent spawn player --url <https-image-url> [--slim] <name>` |
| Mob | `/agent spawn <mob> <name>` |
| Older skin shorthand | `/agent spawn <skin> <name>` when the first token does not resolve to an entity type |

The default pack is `scientist_casual`. Both that pack and `scientist_stereotype` include `astronaut`, `wmscientist`, `wfscientist`, `bmscientist`, `bfscientist`, `amscientist`, `afscientist`, `hmscientist` and `hfscientist`. Use the exact lowercase key. For a new skin, merge the entry under the chosen pack and replace both placeholders with the matching signed texture values.

```yaml
agent_type: scientist_casual
skins:
  scientist_casual:
    field_scientist:
      signature: "<texture signature>"
      data: "<texture value>"
```

URL skins use Citizens and [MineSkin](https://mineskin.org/) with a direct HTTPS link to a PNG image. `--slim` selects slim arms. Set `agent-spawn.allow-url-skins: false` to disable custom URLs.

Set `agent-mob-types` to a list of living Bukkit entity types. The [type loader](../src/main/java/edu/whimc/overworld_agent/utils/AgentEntityTypes.java) skips unavailable types, always includes `player` and falls back to the built-in list when no configured entries are usable. To prevent mob selection, restrict the animal permissions. The right-click menu offers up to five edits each for name, skin and type per login. Skin edits apply to player models.

## Movement

Citizens uses ground pathfinding for player-shaped guides. During flight or spectator travel, the guide can move beside its owner at matching height. Mob guides hover behind a moving player and settle to one side when the player stops. The guide can catch up by teleporting near its owner. [Journey](#journey) handles a different task, finding a path for the learner to follow.

| Root config key | Shipped value | Effect |
| --- | ---: | --- |
| `agent-player-follow-path-range` | 48 | Ground pathfinding range in blocks |
| `agent-player-follow-margin` | 2.5 | Distance at which following can pause |
| `agent-player-nav-destination-teleport-margin` | -1 | A nonnegative value enables snapping near the last waypoint |
| `agent-player-nav-stationary-ticks` | 1200 | Stationary ticks before a stuck path is canceled |
| `agent-player-air-follow-speed` | 0.45 | Airborne follow speed in blocks per tick |
| `agent-follow-catch-up-distance` / `agent-follow-catch-up-offset` | 16 / 2 | Horizontal catch-up threshold and placement offset in blocks |
| `agent-follow-recovery-interval-seconds` / `agent-follow-recovery-max-vertical` | 10 / 32 | Recovery check interval and vertical separation limit |
| `agent-non-player-hover-height` | 2 | Height above ground in blocks. Zero disables vertical tracking. |
| `agent-non-player-navigator-speed-modifier` | 1.65 | Mob navigator speed multiplier |
| `agent-mob-follow-distance` / `agent-mob-follow-speed` / `agent-mob-follow-stop-distance` | 3.5 / 0.32 / 0.35 | Trail distance, glide speed and stop distance |
| `agent-mob-idle-side-offset` / `agent-mob-idle-settle-speed` | 1.5 / 0.08 | Idle side distance and owner speed threshold |
| `agent-mob-idle-lock-move-blocks` / `agent-mob-idle-stop-distance` | 0.75 / 0.85 | Movement before choosing a new idle spot and stopping radius |
| `agent-mob-follow-path-range` / `agent-mob-follow-margin` | 24 / 3 | Mob navigator range and margin |

The [follow tuning](../src/main/java/edu/whimc/overworld_agent/traits/AgentFollowTuning.java), [recovery logic](../src/main/java/edu/whimc/overworld_agent/traits/AgentFollowCatchUp.java) and [hover behavior](../src/main/java/edu/whimc/overworld_agent/traits/AgentPermanentFlyingTrait.java) explain how these settings interact.

## Dialogue

Right-click your own guide or run `/agent chat`. Open chat with **T** and click an underlined option. The menu labels are configurable under `template-gui.text`. Choose **That's all for now** to close the main menu.

| Option | What the server does |
| --- | --- |
| **I want to discuss something** | Routes subsequent chat lines to the agent. Type `stop` or `exit` to resume public chat. |
| **Look at this!** | Builds a text summary of the player's position, biome, light, blocks, regions and nearby destinations. With model replies enabled, asks for a short scientific comment. The local fallback asks what the learner notices. Set `template-gui.show-look-at-this: false` to hide it. |
| **Can you show me something cool?** | Opens [Journey guidance](#journey) when available. |
| **I want to see my science scores!** | Requests a Student Feedback session when possible and runs `/progress` as the player. That command needs a matching plugin and permission. |
| **I want to edit my agent** | Appears on an owned physical guide subject to edit permissions and remaining edits. |

**Local discussion.** The [bundled PMML model](../src/main/resources/model.pmml) runs through [PMML4s](../src/main/java/edu/whimc/overworld_agent/dialoguetemplate/models/Chatbot.java). A confidence above 0.5 selects a matching `prompts` row. Low confidence or a missing row uses the unknown prompt, label `-2`. Keep the numeric labels aligned when replacing the model. Templates can insert `{NAME}`, `{PLANET}` and the owned guide's `{AGENT}` name.

A science intent can dispatch a configured command from [Science Tools](https://github.com/whimc/Science-Tools) as the player. The tool supplies the visible measurement. The quest branch reads active quest descriptions through [Quests](https://github.com/PikaMug/Quests). The NPC branch can list spawned characters in the current world. The observation prompt points players to `/observe`. Install the relevant integrations and check permissions for these paths. Scene and directions requests bypass predicted science commands.

**Model replies.** For menu discussion, both `llm.use-for-reply: true` and a configured provider are needed. Local intent recognition still runs. The server requests replies on a worker thread and keeps the local fallback if the request fails.

**Provider chat.** `/agent chat test` starts a separate session with a configured provider even when `llm.use-for-reply` is false. It intercepts chat, echoes the player's message privately and can include nearby NPCs. Use `stop`, `exit`, `quit` or `/agent chat end` to finish. Use the menu discussion for Journey actions.

Both chat paths limit prompt history to five exchanges from the last five minutes in the current world visit. A world change clears that history and discards late replies. Discussion can continue across the transition. [Stored research records](#research-records) have a separate lifetime.

## Providers

Choose one provider in the existing `llm` section. The [provider factory](../src/main/java/edu/whimc/overworld_agent/dialoguetemplate/models/llm/LlmProviderFactory.java) uses the following built-in model names when `llm.model` is blank. Select a model your endpoint currently serves.

| `llm.provider` | Authentication | Built-in model |
| --- | --- | --- |
| `none` (default) | No model request | — |
| `openai` | API key | `gpt-4o-mini` |
| `gemini` | API key | `gemini-1.5-flash` |
| `openai_compatible` | Optional key for a compatible server | `llama3.2` |

For a hosted model, make the key available to the Paper process and allow outbound HTTPS. `api-key-env` takes the name of the environment variable. When set, it overrides `api-key` even if the variable is missing. The default request timeout is 60 seconds under `llm.request-timeout-seconds`.

**OpenAI example**

```yaml
llm:
  provider: openai
  api-key-env: OPENAI_API_KEY
  model: "<available model ID>"
  use-for-reply: true
```

**Gemini example**

```yaml
llm:
  provider: gemini
  api-key-env: GEMINI_API_KEY
  model: "<available model ID>"
  use-for-reply: true
```

**Local example** using a compatible chat completions endpoint such as [Ollama](https://ollama.com/). The host address must be reachable from the Paper process.

```yaml
llm:
  provider: openai_compatible
  base-url: http://127.0.0.1:11434/v1
  model: llama3.2
  use-for-reply: true
```

<details>
<summary>Register a provider from another plugin</summary>

Implement [LlmProvider](../src/main/java/edu/whimc/overworld_agent/dialoguetemplate/models/LlmProvider.java). Return readiness from `isConfigured()` and a plain-text reply from `complete(String systemPrompt, String userMessage)`. Apply timeouts and rate limits in your implementation. Use your plugin's load order to run after QRF Agent enables.

```java
var plugin = Bukkit.getPluginManager().getPlugin("WHIMC-QRF-Agent");
if (plugin instanceof OverworldAgent agent && agent.isEnabled()) {
    agent.setLlmProvider(new YourLlmProvider());
}
```

</details>

## Prompts and reference files

The plugin installs [default.yml](../src/main/resources/world-prompts/default.yml) and [colder.yml](../src/main/resources/world-prompts/colder.yml) in `world-prompts/`. A file can specify one `world`, multiple `worlds`, or use the filename stem. A matching world file wins, followed by `default.yml`, then `llm.system-prompt` in the main config.

To share lesson notes among several linked worlds, add a file such as `world-prompts/colder.yml` and put the notes in `llm-context/colder/`.

```yaml
worlds: [ColderStrip, ColderHot, ColderCold]
prompt: |
  Ask learners to compare the light and temperature in each region.
  Ask what they measured before suggesting an explanation.
rag-directory: llm-context/colder
```

* A world or default prompt file uses its own `rag-directory`, even with `llm.rag.enabled: false`. Without that key it uses the prompt alone.
* The global `llm.context-directory` (default `llm-context`) applies only on the `llm.system-prompt` fallback with `llm.rag.enabled: true`.
* Reference material consists of bounded file excerpts. The shipped limits under `llm.rag` are `max-total-chars: 12000`, `max-file-chars: 4000` and `max-directory-depth: 6`. The default `include-extensions` list covers TXT, Markdown, DOC, DOCX, YML and YAML. Review material before sending it to a provider.

Run `/agent reload_llm_prompt ColderHot` to inspect the selection. The console logs provider settings, world bindings and file names at startup and prompt reload. `llm.debug-log: true` adds per-request diagnostics. See the [file reference guide](llm-rag.md) for parsing, NPC YAML summaries and troubleshooting.

## Journey

Install [QRF-Journey](https://github.com/whimc/QRF-Journey) under its runtime plugin name `Journey`. Use a test account that can access the intended public waypoints. Verify the destination has a unique label and a working server waypoint.

* **Menu.** With `template-gui.show-guidance: true`, the menu offers up to three nearest `poi-*` or `npc-*` destinations in the current world. If none qualify, it asks for a destination in chat.
* **Discussion.** Ask “How do I get to the Wind Turbine?” when that destination exists. Both local and model discussion require an explicit English directions request naming one unambiguous catalog label or ID. A place mention, refusal or scene comment cannot initiate a search.
* **Model confirmation.** `llm.journey-actions.enabled` defaults to true and `llm.journey-actions.max-destinations` to 60. A hidden `JOURNEY:<name_id>` line can confirm a requested destination. A conflicting or unknown ID cancels the action. An explicit matching request can work without a directive.

The server asks Journey to search for a path. A successful route can show a trail. Journey controls its timeout and status messages. The API can report a failed search and suggest another choice. A canceled or superseded request stays silent. The command fallback confirms only that the command was accepted.

| Key under `journey` | Default | Use |
| --- | --- | --- |
| `dispatch-command` | `auto` | Try the API first, then fall back to `/journey server waypoint <name_id>`. Set `command` to force the command path. |
| `journey-command-root` / `journeyto-command-root` | `journey` / `jt` | Match the installed command names. |
| `linked-world-prefix` / `linked-world-min-siblings` | Empty / 2 | Override linked-world detection or change the minimum number of related worlds. |
| `include-poi-regions` / `poi-region-prefix` | `true` / `poi-` | Include matching region IDs in destination discovery. |
| `poi-source` / `worldguard-table-prefix` | `both` / `rg_` | Choose `worldguard`, `database` or `both`. SQL discovery uses the configured prefix. |
| `debug-log` | `false` | Log destination and world resolution details. |

The other dispatch settings select command forms for the fallback path. `server_waypoint` uses an ID, `server_waypoint_display` uses a display name when available, and `journeyto_scoped` or `journeyto_plain` use the alternate command. If `/jt` reports duplicate keys across scopes, return to `auto` and check the waypoint and NPC names. See [destination matching](../src/main/java/edu/whimc/overworld_agent/dialoguetemplate/JourneyLlmBridge.java) and [navigation handling](../src/main/java/edu/whimc/overworld_agent/dialoguetemplate/JourneyNavigationHelper.java).

## Learner activity

Review what may leave the server before enabling a provider. Menu discussion and provider chat can draw on a shared MySQL database. The [activity context](llm-rag.md#learner-activity-context) includes the player's live location and summaries of available records. It is off by default. This example enables activity while excluding nearby peer observations.

```yaml
llm:
  activity-context:
    enabled: true
    include-peer-observations: false
```

| Source table | Controls under `llm.activity-context` and their defaults |
| --- | --- |
| `whimc_progress` | `include-progress: true` adds saved component scores and the age of the scored session. |
| `whimc_sciencetools` | `max-science-tools: 12` and `science-tools-lookback-ms: 86400000` cover the past 24 hours. Zero removes the time limit. Older logins on a shared account can appear. |
| `whimc_player_positions` | `position-lookback-ms: 900000` and `position-row-limit: 200` summarize 15 minutes of biomes and frequently visited areas. The reader accepts seconds or milliseconds. |
| `whimc_observations` | `max-own-observations: 10` limits personal notes. When activity context is on, `include-peer-observations: true` includes up to `max-peer-observations: 10` public notes within `nearby-observation-radius: 80` blocks. |

**Nearby NPCs** have a separate switch for `/agent chat test`. The default `llm.npc-context.enabled: true` includes up to three spawned Citizens NPCs within 25 blocks in the same world. Set `llm.npc-context.max-items` and `llm.npc-context.radius` to change those limits. This context can include NPC names, traits, assigned players, coordinates and distances.

## Research records

A private in-game message can still be stored in MySQL. Menu discussion records use `dialogue_discussion`. Local turns identify the provider as `pmml`. Model records can contain prompt content, learner messages, responses, context, timing and errors. Review what the configured endpoint receives, who can read the database and logs, and how long records are retained. Use synthetic examples in public bug reports.

| Table | Contents |
| --- | --- |
| `whimc_agent_chat_conversations` | Conversation, account, session, world and agent metadata |
| `whimc_agent_chat_turns` | Turn sequence, player and agent text, provider, model, timing and status |
| `whimc_agent_chat_context_items` | Context attached to interactive turns, such as nearby NPCs and learner activity |
| `whimc_agent_chat_events` | Request and response details, failures and Journey dispatch events |
| `whimc_agent_chat_retrieved_chunks` | Reserved for reference chunk metadata |
| `whimc_agents`, `whimc_dialog_science`, `whimc_dialogue_interaction` | Guide changes, science enquiries and responses, and interactions that can include player names, worlds and coordinates |
| `whimc_build_templates`, `whimc_dialogue_builder_interaction` | Legacy template metadata and builder interactions |

The console logs Journey dispatches by `source` and `destination_id`. Sources include `menu`, `directive` and `text_match`. Discussion records include a `journey_dispatch` event for an attempt. Menu clicks keep the Guidance interaction. Check the separate search result to establish whether Journey found a route.

[Migration 8](../src/main/java/edu/whimc/overworld_agent/utils/sql/migration/schemas/Schema_8.java) introduces the chat tables. [Migration 9](../src/main/java/edu/whimc/overworld_agent/utils/sql/migration/schemas/Schema_9.java) updates Unicode handling. See [Queryer](../src/main/java/edu/whimc/overworld_agent/utils/sql/Queryer.java) for the storage and activity queries.

## Legacy features

**Keep `builder.enabled: false` on shared worlds.** Template replay changes blocks. [Issue #43](https://github.com/whimc/qrf-agent/issues/43) tracks risks including replay bounds and missing block state. If investigating this feature, use a disposable world with test accounts.

* The switch gates **I want to build something!** and `/agent rebuilderspawn`. The older separate `chat_type` command has been retired. The legacy menu offers start, cancel, finish, replay and delete actions. An unfinished template can survive menu navigation. Operators can demonstrate a stored template by row ID or reset templates. Physical builders can stay or resume following.
* [BuildTemplate](../src/main/java/edu/whimc/overworld_agent/dialoguetemplate/models/BuildTemplate.java) uses CoreProtect history. [RebuildRunnable](../src/main/java/edu/whimc/overworld_agent/dialoguetemplate/runnables/RebuildRunnable.java) applies translated materials or air. The saved metadata cannot guarantee accurate orientation, head textures or destination safety.
* The [legacy habitat command](../src/main/java/edu/whimc/overworld_agent/commands/HabitatAssessCommand.java) is registered separately from the builder switch. It takes an online player's name, logs an interaction and looks for the first WorldGuard region in the current world listing that player as a member. It emits a `BuildAssessEvent` for an external listener. The historical path used [Habitat-Assesser](https://github.com/whimc/Habitat-Assesser), a socket relay and [ML-API](https://github.com/whimc/Habitat-Assesser/tree/main/ML-API). The [Mars assessor findings](mars-habitat-validation.md) describe a separate experimental replacement.
* The earlier SpeechReceiver input and the old tool-measurement and route-walking event handlers are inactive in [Dialogue](../src/main/java/edu/whimc/overworld_agent/dialoguetemplate/Dialogue.java). HolographicDisplays appears in the manifest. These declarations alone do not enable voice input, tool readouts or a holographic guide.
