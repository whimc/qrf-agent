# WHIMC scene atlas · staff review

[Open the interactive atlas](index.html) · [Print the 28 map sheets](maps/print.html) · [Walk checklist](walk-checklist.md) · [Machine-readable catalog](atlas.json)

**On GitHub** · [Track review decisions in issue #41](https://github.com/whimc/qrf-agent/issues/41). Download the raw `index.html` file and open it locally to explore the self-contained viewer. For printing, keep the entire `maps` folder together and open `maps/print.html`.

**49 candidate contexts, four world UUIDs and no approved routes.** The first pass covers the four No Moon coasts, the valley core, the Welcome Center and greenhouse, power control, the underground gallery, selected Tilted Earth animal sites, tower floors, platforms and all three seasonal transitions. It deliberately leaves gaps. These are proposals based on a local save. Nothing has been installed, registered or tested in a running world.

A camper can be in the greenhouse, inside the Welcome Center, in the sheltered valley. The physical answer is the greenhouse. The lesson can be how shelter affects plant growth. The same evidence cannot establish that the camper clicked Tanya, made an observation or completed a task.

## Review in ten minutes

1. Open [the coast overview](maps/plate-01.svg). Compare the four orange pins to the brown soil and green interior. Look at [the south close-up](maps/plate-27.svg) before deciding what counts as seeing a coast.
2. In [the Welcome Center](maps/plate-02.svg), follow the plates through the paired doors. Compare the greenhouse with [Kwali’s work area](maps/plate-03.svg). In the interactive atlas select an area for its full evidence, guide reference and field check. The pointer inspects X/Z footprints. Only samples and reference pins supply a specific Y. No location is sent to a server.
3. Compare the [Warm inlet](maps/plate-07.svg) with [the same X/Z in Melting](maps/plate-18.svg). Check the [bear chamber](maps/plate-14.svg) and [opening above](maps/plate-15.svg). The [shaft section](maps/plate-28.svg) shows how a participant can be in a Melting world file during a transfer to Frozen.
4. Use the [walk checklist](walk-checklist.md) to record corrections by site. Check access, actions, hazards and protections separately with the server lead. Do not collect camper names, histories or chat transcripts.

### Decisions for educators

| Decision | Proposed starting point | What would change it |
|---|---|---|
| What does a stripped coast illustrate? | Compare bare soil and sheltered vegetation. A pin can represent a large sector. | If the objective requires visible ocean or actual tides, withhold the south stop. Confirm whether to extend the four sectors into the mixed corners. |
| What counts as a greenhouse visit? | Enter the garden past the paired doors. Use the clear aisle for a possible stop. | Decide whether a particular plant must be visible. If the goal is talking with Tanya, rely on the interaction or quest event. Apply the same distinction to Carl, Kwali and the researchers. |
| What counts as habitat evidence? | Label the habitat and invite observation. Treat the snow opening separately from a den interior. | Decide whether a view from above is enough, whether to mention species before sighting and whether to use “axolotl” or the NPCs’ salamander terminology. Resolve the inverted shore and mountain quest labels. |
| What do signs and people mean? | Hold directions to the Herpetologist, the combined lab/time pin and “Travel to winter.” | Confirm #206’s correct location, each tower’s occupants, the intended lab floor, the Melting sign’s intended season and whether the underground gallery belongs in camp dialogue. |
| Which goals can be offered? | None yet. Three small trial areas are listed below. | Approve each exact public ID, destination UUID, evidence required and arrival condition separately. Technical staff must also verify camper access, privacy, fallback and staging behavior. |

## Example answers with no active Journey

| Current evidence | Suggested private QRF-Agent reply |
|---|---|
| NoMoon (120, 80, −60), no curated match | “You’re on No Moon. I don’t have a name for this spot yet. What landmark can you see?” |
| NoMoon (−2, 74, 10), garden inside building | “You’re in the greenhouse inside the Welcome Center. Which plants here grow taller than the ones outside? What might the glass change?” |
| NoMoon (0, 78, 280), south surface | “You’re on the Stripped Southern Coast. Look at the ground around you. How could you test whether wind helps explain the difference from the valley?” |
| Warm (401, 73, −457) | “You’re beside the time portal under the research tower. What do you predict will happen to the animals when the ground freezes?” |
| Melting shaft (−1009, 231, 434) | “You’re in the time travel shaft. Watch the month signs. How much time is passing?” |
| Frozen (384, 81, −410), position alone | “You’re on the snowfield in Tilted Earth’s frozen season. Where might an animal find shelter here?” |
| Same position plus a trusted, verified final transfer from the appropriate shaft gateway | “You’ve arrived in the frozen season. What changed under your feet? How could you compare the temperature here with the warm season?” |

A crosshair target can support an additional observation after a live sight check. It must not move the reported location across a wall. These answers are examples, not transcripts. No prior visit, intent, animal sighting or completed task is assumed.

## Physical evidence

### No Moon

Each coast follows a different stretch of the exposed shelf. The outer edges pull back from water, rock and the local boundary. The inner edges follow vegetation, ridges and bays. Gaps at the corners are intentional pending a walk. Brown soil is not evidence of a measured wind speed or a view of water.

| Sector | Exported XYZ, unchanged | Surface feet Y at pin X/Z | Candidate feet band | Columns passing the surface test |
|---|---|---:|---|---:|
| North | −5, 71, −350 | 76 | 64–84 | 60,409 / 60,651 |
| East | 320, 71, −30 | 79 | 64–82 | 83,492 / 84,072 |
| South | 0, 71, 335 | 77 | 69–82 | 37,949 / 38,005 |
| West | −365, 71, −30 | 73 | 64–83 | 35,410 / 35,829 |

[Surface counts and pin materials](coast-survey.json) describe the local snapshot only. All four Y 71 pins intersect solid terrain. The southern pin is 43 blocks beyond Z 292. Do not move it or relax the perimeter. Ground at the eastern pin is above an air pocket. At (320, 72, −30) the polygon alone would report a coast. The surface check suppresses it. The north and south 12-block probes both meet nearer dirt. A short view of exposed ground is more defensible than assuming a clear view to the horizon.

The Welcome Center floor is at Y 73. East-side interior door blocks are X −3 and −2, Z 6. The greenhouse wraps west after the divider ends at Z 9. Y 73 includes fractional farmland footing. A carpet, door, chest or bed can occupy a coordinate in a context volume. Context membership does not certify a safe walking cell. The gallery is beneath the same landscape at Y 58 and inside the existing ocean cuboid. Naming it from the ocean ID would mislead a camper.

### Tilted Earth

| Local world | UUID from uid.dat | Tower room feet Y | Seasonal exit |
|---|---|---|---|
| TiltedWarm | `5b703589-cc27-49b2-b69c-1ff55abc1fe4` | 81–83 | Under the tower toward Frozen |
| TiltedFrozen | `8e54c09f-14b7-4fe0-9df2-690c1fcfea82` | 89–91 | South of the platform toward Melting |
| TiltedMelting | `496e2a66-2aad-45d9-a657-04ab306428e2` | 87–89 | South of the platform toward Warm |

The same platform row at (189, 83, 179) in **Warm** can quit *Measuring Migrations*. The next gateway goes toward the Hub. The seasonal departure in Warm is under the tower instead. Door states also differ between seasons. The two upper floors outside Warm lack the exterior pressure plate by the stair landing. Keep access unverified.

[The transfer table](journey-review.md) distinguishes the approach, trigger, jump platform, shaft gateway and final feet. The existing `timetraveltunnel` has its own effects and month timeline. While the current feet are inside it, suppress normal Melting dialogue. Both the first hop of Melting → Warm and the final hop of Frozen → Melting stay within one UUID. Neither proximity nor a change of world proves arrival.

## Review data and resolution contract

- [atlas.json](atlas.json) uses `worlds[uuid].regions[stable_id]`. NoMoon is `eb473101-56b0-4f61-8c42-8f70eef23acd`. A region ID is local to its UUID. Keep IDs stable if educators revise labels or boundaries. Each entry supplies literal place, topic, reference, inclusive WorldGuard geometry, educational parent, rank, confidence, local evidence, sample column and staff check. Samples may describe thresholds or a shaft, never teleport instructions.
- [existing-context.json](existing-context.json) inventories 69 WorldGuard records, 100 Citizens records, 17 triggers, 16 destinations, quest conditions, permission presets, holograms and source hashes. No existing region has a declared parent in these four worlds. Some legacy vent polygons cross themselves. The inventory preserves vertex order. Use the installed manager for authoritative legacy flags and membership.
- [waypoint-comparison.json](waypoint-comparison.json) preserves 163 public IDs and names across 21 worlds, including the 32 focus pins. The text-only SQL comparison found no differences with the active JSON in UUID, ID, name or XYZ. Guide aliases such as `poi_greenhouse`, `poi_rabbitden` and `poi_vents_*` are references only. Never turn a wildcard, name match or NPC coordinate into a new route.
- [resolve.py](resolve.py) is a working **offline** resolver with no player parameter. Floor X, feet Y and Z toward negative infinity. Filter by exact UUID and inclusive Y. Test cuboids or integer polygon edges and interiors. Require the [bare-ground index](coast-surfaces.json) for coast matches. Choose highest educational rank, then smallest containing bounding-box volume, then lexicographic ID. Return the winning literal plus matching parents, nearest first. Omit the specific lesson for low-confidence matches. Unmapped points retain only the known world. Use a generic answer on an unknown UUID.
- Map and catalog rank are independent of protection priority and inheritance. Allow only reviewed literal, parent, world and topic strings into dialogue. Keep raw IDs, coordinate traces, fixtures, commands, access flags and unapproved pins out of model input and replies. For live use, require a matching map revision or recheck the current exposed column. On mismatch withhold the specific label. The reference code simulates matching for review, not publication approval.
- [Agent integration](agent-integration.md) traces the [inspected QRF-Agent revision](https://github.com/whimc/qrf-agent/tree/0f4362d4403498609464c3d63817983a0d73e5c0). Route “Look at this!” and place questions directly to an on-demand private answer. Discard the snapshot immediately. Skip navigation matching, model directives, history, inquiry and position writes. Existing code can expose raw IDs, nearby destinations and coordinates when no trip is active. The local 3.3.36 JAR differs from the repository’s 3.3.35 version.
- The separate `final_hop` function illustrates a trusted callback. It checks the actual occupied gateway, final UUID, successful non-cancelled transfer, verified stable footing and the exact configured landing block. Its `verified` input is simulated in tests. No live link is verified. This conservative dialogue check is stricter than Journey’s one-block tolerance. If the script cannot supply the event, say only where the camper is now. No participant history or timer is needed.

## Proposed changes and safeguards

**Prefer keeping every shape detached.** [The add-only diff](worldguard-additions.review.json) is a review manifest, never a replacement region store. Each new `scene-` key has a proposed priority of −10, empty owners and members, no WorldGuard parent and only candidate `passthrough: allow`. This is a staging hypothesis. Existing IDs, priorities, commands, flags and files are untouched. New region membership itself can reach the local position and container trackers. Do not register these entries without auditing those paths. The WorldGuard projection cannot express the bare-surface condition.

[Journey subset](journey-subset.review.yml) contains only `waypoints: {}` plus commented proposals. No routing approval was supplied. [Candidate checks](journey-candidates.json) contain exact preview values and all 42 tested cells. The proposed stops use small inclusive boxes to avoid requiring new WorldGuard registrations. They omit the pilot fields, which targeted different shapes.

| Pending public ID | Candidate feet X / Y / Z | Local evidence and required decision |
|---|---|---|
| `poi-coast_south` | −3…3 / 78 / 279…282 | All 28 cells face exposed soil at Z 285 in the model. Ground at Z 288 is screened. Block the unsafe marker fallback. |
| `poi-greenhouse` | −3…−2 / 74 / 8…10 | Six aisle cells beyond the doors have modeled views toward bamboo and sunflower. No conversation credit. |
| `poi-rabbits` | 121…124 / 72 / 109…110 | Eight grass cells with sight lines to two saved rabbit positions. Verify movement, tall grass and visibility in game. |

Journey `feature/region-navigation` at `89e1c8e` is 1.5.0-preview.2. The local server copy has 1.3.9. The preview changes arrival for mapped public IDs and leaves ordinary point searches available. The empty subset cannot restrict other Journey commands. Gate every suggestion and dispatch on exact approved public ID and UUID, current access, working geometry and intended objective. Disable coordinate and marker fallback for unsafe pins. Keep transfers disabled. See [Journey details](journey-review.md).

[Protection and rollback plan](safeguards.md) covers the staging baseline and reversal. If a check fails, stop the test, withdraw the handler and choices, cancel test trips, restore prior mappings and plugin versions, and restart staging for transit changes. Remove only matching trial additions from the manifest. Recheck original access, scripts, effects, science readings, quest state and logging. This review by itself needs no server rollback.

## Evidence and reproducibility

The supplied No Moon and Tilted Earth DOCX guides are in the local server’s `plugins/WHIMC-QRF-Agent/llm-context` directory. N and T use one-based Word paragraph order, counting empty and table paragraphs. N 24–32 links weather and vegetation, 85–111 covers observations and locations, 138–164 covers the quest and NPCs. T 19–37 covers tilt and seasonal life, 85–107 covers instruction and habitats, 131–165 covers the quest and people. Treat these as lesson prompts for the simulation. Confirm precise causal wording with educators.

The map reader decodes local Anvil region files, including padded block palettes, and checks chunk status. Maps show surface bands or a specified block slice over the layer below. North is decreasing Z. The coastal survey uses the top significant block in Y 50–132 after skipping air and small plants. Only coarse dirt, dirt, stone and cobblestone qualify at one or two blocks below floored feet. [Sight tests](sight-tests.json) trace crossed voxels from estimated standing eyes against static target points. Closed doors are solid, glass and small plants are treated as transparent. These assumptions cannot establish gaze, current entity positions, path reachability, permission or a stable landing.

With Python 3 and no packages, from this directory run

```sh
python3 -B verify.py
python3 -B resolve.py eb473101-56b0-4f61-8c42-8f70eef23acd -2 74 10
python3 -B resolve.py eb473101-56b0-4f61-8c42-8f70eef23acd 320 72 -30
```

[Coordinate fixtures](coordinate-tests.json) include boundaries, floor changes, unmapped locations and negative decimals. Verification also checks all 49 samples and proposed geometries, semantic containment, map coverage, 42 candidate cells, three simulated valid final hops and 24 rejected cases. The default checks use the files here. Comparing the source checksums is optional. With a matching saved copy and both original waypoint inputs, supply their locations explicitly. The SQL file is read as bytes for a checksum only.

```sh
export WHIMC_SERVER_ROOT=/path/to/qrf-whimc-server-local
export WHIMC_WAYPOINT_SQL=/path/to/journey_waypoints.sql
export WHIMC_WAYPOINT_REVIEW=/path/to/active-waypoint-review.json
python3 -B verify.py --sources
```

To regenerate derived files from this same saved copy, first verify the hashes. Use Python 3.12 with NumPy and Pillow. Run `tools/catalog.py`, `tools/maps.py`, `tools/proposals.py`, `tools/maps.py` again to embed the new stop boxes, `tools/plates.py`, then `verify.py --sources`. The hand-authored fixtures should remain independent of boundary edits. The source inventories are frozen review inputs. If terrain, UUIDs, scripts or public records change, repeat the source review before relying on the results.


### Provenance and scope

The block plots, region proposals and offline fixtures were created for this WHIMC review. The [WHIMC local server snapshot](https://github.com/whimc/qrf-whimc-server-local/tree/78e003cf8e99c02232b9e3d705717529f558e453) provides terrain and plugin context. The source checksums identify the local evidence used. The original guide documents, server files, SQL dump and plugin binaries are excluded. The public waypoint comparison uses the supplied ownerless marker records. Coordinates are review examples or site and NPC data. No individual participant records are needed.

See [licensing and ownership](../../LICENSING.md). The original sources retain their applicable terms. This review grants no additional rights to underlying maps, art or datasets.
