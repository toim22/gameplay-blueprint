# Focused requests

The user asks for one thing: "list every weapon the player uses", "which enemies are there?", "how does the dash work?", "what is on the HUD?". Answer that, completely, and nothing else. A full blueprint in reply to a list request is a failure even if it is correct.

## 1. Read the request precisely

Break it into five parts before looking. State your reading in one line at the top of the answer, so that a wrong reading is easy to spot.

| Part | Ask yourself | Example: "list all weapons the player uses" |
|---|---|---|
| **Subject** | Which element type? See the table below | Weapons |
| **Relation** | Whose, or in what state? Used, owned, offered, faced, merely visible | Used by the player |
| **Coverage** | One moment, one video, all videos given, or "the game" | The videos given |
| **Detail** | Names only, short facts, or full sheets | Short facts |
| **Shape** | List, count, table, explanation, comparison, location | List |

Defaults when the request leaves a part open:

- **Relation:** the widest natural reading, with the relation shown for each item. "List the weapons" includes those used, offered and carried by enemies, in separate groups. "Weapons used by the player" lists only those the player fired, swung or activated.
- **Coverage:** every video given. "All the enemies in the game" can only be answered for the footage: give what the videos show, and say plainly that the game may have more. Do not complete the list from memory of the game or from knowledge of the genre. If the user wants outside sources, that is a separate step, with its results kept apart.
- **Detail:** one line of identification, how it behaves or what it does, first appearance, and a frame. Offer full sheets rather than writing them unasked. "Describe", "in detail" or "so I can model it" asks for the sheet in `describing-models.md`.

About the subject, ask only when two readings would give clearly different lists and nothing in the request points to one. Otherwise choose, say so, and put the difference where the user can see it.

A request can combine subjects ("weapons and who uses them") or filter ("only ranged enemies", "bosses after the second area"). Collect the whole type first, then filter, so that borderline items are judged on purpose.

## 2. Know where the type shows up

Things of one type appear in more places than the obvious one. Check every place that this game has.

| Type | Counts as one | Where to look | A new entry, not a variant, when |
|---|---|---|---|
| **Weapons** | Anything a character uses to deal damage: held, mounted, thrown, natural only if the game treats it as equipment | Hands and back; HUD slots and ammo; pickups; shop and inventory; change in projectile, sound cue or animation; vehicles and turrets; end screen | It fires, swings or hits differently, or the game names it separately. A skin or a level-up of the same weapon is a variant |
| **Enemies** | Anything hostile that can harm, block or be defeated | Edges and far distance; inside crowds; spawn points; health bars; kill feed; what killed the player | Behaviour or role differs, or body shape differs clearly. A recolour or size change with the same behaviour is a variant. See the rules below for costumes |
| **Bosses** | A hostile with its own introduction, health display or arena | Warnings, music or camera changes, large bars, end of area | Each one; phases belong to the same boss |
| **Playable characters and allies** | Units the player controls, or that fight or help alongside | Selection screen, party frames, summons, rescued units | Different kit or model |
| **NPCs** | Non-hostile characters | Hubs, dialogue boxes, markers | Each named one; crowds as a group |
| **Abilities** | An action with its own effect or cooldown | HUD icons, cooldown rings, unusual motion, resource drops | Different effect |
| **Items and pickups** | Collected, consumed or equipped things, currencies included | Ground, drops, containers, HUD counters, popups, inventory | Different effect or counter |
| **Obstacles and hazards** | Things that harm or block without fighting | Path, floor, walls, timing patterns | Different way of avoiding it |
| **Interactive objects** | Doors, switches, crates, gates, modifiers | Prompts, highlights, state changes | Different response |
| **Vehicles and mounts** | Ridden or driven | Entry animation, HUD change | Different handling or role |
| **Places** | A distinct area, room, track or biome | Transitions, map, palette change, title cards | Different layout or purpose |
| **Interface** | Each on-screen element with its own information or control | Corners, centre popups, menus, over characters | Different information |
| **Effects** | Visual response to an event | Hits, deaths, pickups, upgrades | Different event or meaning |
| **Mechanics and rules** | A repeatable cause and effect | See `mechanics-and-space.md` | Different trigger or outcome |
| **Objectives and progression** | What must be done, and what is gained | Titles, trackers, end screens, menus | Different goal |

Rules for the cases that come up most:

- **Same body, different costume or silhouette, no visible difference in behaviour:** count separately, and give the other total too, naming which items merge ("7, or 5 if the three with the same body are one enemy"). The user can then pick the reading.
- **An enlarged common enemy with its own introduction, health display or arena** is a boss. Boss wins over the size rule; say which common enemy it enlarges. Enlarged ones without that are variants.
- **Same weapon model, new projectile colour or rate:** a variant or upgrade. A new model, or a different way of hitting, is a new entry.
- **Shots clearly come from something, but the weapon itself is never visible:** count it, name it after its source, and say the weapon was not seen.
- **A pickup that upgrades something already listed** is recorded as an attribute of that thing, unless the request is about pickups.
- **Barrels, gates and other things that only block or cost something** are obstacles or objects, not enemies. Mention them under Borderline if the user might expect them.

If the request names a type that is not here, write the three columns for it yourself before starting.

## 3. Cover the footage

"All" is a claim about what you looked at, so the search has to be systematic.

1. `probe` with `--focus "<the request>"`, then `overview`. Open **every** sheet of every video. A list request does not allow sampling a few.
2. Note each candidate with its time, including ones you cannot identify. Do not decide yet.
3. Look between the samples. Something can appear and vanish within the gap. Burst the peaks in `activity.json`, scene transitions, fights, menus, and any stretch where the type is likely. For long videos, use `burst` at a low rate (for example `--fps 1`) over the relevant stretches.
4. Identify each candidate in a still, enlarged. Compare similar ones side by side before merging or splitting them.
5. Go through the list of places in the table once more, asking what would show up there that you have not listed.
6. Find the true first appearance of each item. Overview tiles usually show something late, once it is already close. From the first clear sighting, step backwards with enlarged crops of wherever things come from (the horizon, a doorway, a spawn point, a menu) until it is gone. `burst` with `--crop` on that area and a low rate does this for a whole video. Record the first moment when a trait that tells it apart from the other items is visible, as `attribute` = `first_seen`, and note it if only part of it shows. If an overlay covers the area, look above and below it.
7. Compare your total with any count the game itself shows, such as icons, a bestiary, slots or a kill tally. A mismatch means something was missed or split wrongly.
8. Stop when a further pass over the likely stretches adds nothing. Say what the largest unexamined gap was.

## 4. Prove the relation

Being visible is not being used. For each item, record the relation as an observation: `attribute` = `relation`, `value` = one of the following, or a clearer word if the request needs it.

| Value | Evidence needed |
|---|---|
| `USED_BY_PLAYER` | The player's character fires, swings or activates it, or its effect starts when they do |
| `USED_BY_ALLY` / `USED_BY_ENEMY` | The same, for that side |
| `OWNED` | In the inventory, on the back or in a slot, never seen in use |
| `COLLECTED` | Picked up, then not seen in use or in the inventory |
| `OFFERED` | In a shop, crate, on the ground or on a reward screen, not taken |
| `FOUGHT` / `SEEN_ONLY` | For hostiles: dealt or received damage, or only appeared |

In a game where the player controls a group, a vehicle or several characters, say whom you count as "the player". Movement decides: units that move with the player's input count, even if they aim by themselves. Helpers that go their own way are allies, unless the user says otherwise.

Relation can change with time. List the strongest one reached (used over owned, owned over offered) and give the moment it was reached. For a "used" request, "first seen" is less useful than first use, so give both when they differ.

**How much to record.** Two rows per element and video are enough for a list: `first_seen`, and `relation` timed at the moment that proves it, plus rows for facts the answer states. Record variants on the element they belong to, with `attribute` = `variant`. Borderline items get an ID and a row like the rest; they appear in the answer's Borderline section and are not in the count. So do candidates you could not identify, with "unidentified" in the name, so that `check` notices if they are forgotten.

Items that fit only under a looser reading go in **Borderline**, with the reason. Never drop them silently, and never slip them into the main list.

## 5. Name things honestly

Use the name on screen if there is one, in quotation marks. Otherwise give a short descriptive name ("short double-barrelled gun") and say it is yours. A banner that appears near something may be its name, a rank or a warning: quote it and say which is unclear. Do not attach a real-world model or a name remembered from the game unless it is on screen; if it helps, add "resembles ..." tagged `INFERRED`.

## 6. Answer

Write `answers/<short-name>.md` from `assets/focused-answer.md`, and give the list itself in your reply, not just a link. Lead with the count and the items. One item per row, ordered by first appearance unless another order serves the request better.

For several videos of one game, use `series` mode, and add which videos each item appears in. For a plain list that is all `series` asks of you: set the order and labels, watch for recordings that open on the previous stage, use one ID across videos, and give each element a status per video: `NEW` in the first video that has it, `SAME` or `CHANGED` later, `NOT_SEEN` if you looked and it is absent. This holds across game modes too; put the mode in the manifest's `track`. Something visible only in the leftover end of a previous stage is mentioned under Borderline, not counted. Read `series-mode.md` only if the request is about change between videos. For different games, use `compare` and separate the lists by game.

The answer file keeps the English codes. In the reply, say the same things in plain words of the user's language, and leave out columns that carry nothing, such as "videos" when there is one. The reply needs the count, the list, the borderline and unknown items that could change the count, and the limits; the rest can stay in the file.

Then run `proof`, open its sheets and confirm that each picture shows its item, as step 7 of `SKILL.md` describes. Then run `check` (`matrix` is not needed for a list). It confirms that every element in the ledger is in the answer, that images exist, and that the count you state equals the rows in the main table. It cannot tell whether a first appearance is really the first.

If an analysis folder for this footage already exists, start from its ledgers, but confirm it covered this type thoroughly; a general analysis may have grouped or skipped minor items. Add what is missing under the existing IDs.

End with one line offering the natural next step, such as full sheets for the listed items. Do not start it.

## Zero is an answer

If the footage shows none, say so, with what was examined and the closest thing found. If the request rests on something the footage contradicts, say that first.
