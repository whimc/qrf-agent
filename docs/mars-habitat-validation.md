# What the Mars builds tell us about habitat feedback

**Status** — Offline calibration of an experimental assessor. These findings describe archived builds and activity. The proposed scores have no classroom validation yet. The [human test plan](https://github.com/whimc/qrf-agent/issues/45) tracks the next checks.

Three decisions follow from the archive.

* **Recognize several shapes in a single build.** Most examples with rounded sections also have square corners.
* **Ask how the oxygen system works.** An airlock, a tank connected to pipes and a sign each provide different evidence. A useful question is “Where does air come from and how does it reach this room?”
* **Separate working nearby, working on the same section and changing another person's block.** Teammates often work far apart. A visit may be an exchange of ideas, a tour or a distraction. A teacher needs context to tell the difference.

## Geometry and the coding rubric

The archive included 36 worlds with region files and 35 usable completed rubric forms. A second document repeated the first 24 forms with all 264 overlapping category scores in agreement. Those repetitions add no independent examples. Three recorded totals differed from their category sums and one power value fell outside its stated scale. The comparison uses category evidence and preserves partial credit.

We examined a structure near each documented entrance and another 21 marked plots without rubric scores. Of the 35 primary entrance windows, 14 touched a sampling boundary. Wider rechecks of those cases included three that exceeded the 350,000-cell budget. The 70 comparison rows therefore cover **56 primary windows**. A window may miss a detached module or include a neighboring build. Offline collision estimates use saved blocks and cannot reproduce every moving mechanism.

| Observation in the 35 scored windows | What the preview checks |
| --- | --- |
| Only 4 of the 29 with rounding credit triggered a dome check. A separate wall check found 19 of 29 and 0 of 6 without credit. Of those 19, 17 also had square corners. | Look for an inset outline on consecutive horizontal layers, even with an open roof. Check a narrowing roof separately. Keep corners, tubes and large open areas as independent descriptions. |
| The primary windows included 13 tube candidates and 26 large horizontal spaces. | Require headroom and sustained length for passages. A connected horizontal slice of 64 air cells counts as large. Room size says little about the rubric's terrain protection criterion. |
| Six windows had an open door or hatch on a path from outside into a space that would otherwise be closed. | Trace outside air twice, with the doors as found and with them closed. Give a location to inspect. A courtyard or unfinished wall can also resemble a gap. |
| Of 28 cases with some atmosphere credit, 10 showed a small chamber with barriers to the exterior and a larger room. Four more had opposing doors that both led to outside air. | Treat the second pattern as a question about the entrance. Keep chambers with only hatches separate. None of these checks can verify pressure control. |

The search boundary matters. A fixed window around the same entrances found rounded outlines in 17 of 29 with credit and 1 of 6 without. Among the 21 additional plots, nine had rounded outlines and six had stronger chamber evidence. A separate check near legacy assessment requests yielded 12 usable boxes after filtering duplicates, distant structures, clipping and size limits. Four had rounded sections and none had a detected dome. These boxes may overlap earlier examples. Archived blocks can also differ from the build at request time. The old model's predictions were excluded.

### Oxygen, equipment and heads

The rubric allowed alternatives to an airlock. Combining entrance geometry with explicit air-system signs raised the number of candidate windows from 14 to 18. An airlock sign added one more. All 19 had some atmosphere credit, leaving nine credited windows without these clues. A category score does not tell us which object the reviewer recognized.

* We found explicit air-system labels in 5 of 35 scored windows and 4 of 21 other plots. One scored window had an ambiguous pipe-and-container arrangement. Neither group had a pipe run linked to an explicit oxygen label. **Pipe detection still needs examples.** Test an oxygen tank feeding a habitat alongside a water tank, railing, sorting system and decorative ductwork.
* The preview checks connected bars, chains, rods or hoppers against nearby labels, containers and narrow glass columns capped by metal. A label can help distinguish purposes. It also looks for crops, grouped storage, daylight detectors and clues for other rubric categories. For instance, 28 scored windows had crops but only 22 of those had food or water credit. A material match alone cannot award a rubric point.
* Across the sampled boxes and marked plots, 1,450 of 1,454 distinct head positions had usable texture keys, spanning 418 skins. A live check can match a floor or wall head to its HeadDatabase name, ID and tags through that texture. The archive replay had no live catalogue. Unknown or ambiguous matches stay unresolved. A CoreProtect material entry cannot recover the original meaning of a removed head.

These rules were tuned with the archive. A fair accuracy estimate requires new sessions and independent feature labels.

## Collaboration and visits

We read archived CoreProtect placements and removals, player positions, region events and WorldGuard assignments without modifying the database. Four worlds had 21 marked plots and eight UTC world-days with over 1,000 valid edits. They contained 251,651 edits, 854,376 positions and 9,272 region events. We used membership or ownership of exactly one marked plot as an assignment proxy. Accounts can be reused and assignments can change.

For each same-second pair observation, both accounts had to be within eight blocks and ten seconds of their own edit in that plot. Repeated observations of the same people are correlated.

| Active pair in one plot | Observations | Median distance | Within 8 blocks | Within 16 |
| --- | ---: | ---: | ---: | ---: |
| Same assignment, both at home | 126,215 | 17.72 | 17.8% | 44.4% |
| Different assignments | 643 | 10.63 | 40.9% | 70.6% |

The cross-team sample is small and highly selected. Distance alone would miss much parallel teamwork and could count visitors as teammates. In a separate earlier sample of six world-days, 94 of 96 pair-days with at least ten close active observations included a change to the other's block. That rule also missed 97 of 191 pair-days with such changes. A change may represent repair, iteration or an unwanted edit.

**Visits.** We grouped positions in another marked plot into runs, splitting at gaps over five seconds. Among 437 runs, 112 lasted at least 30 seconds. Only 28 included an edit by that account in the visited plot within one second of the observed interval. Of 737 other-plot entries, only 141 matched the start of a run within three seconds. Among 235,645 edits by uniquely assigned accounts, 522 occurred on another plot. Timing, boundary reach and roster changes can all affect these counts.

**Automatic boundaries.** We simulated one request at each assigned editor's last edit of the day, using three hours of history and a surviving placement near the center of that editor's work when possible. The detector had no access to the reference plots. Searching 48 blocks and retrying at 80 only for cropped results returned 87 boxes in 96 requests. Only 25 boxes matched the full active roster exactly. Of 95 cases with work at home, 58 captured at least half of reference team edits and 40 captured at least 90%. In an earlier sample the retry raised successful lookups from 83 to 91 of 103. Keep a marked cuboid available when accuracy matters.

## Interpreting a participation record

The preview reports two evidence scores and separate review flags. The scores describe observed activity during the current login and scan window. Planning, discussion, teaching and separate roles can go unseen. Avoid ranking learners or adding snapshots with overlapping windows.

| Dimension | Preview rule | Why it needs interpretation |
| --- | --- | --- |
| Building, 0–3 | A confirmed member with usable history and no scoped edits gets 0. One eligible edit gives 1. Five distinct locations across two clock minutes give 2. Twenty-five across three give 3. | In trailing three-hour windows ending at the account's last daily edit, 94 of 95 home-plot editing cases and 2 of 19 other-plot cases met the highest threshold. This measures participation broadly and saturates early. |
| Collaboration, 0–3 | One point each for three distinct edits near a peer's work, two shared 5 × 5 × 5 sections, and one section where both still have matching placements. Nearby defaults to eight blocks and 30 seconds. | Without an active peer this is unmeasured. The preview reports changes to someone else's blocks separately. Cooperation on different modules may produce little overlap. |
| Review visits | With an unambiguous assignment and five minutes of coverage, count stays of at least 30 seconds. Ask about a total of at least two minutes and at least 5% of covered time. | Of 96 account–world–day windows ending at the last position sample, 29 met the two-minute cutoff and eight also met the 5% cutoff. These are candidate conversations. The archive has no intent labels. |
| Review copper activity | Ask about at least 30 attributed outside egg spawns in a rolling minute or 100 outside egg spawns and statue placements combined. Exclude the scanned base, known marked plots and a three-block buffer. | Provisional thresholds lack historical calibration. Check legitimate storage, decorative builds, events without a player source and incomplete plot coverage on a test server. |

Review flags never subtract points. Missing data stays unmeasured. The historical windows approximate a class session and can cross login boundaries. The live preview limits scores to the current login. Offline checks cannot establish how often a teacher will agree with a prompt.

The preview keeps tracking and record writing opt-in. A student receives their own feedback. An authorized teacher can see names and random per-login codes in game. Local records use the codes and omit account names, Minecraft UUIDs, coordinates, sign text and chat. Treat these records as sensitive even with codes. Keep them outside the repository and control access and retention locally.

### Next validation

Use two independent reviewers and hold out entire sessions before tuning again. Record the intended function, visible evidence, confidence, false alarms and missed cases for each feature. Include nonstandard life support, shared paths, independent roles, invited visits and planned copper machinery. Compare each prompt to a teacher's interpretation before using it to evaluate students. Follow the [staging checklist](https://github.com/whimc/qrf-agent/issues/45) for permissions, session boundaries, event attribution and performance.
