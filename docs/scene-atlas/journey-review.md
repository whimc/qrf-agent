# Public markers and the Journey preview

**No region routes or transfers are approved by this review.** The two exports agree on all 163 public markers in 21 worlds. They describe existing pins. The proposed atlas can answer a location question with none of those pins enabled for guidance.

## What matched

[The comparison file](waypoint-comparison.json) preserves the spelling of every public ID and display name, including capitalization, hyphens and underscores. Look up a row under `worlds[uuid].public[name_id]`. Each row gives its XYZ, SQL line and zero-based index in the review’s waypoint list. The 32 entries below also have guide references. The file includes checksums, selected local NPC coordinates and a separate list of shared guide terms.

| Local world | World UUID verified from uid.dat | Agreed pins |
| --- | --- | ---: |
| NoMoon | `eb473101-56b0-4f61-8c42-8f70eef23acd` | 12 |
| TiltedWarm | `5b703589-cc27-49b2-b69c-1ff55abc1fe4` | 12 |
| TiltedFrozen | `8e54c09f-14b7-4fe0-9df2-690c1fcfea82` | 4 |
| TiltedMelting | `496e2a66-2aad-45d9-a657-04ab306428e2` | 4 |

I read `journey_waypoints.sql` as text. I parsed all tuples in the single waypoint insert, decoded each 16-byte domain value as a UUID in byte order, checked for duplicate IDs, and compared each ID’s exact name, UUID and integer XYZ with `active-waypoint-review.json`. All IDs were unique. Neither input had extra rows. All 21 UUIDs also matched local world files. This does not establish that the current production terrain, active plugins or access policies match the snapshot.

All rows have a null owner and `publicity = 0`. Journey’s `SqlPublicWaypointManager.getAll()` calls `getWaypoints(null, false)`, so the public manager reads ownerless rows without filtering on that bit. The review’s 134 unchanged, 20 new, seven label-only and two possible renames compare against an older seed. They are independent of the export agreement. No SQL statements ran.

## Decisions to hold

| Evidence | Review action |
| --- | --- |
| The No Moon guide’s `poi_coast_east/west/south/north` gives four shorthand names. The public IDs use `poi-coast_` followed by the direction. `poi-coast_south`, **Stripped Southern Coast**, points to (0, 71, 335), 43 blocks past the local perimeter’s maximum Z of 292. | Preserve the pin. Check the view from a reachable, bare section of shore. Hold route dispatch if fallback would lead beyond the boundary. Never widen the exit restriction to fit the pin. |
| Guide `poi_greenhouse`, public `poi-greenhouse`, existing WorldGuard `nomoon-greenhouse` and botanist `npc-tanyaj` refer to different aspects of one place. | Decide whether a visit means crossing the door or being able to see a specific plant. Keep the conversation separate. The same distinction applies to Carl and Kwali. |
| The Tilted guide calls the tower `poi_tower`. The Warm public **Research Lab and Time Travel** pin is at Y 73. Local `tower` starts at Y 81, Frozen at 89 and Melting at 87. The guide’s `poi_vents_*` groups multiple heat sources. | Choose a floor and an objective before linking any pin. Never expand a wildcard to routes. Keep `poi_rabbitden` and `poi_polarbearden` attached to the Frozen den references, separate from summer habitats. |
| Guide and public Herpetologist X −95 conflict with local Citizens #206 at X 400.017. The Ornithologist pin lies closer to #206 than to local #208. The guide’s **Clara Sousa-Silva** is **Clara Sousa Silva** in the export. The Zoologist #216 has no corresponding public ID in these worlds. | Check the NPC identities and positions on staging. Keep the names as supplied by each source. Never infer a conversation or create an ID from proximity. |
| Melting’s `poi-travel-to-winter` says **Travel to winter**. Its nearby portal points through `timezero` toward Warm. Frozen’s `poi-travel-to-spring` sits five Z blocks short of the portal plane. | Withhold guidance until staff verify the intended season and the complete transfer. Distinguish a descriptive sign or waiting area from the trigger and stable exit. |

Guide evidence comes from *Observable Concepts and Points of Interest* and *NPC’s and Their Roles* in the local No Moon and Tilted Earth guides. NPC evidence comes from `plugins/Citizens/saves.yml`. The region checks use each local `plugins/WorldGuard/worlds/<world>/regions.yml`.

## How the preview interprets a mapping

The local [QRF-Journey](https://github.com/whimc/QRF-Journey) `feature/region-navigation` tree at `89e1c8e952a12a8e0ca9b6ba182d91533ea55a52` describes Journey 1.5.0-preview.2. The server copy contains Journey 1.3.9. The notes below describe the preview only. The branch was local at review time. File references below are relative to that checkout. See `docs/region-navigation.md`, `docs/tilted-earth.md`, `bukkit/src/main/resources/region-goals.example.yml` and `bukkit/src/main/resources/transit-links.example.yml`.

- **Authorization belongs before dispatch.** A public ID missing from `waypoints` retains its ordinary point behavior. The mapping file alone cannot forbid point travel. Gate every agent route on approved UUID and public ID, current access and validated geometry. Review direct commands and menus separately. A goal entry with `enabled: false` can still load because the goal parser ignores that property. Keep proposals outside the active `waypoints` section.
- **Arrival uses all of the proposed volume.** A lower-case public ID and exact UUID select a union of named WorldGuard polygons or cuboids and explicit inclusive six-integer boxes. The block at the player’s feet counts even when the trip starts inside. A route field is optional. Neither a field’s preferred floor material nor a lesson’s visibility condition limits the runtime volume. Inspect every candidate for hidden corners, a second floor or a water column that could finish too early.
- **Failure can restore a point.** A missing or unsupported named region invalidates the mapping. A missing field leaves valid shapes in effect. A field alone keeps a point goal. Verify the loaded target and fail closed at the agent if the point is unsuitable. The preview snapshots geometry for a request, so removing a mapping affects subsequent searches. Cancel existing staging trips before retesting or reverting.
- **Pass the ID explicitly.** The six-argument destination constructor accepts a canonical public ID. The five-argument path with persistent destination and nonpersistent origin infers an ID only for a unique cached public cell. Two cells elsewhere in the export each have two IDs, in MynoaMangrove and RocketLaunch. The four review worlds have no such collision in these files. Live data can change.

Implementation evidence is in `…/journey/bukkit/BukkitRegionGoals.java#L58-L122`, `…/journey/bukkit/WorldGuardRegionSource.java`, `…/journey/search/RegionGoal.java`, `…/journey/search/DestinationGoalSearchSession.java#L58-L115` and `…/journey/data/sql/SqlPublicWaypointManager.java`.

## Seasonal transfers remain disabled

These are proposed **feet blocks** from the branch example, paired with `plugins/WHIMC-Portals/portalData.yml` lines 910–975 and 1979–2020. All shaft entries are in TiltedMelting at X −1009, Z 434. Each lower trigger spans X −1011 through −1007 and Z 432 through 436. Negative coordinates are floored.

| Proposed approach | Actual entrance plane | Shaft entry and next trigger | Configured exit to check |
| --- | --- | --- | --- |
| Warm (401, 73, −457) | X 400–403, Y 73–75, Z −458 | `timeone` Y 231 → `warpone` Y 90–94 | Frozen (384, 81, −410) |
| Frozen (189, 83, 179) | X 189–190, Y 83–84, Z 180 | `timetwo` Y 84 → `warptwo` Y −39 to −36 | Melting (413, 69, −505) |
| Melting (189, 83, 179) | X 189–190, Y 83–84, Z 180 | `timezero` Y 299 → `warpzero` Y 235–237 | Warm (190, 83, 174) |

The same (189, 83, 179) in Warm intersects a quest-clearing command on entry. Use disposable staging accounts and check for unintended quest changes. Preserve the shaft’s exit restriction and effects. The branch documents barriers and drops beyond walking range. Same-world transfers can escape tunnel discovery. Confirm script behavior, prerequisites and first stable footing independently in each direction, including any helicopter return. Preserve camp Hub restrictions.

`…/journey/bukkit/BukkitTransitLinks.java#L90-L182` reads only explicitly enabled links. It requires loaded worlds and checks completion by matching the destination domain within squared block distance one. That test alone cannot prove what caused the move. Require trusted transfer evidence for a season-change statement. Leave all links disabled until verified, and restart staging after removing any test links. No tunnel fixture or database change is needed for this review.


## What changed in preview.2

The branch advanced from `ba68659` to `89e1c8e` during this review. Region goal parsing and the three pilot examples are unchanged. The examples in `bukkit/src/main/resources/transit-links.example.yml` model each time tunnel as one directed connection with a playable intermediate scene. All four examples are disabled, including one for Two Moons outside this atlas. For the three Tilted Earth directions, the shared scene tuple is `[496e2a66-2aad-45d9-a657-04ab306428e2, timetraveltunnel]`. It refers to the **existing** WorldGuard ID. Never replace it with an atlas key or an individual gateway band.

`…/journey/navigation/SceneTunnel.java` requires both endpoints outside the scene. Matching recorded entry or exit halves are filtered for that search. The comparison uses endpoint domains and scene membership, so recheck alternative entrances sharing the same shaft. Records stay in the database. A missing scene snapshot, unavailable WorldGuard or unloaded required world can prevent the link from being used. Check any remaining ordinary routes before allowing travel.

`…/journey/navigation/NavigationSession.java` defers progress and completion inside the next scene and waits for the configured landing after it. `…/journey/navigation/TrailNavigator.java` pauses trail guidance during that interval. These are **active trip** mechanics. The atlas can answer a single question in the shaft without opening, inspecting or retaining a trip. A successful final hop can establish the destination, but the shaft alone does not establish which season a participant previously visited.

On staging, verify the intended “Jump!” platform cue, effects, month holograms and final portal with staff. Look for a single entrance prompt, no intervening trail or early completion, and resumption at the proper landing. Test interruption, a delayed platform departure and two independent campers. Preserve the barriers, WorldGuard effects, DecentHolograms timeline and WHIMC-Portals triggers.
