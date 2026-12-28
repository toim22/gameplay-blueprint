# Describing models and characters

For full blueprints, and for focused requests that ask for detail. A plain list request does not need these sheets.

The user will design their own model with their own tools. They need two things: a description good enough to picture the object without the frame, and an account of which traits make it work in play, so they can keep the job and change the look.

This applies to 2D art as well: read "volumes" as shapes, "parts" as layers, and add the number of views or poses drawn.

Find the clearest views first: closest to camera, least covered by effects, and from more than one angle if the object turns. Use `still` with `--crop` and `--zoom`. Enlarging does not add detail, so describe what survives, and list what the camera never shows (often the back and underside) as `UNKNOWN`.

## Model sheet

Fill this in for every character, enemy, boss, weapon and vehicle, and for props the player interacts with. Scenery can share one shorter sheet per kit. Skip a line only when it does not apply.

- **ID, name, and job in play:** what the player must understand or do about it.
- **Best views:** times and frames, and the angle of each.
- **Where it appears:** position on the stage, distance when first noticed, what it stands beside or on, how many at once.
- **Overall shape:** the two or three basic volumes it reduces to, and its silhouette at the size seen in play.
- **Size:** relative to a named reference such as the player's unit, a door or the lane width. Compare at the same distance from camera.
- **Proportions:** head to body, limb thickness, width to height, any exaggeration.
- **Parts, from top to bottom or front to back:** each part, its shape, where it attaches, and whether it moves, breaks off or lights up.
- **Surface:** main, secondary and accent colours with rough coverage; matte, shiny, metallic, translucent or glowing; painted, flat or detailed texture; wear, outlines, markings. Colours shift with light and effects, so describe them in words; add hex values only as `ESTIMATED`.
- **Style and detail:** faceted or smooth, chunky or fine, where the detail is concentrated. Polygon counts, bones and texture sizes cannot be read from video: `UNKNOWN`.
- **Movement:** idle, travel, attack, hit, death, spawn; which parts lead; timing from a burst.
- **States and variants:** damaged, upgraded, elite, frozen; exactly what changes visually.
- **Attached effects and interface:** trails, glows, shadows, health bar, number; where they sit.
- **What makes it readable:** the one to three traits that let a player recognise it at a glance.
- **Keep / change:** the function worth keeping, and which visible traits are the source game's own expression and should be different in the user's version.

## Being specific

Weak: "A cool old lighthouse robot."

Useful: "About three player heights tall and one wide. A straight cylinder on three thin legs that splay outward, so it reads as a tripod even when small. The top fifth is a glass drum with a lamp turning inside; below it a flat ring sticks out like a hat brim. No arms. Cream paint, matte, with rust streaks under every bolt; the lamp is the only bright area. It walks by lifting one leg at a time and the drum always stays level. Underside never shown: `UNKNOWN`."

These examples show the level of detail only. Never let their wording stand in for what is in the frame.

## Keep / change, by example

> Job: a container that promises a reward and shows how much shooting it costs.
> Keep: visible price, reward visible before paying, a clear break moment.
> Change: the object itself, its material, how the price is shown, and the way it breaks.

Suggest directions in words when helpful, two or three at most, drawn from the user's own setting. Do not produce image prompts or models unless asked separately.
