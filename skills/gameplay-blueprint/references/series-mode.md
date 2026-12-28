# Series mode

For a focused request, apply this file to the requested subject only: same matching, statuses and `previous` values, but one answer with a row per element and a column per video instead of the reports and `series.md`.

The user has several videos of one game and wants to see it evolve. They already know the videos look alike. The question for each one is: **what does this stage do that the earlier ones did not, and why might the designer have done it here?**

## Put the videos in order

1. Read the stage title, number or mode on screen in every video before analysing any. Titles are often shown for a moment at the start or on the end screen, so open `edges/first.jpg` and `edges/last.jpg` and take stills there. A recording can open on the end screen of the previous stage; exclude that part and note where the stage really starts.
2. Set `label` in the manifest to what the screen says, and `order` to the sequence.
3. If the footage mixes modes, campaigns or difficulties, give each its own `track`. Stage 4 of one mode does not follow stage 7 of another. Order runs inside a track first; then place the tracks one after another.
4. If file names, screen labels and the user's stated order disagree, tell the user and use theirs. If nothing establishes the order, mark it `INFERRED` and do not call differences "progression".

A later recording may also differ because the player was stronger, chose another route or played another version of the game. Keep these apart from stage design: upgraded gear carried into a stage is not something the stage introduced.

## Baseline

Analyse the first video in full with `assets/video-report.md`. It sets the element registry and the measured values that later videos are compared with, so spend the most effort here. Every element is `NEW`.

For the first video of another track, write a delta report against the closest earlier video and open it with what sets the track apart.

## Every later video: look first, compare second

Work in this order. Reading the previous report before looking makes you see it again.

1. **Look with fresh eyes.** Go through this video's sheets and list what is there with times, without opening earlier reports.
2. **Match** each item with the registry. Match by function and appearance together. A bigger, recoloured enemy with the same behaviour is a changed variant: keep the ID and record the attribute. Different behaviour makes it a new element, even if it looks alike.
3. **Hunt for differences** with the checklist below, comparing frames of both videos side by side at similar moments.
4. **Record** the status of each element:

| Status | Use when | Needs |
|---|---|---|
| `NEW` | First sighting in the whole series | Full description in this report |
| `CHANGED` | Seen before, now with a different attribute | `attribute`, `previous`, `value`; one row per attribute |
| `RETURNED` | Back after missing from at least one video | Where it was last seen |
| `SAME` | Checked and equivalent | One row; refer to its ID in the report, do not describe it again. If you measured an attribute, fill in `attribute` and `value` so the history stays complete |
| `NOT_SEEN` | Seen before, looked for, not found here | Record it once, when it goes missing; `time` and `frame` stay empty |

`NOT_SEEN` is not proof that the stage lacks it. The player may have missed it.

`previous` is the last recorded value, not the baseline's. Use one attribute name and one unit across the series (`hp_shown`, `count_max`, `first_time_s`, `lane`), otherwise the history table cannot line values up.

5. **Write** the report from `assets/delta-report.md`. Differences come first and take most of the space. Unchanged elements are a single line of IDs.

## Difference checklist

- **Introduced:** enemy, weapon, ally, ability, item, pickup, gate, obstacle, hazard, object, interface piece, rule.
- **Numbers:** gate values, health, damage and costs shown, bars on a boss, counts, thresholds, rewards, duration.
- **Placement:** area, side, lane, distance, height, order, spacing, what is placed next to what.
- **Combination:** old elements paired in a new way, forcing a choice that did not exist before.
- **Timing:** time before the first threat, gap between decisions, overlap, rest, boss entry.
- **Behaviour:** speed, attack, telegraph, range, targeting, phase.
- **Look:** environment, light, palette, props, scale, silhouette, material, effects.
- **Space:** width, divider, branches, cover, camera.
- **Outcome:** objective, win and loss conditions, end screen.
- **Removed:** what the player had learned to count on and no longer gets.

If this turns up nothing, do not invent a novelty and do not pad. Burst three comparable moments in both videos and look again. If they truly match, say so in one paragraph: "a repeat of stage 3 with larger numbers" is a finding.

## The evolution document

When every video is done, run `matrix`, then write `series.md` from `assets/series-report.md`. It is the main deliverable, not a digest of the reports. It should answer:

- **When does each idea arrive,** and is it first shown safely, then tested, then combined or reversed? Cite the videos for each step. Not every element follows this path; say so when it does not.
- **What grows, and how?** Give the values in order. If stages are missing between the videos, "first seen here" is not "introduced here". Three or more points may support a trend; two are only a difference. Say when growth is uneven, and when a rise in numbers is cancelled by a stronger player.
- **How do the tracks compare?** `matrix.md` marks the border between tracks with `||`. If the user wants them side by side, show the values together and say that a gap across the border mixes evolution with a change of mode.
- **What is a rule of the game and what belongs to one stage?** Something present in every video of every track is a likely rule. Something seen once is a feature of that stage.
- **Where does the designer repeat, rest or surprise?**
- **What is one of a kind?** Give each video one sentence that would be false for all the others. If you cannot write it, that video has not been looked at closely enough or really is a repeat; settle which.
