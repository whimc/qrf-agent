# QRF Agent illustration credits

[Return to the guide](../../README.md)

The [coastal field trip](coast-guide.svg), [wind turbine comparison](turbine.svg), [plugin map](connections.svg), [Mars habitat cutaway](habitat.svg) and [camera concept](learner-camera.svg) are original SVG illustrations for this guide. The coast and Mars scenes share the same suit, greenhouse plants and gold markers. In the coastal scene, plugin map and camera concept, the learner wears orange and the astronaut guide wears teal. The golden trail illustrates wayfinding.

## How the connections work

1. **In the game.** Paper supplies the player’s world and position, biome, blocks and light. Citizens provides the guide and other characters. ProtocolLib supports sign input. WorldGuard supplies regions, QRF-Journey supplies destinations and searches for routes, and Quests supplies active quest descriptions.
2. **Local replies.** The bundled PMML classifier matches a question to a written response or an action. The agent can run a Science Tools command, open Student Feedback’s `/progress` or ask Journey to find a route. These actions work independently of the optional learner context.
3. **Optional model.** A configured OpenAI, Gemini or OpenAI-compatible endpoint can receive the message, a world prompt, lesson notes and up to five recent exchanges from the last five minutes of this world visit. **Look at this!** adds scene clues. The separate `/agent chat test` mode can include nearby Citizens characters.
4. **Optional learner context.** This setting is off by default. When enabled, the plugin can read Science Tools measurements, the learner’s own and nearby public Observations, Position Tracker summaries of places and biomes, and saved Student Feedback scores from shared MySQL tables. Each source has [limits and settings](../server-guide.md#learner-activity).
5. **Research records.** MySQL can also receive messages, responses and action events even when replies are local. Review [data collection](../server-guide.md#research-records) separately from the settings for context sent to a model.

The lower strip separates three features from everyday discussion. CoreProtect supplied block history for the paused template builder. The legacy Habitat-Assesser bridge forwarded assessment events to an external service. The experimental Mars assessor uses HeadDatabase to interpret placed heads. The [technical map](../contributor-review/relationship-map.md) also covers indirect dependencies such as WorldEdit and DecentHolograms, and inactive integrations such as SpeechReceiver.

## Game screenshots

The two game screenshots come from WHIMC’s teaching materials. Both show world landmarks. The classroom questions in the README are examples, and the depicted characters and objects belong to the worlds.

| Screenshot | WHIMC source |
| --- | --- |
| [Two Moons](two-moons.png) | *8. Two Moons Guide*, embedded image 10 |
| [Kepler](kepler.png) | *11. Kepler Guide*, embedded image 6 |

See the [WHIMC teacher guides](https://whimcproject.web.illinois.edu/education-research/teacherguide/) for teaching activities. Minecraft and its game assets belong to their respective owners. This is an unofficial educational project with no affiliation with or endorsement by Mojang or Microsoft. See the repository’s [licensing notes](../../LICENSING.md) for the scope of the software license.
