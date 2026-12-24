# QRF Agent

A Minecraft science guide for [WHIMC](https://whimcproject.web.illinois.edu/). Bring a sidekick along as you explore, ask about the world around you, take measurements and find a trail to the next investigation.

![A player in orange meets an astronaut guide in teal, measures wind at a pier and follows a golden trail to a greenhouse.](docs/images/coast-guide.svg)

[Play](#meet-your-guide) · [Connected plugins](#connected-plugins) · [Paused features](#paused-and-legacy-features) · [Work in progress](#work-in-progress) · [Server guide](docs/server-guide.md) · [Download](https://github.com/whimc/qrf-agent/releases/latest)

## Meet your guide

**Available in [v3.3.37](https://github.com/whimc/qrf-agent/releases/tag/v3.3.37).** The options you see depend on the server’s plugins, settings and permissions.

1. **Open the menu.** Right-click your guide or run `/agent chat` without one. On WHIMC servers with a selection room, use `/destination teleport AIchoice` and right-click the guide you want.
2. **Open chat with T** and click an underlined option. Choose **I want to discuss something** to keep asking questions. Type `stop` or `exit` to return to public chat.
3. **Try another option.** Right-click again or reopen `/agent chat`. Menu links work once and expire when you change worlds or log out.

To bring an astronaut along, try `/agent spawn player astronaut Nova`. You can have one guide at a time. Animal guides and changes to a guide’s name, skin or type need [permission](docs/server-guide.md#permissions).

## One wind turbine, three choices

![Look at this uses the local scene. Asking what powers a turbine stays in discussion. Asking to go to the Wind Turbine requests a Journey search.](docs/images/turbine.svg)

* **Look at this!** The agent checks nearby blocks, light and biome, plus regions and landmarks when available. It uses game data without taking a picture. With a language model enabled, it can offer a science comment. Otherwise it asks what you notice.
* **Discuss a question.** The built-in classifier matches familiar questions to written responses or science tools. Servers can add a [local or hosted model](docs/server-guide.md#providers) and [world-specific lesson notes](docs/llm-rag.md). Changing worlds clears the short conversation history.
* **Find a destination.** Choose **Can you show me something cool?** for up to three nearby places, or ask for directions to one named destination. [Journey](docs/server-guide.md#journey) searches for a path. If a trail appears, follow it on foot. Mentioning a place in conversation won’t start a search.

### Try it in two WHIMC worlds

<table>
  <tr>
    <th width="50%">Two Moons</th>
    <th width="50%">Kepler</th>
  </tr>
  <tr>
    <td><img width="100%" src="docs/images/two-moons.png" alt="The Lluna astronaut stands by a portal, with lava and another moon on the horizon."></td>
    <td><img width="100%" src="docs/images/kepler.png" alt="A wheeled sampling robot among red blocks and vegetation in the Kepler forest."></td>
  </tr>
  <tr>
    <td valign="top"><strong>Look for evidence.</strong> Talk to the astronaut on Lluna. What signs of volcanic activity can you see? Record an observation with <code>/observe</code>.</td>
    <td valign="top"><strong>Plan a measurement.</strong> The rover collects biological samples. Which conditions would you measure at each site? Try an atmosphere reading.</td>
  </tr>
</table>

*In-game scenes from the [WHIMC teacher guides](https://whimcproject.web.illinois.edu/education-research/teacherguide/). The questions are classroom examples.*

## Connected plugins

![QRF Agent connects live Minecraft features to local replies or an optional language model. Learner context from shared MySQL tables is off by default. Research logging, paused features and the Mars preview appear separately.](docs/images/connections.svg)

[Open the full-size diagram](docs/images/connections.svg) · [Read the text description](docs/images/README.md#how-the-connections-work) · [Explore the technical map](docs/contributor-review/relationship-map.md)

| What you can do | What makes it work |
| --- | --- |
| Bring a guide along | [Citizens](https://github.com/CitizensDev/Citizens2) manages the characters. Player-shaped guides walk and animal guides hover. [ProtocolLib](https://github.com/dmulloy2/ProtocolLib) supports the sign input menu. [Movement settings](docs/server-guide.md#movement) |
| Explore and navigate | [QRF-Journey](https://github.com/whimc/QRF-Journey) supplies destinations and route searches. [WorldGuard](https://github.com/EngineHub/WorldGuard) can identify regions and points of interest. |
| Check a measurement or a quest | [Science Tools](https://github.com/whimc/Science-Tools) handles measurements such as airflow and gravity. [Quests](https://github.com/PikaMug/Quests) supplies active quest descriptions. The guide can also list characters in the current world. |
| Record observations and see progress | [Observations](https://github.com/whimc/Observations) provides `/observe`. **I want to see my science scores!** opens `/progress` through [Student Feedback](https://github.com/whimc/Student-Feedback). |
| Discuss recent work | Optional [learner context](docs/server-guide.md#learner-activity) combines [Position Tracker](https://github.com/whimc/Position-Tracker) movement summaries, readings, observations and saved scores from shared MySQL tables. Scores can come from a previous session. |

**For educators and researchers.** The plugin can [record conversations in MySQL](docs/server-guide.md#research-records) even with local replies. Enabling a provider can send messages and selected context, including nearby public observations, to that provider. Review those settings before a class. The separate `/agent chat test` command starts a [provider session](docs/server-guide.md#dialogue) without a physical guide.

## Paused and legacy features

| Feature | Status |
| --- | --- |
| Template recording and replay | **Paused.** Keep `builder.enabled: false`. The old builder records templates, replays [CoreProtect](https://github.com/PlayPro/CoreProtect) history and supports demos. It can change the wrong blocks or lose block state. [Known problems and fixes needed](https://github.com/whimc/qrf-agent/issues/43) |
| Original habitat assessment | **Legacy.** The separately registered `/assess-habitat <online-player>` command looks up WorldGuard membership and emits an event. The [Habitat-Assesser](https://github.com/whimc/Habitat-Assesser) bridge needed a socket service and [external ML API](https://github.com/whimc/Habitat-Assesser/tree/main/ML-API) to return feedback. |
| Earlier agent designs | **Retired or inactive.** QRF Agent grew out of Overworld-Agent. Earlier versions explored voice input, listening for tool readings and having the guide walk a route. The separate builder mode moved into the optional menu. [Legacy commands and code](docs/server-guide.md#legacy-features) |

## Work in progress

### Mars habitat assessment · experimental

![Concept drawing of two players building a Mars habitat. Callouts ask whether both airlock doors can open together, whether the roof narrows and what flows through the pipes.](docs/images/habitat.svg)

The local prototype checks enclosed rooms, possible airlocks, openings to the outside, large spaces, rounded walls, domes, corners and tubes. It looks for equipment clues in signs and [HeadDatabase](https://www.spigotmc.org/resources/head-database.14280/) textures. If a pipe leads to a tank, the agent can ask what it carries. A student might explain how their oxygen supply reaches each room.

The prototype estimates base boundaries and gives each builder feedback on two scores, building and collaboration. It distinguishes working nearby, editing the same section and changing another builder’s block. Teachers can review the evidence and opt into local records with per-login codes. Sustained visits and unusual bursts of copper golem activity prompt questions without deducting points. [Historical findings and scoring limits](docs/mars-habitat-validation.md) explain why marked plots and teacher review still matter. These tools are outside v3.3.37.

### Learner camera · proposed

![Camera concept. A learner in orange photographs a turbine, reviews the image and chooses Cancel, Retake or Send. The astronaut in teal asks about measuring wind behind the greenhouse.](docs/images/learner-camera.svg)

Pick up a camera, frame something puzzling and decide whether to share the picture. You could ask a question or send the photo alone. Your guide would reply privately with a detail it noticed and a way to investigate, drawing on the scene, your recent measurements and relevant reading. You wouldn’t need to write an observation.

The proposal uses an optional Minecraft client mod to capture your view. It would work without [Photographer](https://github.com/whimc/Photographer)’s spectator account or Python script. [How the camera would work](docs/learner-camera.md) · [Feature plan and tests #48](https://github.com/whimc/qrf-agent/issues/48)

### Ideas under review

* **Science prompts for specific places.** Help the agent distinguish a greenhouse from the larger building around it and recognize seasonal sites without an active trip. [No Moon and Tilted Earth review](https://github.com/whimc/qrf-agent/issues/41) · [Illustrated scene atlas](https://github.com/whimc/qrf-agent/pull/42)
* **Camp and solo guidance.** Decide when a landmark hint, a trail or a group meeting point is useful. [Planning questions](https://github.com/whimc/qrf-agent/issues/40)
* **Builder preview.** One proposal is an overlay inspired by [Litematica](https://modrinth.com/mod/litematica) showing where a template would go before any blocks change. No overlay ships with the plugin.

## Run a server or contribute

Start with a compatible Paper server, Citizens, ProtocolLib and MySQL. The plugin targets Java 21. The default discussion mode runs locally. For a source build, run `sh mvnw -B -ntp verify`.

* [Install and configure](docs/server-guide.md#installation) · [Commands](docs/server-guide.md#commands) · [Permissions](docs/server-guide.md#permissions) · [Skins](docs/server-guide.md#skins) · [Example configuration](example-config.yml)
* [Human testing checklist](https://github.com/whimc/qrf-agent/issues/45) · [Build and release process](docs/ci-and-releases.md)
* [Quick Red Fox research](https://whimcproject.web.illinois.edu/qrf/) · [Contributing](CONTRIBUTING.md) · [License](LICENSE) · [Artwork and screenshot credits](docs/images/README.md)
