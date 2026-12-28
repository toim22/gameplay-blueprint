# Mechanics, space and pacing

## Mechanic card

Write one per rule, not one per object.

- **ID and name**
- **Player's decision:** what they are choosing between, and what they can see when they choose. If there is no decision, say so; it is still a rule.
- **Trigger → action → response → consequence:** each step with a time.
- **When it goes wrong:** what is lost by failing, ignoring it or arriving late. `UNKNOWN` if the player never fails.
- **Numbers on screen:** start, end, step, limit. State whether a cap was reached or just not seen.
- **Feedback:** what tells the player it worked, and how long after.
- **Depends on / competes with:** other elements that change its value. Most of the interest is here.
- **Evidence for and against:** the examples counted, the counterexample looked for.
- **To test:** the open question a prototype or another video would answer.

Useful checks:

- *Correlation is not cause.* A number rising while bullets hit it suggests the shots raise it. Look for a moment when it is not being hit: does it still rise? In the same way, a door that opens as the last enemy falls suggests a rule. Look for a door that opened with enemies alive, or stayed shut without any.
- *The player is not the rule.* Always moving left shows a preference, not a constraint.
- *Automatic or manual?* Without a visible touch or a pause in the action, how something is triggered is `UNKNOWN`.
- *Recordings lie.* Cuts, speed changes, adverts and overlays can break apparent rules. Mark them on the timeline.

## Core loop

Give the repeated cycle in one line, then its length in seconds, how many times it occurs and what varies in each turn. Separate the moment-to-moment loop from the stage loop and from progression outside the stage; the last is usually only partly visible.

## Stage map

Describe the space so that someone could lay out a comparable one.

1. State the reference frame: "left/right as seen on screen; distance forward from the start."
2. If the camera scrolls, use the time an object reaches the player as its position. Convert to distance only as `ESTIMATED`, giving the assumption about speed.
3. For free exploration, map areas and the links between them instead of a line: `area | connects to | how it opens | what it holds | time seen`. Mark links as seen or inferred.
4. List objects in order in a table: `arrival time | position, lane or side | element ID | what is beside or behind it | seen from`.
5. Add a simple text diagram where relationships matter:

```
 far    [BOS-01 centre, on a raised platform]
 1:05   [ENM-02 x3 | left, high]   [PCK-01 health | right, behind cover]
 0:40   [OBJ-01 locked door | centre]   [ENV-02 side room | left -> key]
 0:12   [ENM-01 x2 | centre]
 near   player starts centre
```

   In a game that advances by lanes, the same diagram reads by arrival time:

```
 far    [BOS-01 centre]
 18s    [GAT-02 -40 | right]
 15s    [PCK-03 ally | left]   [PCK-01 weapon | centre]
 11s    [GAT-01 -2 | left]     [GAT-01 +1 | right]
 near   squad starts centre
```

6. Describe width, edges, dividers, height, cover, branches, points of no return, and what lies outside the playable area.
7. State sight distance: how long before contact each important object can be read. This is the time the player has to decide.

Only map what was seen. The user should take relationships from this map (pairing, spacing, order, distance to decide), not rebuild the source stage.

## Pacing

Divide the video into phases by change in what the player must do, not into equal slices. For each: start and end, demand on the player, threats and rewards on screen, relative intensity 0-5 with the reason, and what ends it. Note rests, overlaps and the longest stretch without a decision. Intensity is a judgement, so tag it `INFERRED`.

## Readability and feel

- What draws the eye first, and is it what matters?
- What hides something important: crowds, effects, numbers?
- How are gain, loss, danger and cost told apart: colour, shape, sign, position?
- What answers a hit, a kill, a pickup, an upgrade: flash, shake, burst, number, pause? Burst to get the timing.
- Interface: position, content, when it appears and changes.
