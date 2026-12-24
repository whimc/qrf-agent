# What must keep working

**Keep the first trial outside the live WorldGuard manager.** Read candidate shapes as local geometry. Joining a registered region to a lesson can be useful, but registering a new region creates observable enter and leave events. Even a region with no visible effects could add a record to someone's movement history.

[Existing context](existing-context.json) is a read-only inventory. It holds all 69 WorldGuard entries across the four local worlds, 100 Citizens positions, 17 portal triggers, 16 destination records, selected quest stages and permission presets. Each Citizens world ID matches the corresponding local `uid.dat`. Source lines, selected file hashes and sampled blocks support a second review. Owner and member counts replace identities. This inventory cannot restore a server.

## Preserve these boundaries and effects

All four region files have **no declared parents**. The only nonzero priority is Warm `vent-2` at 3. Keep educational nesting and label ranking in the atlas. Never change a flag priority or assign a WorldGuard parent to make one label win. Refer to the exact UUID and region ID together.

| Existing scope | What to check before and after any staging trial |
| --- | --- |
| NoMoon | `perimeter` denies exit at the box spanning X −432…417, Y 28…130, Z −434…292. A pin beyond the wall gives no authority to cross. `ocean` spans the same XZ from Y 36…62, including the underground agent room. It cannot establish that someone is swimming. |
| Outpost | Keep the overlapping `nomoon_house` cuboid and `nomoon-greenhouse` polygon intact. Verify the Y 74 doorway, adjoining floor, crops, interior measurements and the five `interact: deny` fixtures including the desk. Preserve global restrictions including flight, trampling and frame rotation. |
| Tilted Earth | Each `perimeter` denies exit at X −20…478, Y −20…240, Z −880…474. Warm and Frozen also explicitly allow interaction there. Melting lacks that explicit allowance. Keep global flags, Warm egg protection, all helicopter interaction restrictions and Frozen ice protection. Two saved bears, Frozen #175 and Melting #181, lie west of the perimeter. Do not offer them as reachable targets. |
| Tower and ocean | The tower interior occupies X 397…406, Z −456…−449 with Y 81…84 in Warm, 89…92 in Frozen and 87…90 in Melting. Test each floor independently. Keep the ten healing vents per season and the warmer-water regions. In each season `ocean-warmer` and vents 6, 7, 8 and 9 have crossing polygon edges. The inventory lists the crossing segments. Preserve point order and compare with actual WorldGuard containment. |
| Time tunnel and Hub | Melting's `timetraveltunnel` lies outside its perimeter. Keep `exit: deny`, slow falling and speed. In **Warm**, X 188…191, Y 82…85, Z 179 enters `sidequest-clear` and is configured to quit *Measuring Migrations*. This happens one block before the Hub threshold. Use a disposable staging quest, never an active camper's progress. |

## Check actions independently

- **NoMoon.** In `plugins/Quests/storage/quests.yml`, `custom11` stage 3 checks talk with Carl #108. Its text also mentions Tanya. Tanya #109 has a right-click quest grant in `plugins/Citizens/saves.yml`. Her `custom12` requires an observation and can award the observer group. Kwali #193 describes the turbine. A room answer never grants conversation, observation or group credit.
- **Agent selection.** Nine Y 58 Citizens records have right-click agent spawn commands. `AIchoice` is a configured destination without an incoming link in the reviewed portal file. The room's `AIchoice2nomoon` portal leads to the surface. The Y 75 Scientist #671 has follow and expert-agent traits. Exclude it as a fixed landmark. The only saved command blocks found in these four worlds concern item displays at (−6, 74, 8) and (−61, 82, −16). Preserve them and test the original interactions on staging.
- **Seasons.** `custom11` stage 5 checks proximity to the Warm landing. Clara #154 gives `custom14`, with a hypothesis observation and six ordered rabbit and bear stops, each with a reach radius of 8 and an observation. Quest checks remain independent of atlas boundaries. `custom34` starts with Zoologist #216 and requires talking to #206 and #208. Only Warm has those two researchers. The other seasons have placeholders. The local shared prompt `world-prompts/tilted.yml` line 48 places the herpetologist at X −95, while Citizens #206 is at X 400.017 in Warm. Stage 2 pairs “shore inlet” with the high bird location and “mountain roost” with the low salamander location. Ask staff to resolve both conflicts before giving directions. Leave the original strings unchanged.

## Check access and actual arrival

The supplied portal records omit a permission field for these triggers. Local `commands.yml` aliases can change them. These are possible assignments, without evidence of which mode is active.

| Portal | `lock` | `unlock` | `tour` |
| --- | --- | --- | --- |
| Hub → NoMoon | engineer | initiate | none |
| NoMoon → Hub | engineer | observer | none |
| Warm → Hub | engineer | none | none |
| Hub → Warm | unchanged | unchanged | none |

Check the effective `whimc-portals.entry.<suffix>` permission and actual camp rules before suggesting a transfer. Local Multiverse enforces game mode, with survival in Warm and adventure in the other three. Its `enforce-access` setting is false. Test with camper permissions and without operator bypass. Never use a permission-changing alias to probe access.

The local WHIMC-Portals 2.9.1 classes `Portal.inPortal`, `PortalEnterListener.onMove` and `Destination.teleport` show inclusive trigger blocks, permission and destination checks, and a discarded teleport result. A sound or particle effect cannot confirm arrival. Compare the actual post-transfer world and feet with the verified target. A plain location lookup can say where the player stands. Only a confirmed event can assert a transfer.

All three seasonal routes first enter a shaft in Melting near X −1009, Z 434. Treat the entire shaft as transit. Barrier blocks sit beneath the Y 231 and Y 84 samples. The Y 299 sample has air below it. The preview.2 documentation pairs each jump platform with the gateway below it. Verify the sequence on staging. Test how the player continues and whether the final snow layer or slab changes the feet block. The Frozen → Melting final hop stays in Melting. A world-change listener alone misses it. Keep scripted directions disabled until independently verified. Inspect helicopter returns separately, including the switch from swimming to ice. Never substitute a Multiverse spawn for a portal destination.

## Staging and rollback

1. **Capture a baseline.** Use an isolated copy with test accounts, external logging and production data connections disconnected. Check UUIDs, chunk versions, portals and public waypoint rows against the intended deployment. Preserve the full original region stores, plugin versions, settings, mappings, fields and scripts securely outside the plugin directory. Record matching source hashes and expected outcomes before changing anything.
2. **Gate registration.** Local WHIMC-PositionTracker 3.2.9 `RegionEnterLeaveListener.onRegionChange` queues a `RegionEntry` containing the region and player identifiers. WHIMC-Container-Tracker 1.4.0 `InventoryCloseListener` passes applicable IDs to inventory storage. Keep atlas-only shapes unregistered. Before adding even an approved goal to WorldGuard, demonstrate that new IDs and scene responses cannot enter participant logs, event buffers, stored prompts or dashboards. If that cannot be demonstrated, keep the shapes detached and withhold any dependent route.
3. **Compare effective behavior.** For any separately authorized staging addition use a new, collision-checked ID outside the agent's automatic POI prefix. Leave owners, members and parent empty. Review low priority and only `passthrough: allow` as a candidate. Empty flags alone can introduce membership-based protection. WorldGuard 7.0.21 `FlagValueCalculator` handles passthrough specially. Verify build, use, entry, exit, item, effect and command behavior for member and nonmember accounts on both sides of each boundary. Local ScienceTools 3.4.3 `ScienceTool.getRegionMeasurement` selects the highest priority configured match and retains the first tie. Compare measurements at overlapping regions under the same conditions. Stop on any difference. Never replace an active region file with an additive proposal.
4. **Withdraw in reverse order.** Disable the scene handler and new route choices, end test trips with old snapshots, restore the previous Journey configuration, fields and single plugin JAR, and restart the isolated server for transit changes. Remove only recorded additions whose definitions still match the trial manifest. If a definition changed, reconcile it against the baseline before removal. Restore the complete saved region store only on an isolated stopped copy with no later edits. Recheck original IDs, geometry, permissions, effects, quests, measurements and portal destinations. Verify that old point guidance behaves as before and withhold any out-of-bounds fallback. Discard the isolated test state. No database migration or production change is required for this review.
