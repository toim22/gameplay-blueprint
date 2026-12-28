# Analysing only part of the footage

Many games mix kinds of play: a base to build, resources to gather, a rail shooter stage, a card battle, menus and adverts between them. The user may care about one. "Only the rail shooter parts", "ignore the base building", "just the boss fights", "from 3:20 to 7:45" all mean: find those stretches, analyse them as if they were the whole video, and leave the rest alone.

Selection is independent of scope and mode. It can be combined with a list ("weapons in the rail shooter parts"), a full blueprint, or a series.

## 1. Pin down what is wanted

Restate the wanted part by what the player does, not by a genre label: "the squad advances on a fixed path and shoots; the player only steers". Genre names are used loosely, so the description is what decides borderline stretches. **If the user names a mode, stage or title that the screen shows, the text on screen decides.** Similar play under another title is not selected; mention in one line that it exists. Use the description of play when there is no such text, or when the user named a kind of play.

If the user says what to ignore instead, everything else is wanted.

If the user gives times, use them. Skip the scan, write those stretches straight into `segments.csv`, and go to step 4. Check the edges: if play of the wanted kind clearly continues past a given time, mention it, but keep to the times given.

## 2. Scan cheaply

```
python SKILL_DIR/scripts/blueprint.py probe <videos> [--out <out>] --mode single --part "only the rail shooter stages"
python SKILL_DIR/scripts/blueprint.py overview --out <out> --scan
```

`--scan` writes small, widely spaced frames to `videos/<id>/scan/`. Open every sheet, but only to answer one question per tile: what kind of play is this? Do not inventory anything yet.

Signs that the kind of play changed: camera angle or distance, a HUD that appears or disappears, how the player's character moves, loading screens, title cards, end screens, and cuts by the video's editor. The peaks in `activity.json` help find the exact moment.

## 3. Write `segments.csv`

`video_id,segment_id,start,end,kind,selected,note`

- One row per continuous stretch, in order, covering the whole video. Number them `S01`, `S02` and so on within each video. Times are `SS.s` or `MM:SS`.
- `kind` is a short label for what the player does. Reuse the same label for the same kind of play: `rail shooter`, `base building`, `gathering`, `menu`, `advert`, `loading`. When the request depends on a mode or title, put it in the label: `rail shooter (Survival mode)`.
- `selected` is `yes` or `no`.
- Refine the edges of selected stretches with a `burst` of about 4 frames per second around each change. A start two seconds late can lose the introduction of an element.
- A stretch belongs with the part it serves. The countdown, title, pause, upgrade choice and result screen of a wanted stage are part of it. A trip back to the base between two stages is not.
- A result screen left over from a stage that is not in the video belongs to no wanted stage. Split it off if it lasts more than a second; otherwise leave it and say so in `note`.
- Two similar screens can meet at a cut that `activity.json` misses. When a title or number changes between neighbouring scan tiles, burst that gap.
- Two stages separated by something else are two segments, even if they are the same kind.
- If a stretch mixes both kinds, or you cannot tell, select it and say so in `note`. Losing wanted footage is worse than looking at a little extra.

Show the user the split in one short table when it was hard to decide, or when nothing or nearly everything was selected. Otherwise go on without asking, and include the table in the result so a wrong split is easy to spot.

If nothing matches, stop there. Say so, list the kinds of play that the video does contain, and do not analyse the closest one instead.

## 4. Analyse the selection only

```
python SKILL_DIR/scripts/blueprint.py overview --out <out>
```

With selected segments present, `overview` samples just those, closely, into `videos/<id>/segments/<segment_id>/`. Times stay those of the original video, so the user can jump to them. From here follow the normal steps for the scope, treating the selected segments as all the footage there is:

- Ledgers, reports, counts, lists, maps and pacing cover selected stretches only. `check` rejects observations timed outside them.
- "All the enemies" means all in the selected parts. State that limit in the answer's first lines.
- Do not describe the ignored parts beyond their row in the split. An element that also appears there is recorded from where it appears in the selection.
- What you saw of the ignored parts during the scan is not evidence. Do not use it to classify, name or count something in the selection.
- One exception, in one or two lines: if something crosses the border and changes how the wanted part works, such as an upgrade bought in the base that alters the squad, name it as an outside influence. Tag it by what was seen and do not analyse the other side.
- Each stage or attempt inside the selection is a phase of the report. If they show progression from one to the next, compare them with the ideas in `series-mode.md`, using the segment ID in `note` to keep them apart.

## 5. Report it

Near the top of the result, put: the part requested, as you understood it; the split table with times, kinds and which were used; and how much footage was analysed out of the total ("4 min 10 s of 18 min 30 s").

If the user later wants another part, change `selected` in `segments.csv` and run `overview` again. The scan does not need repeating. Runs of identical blank tiles in a scan can be passed over once the first and last are checked.
