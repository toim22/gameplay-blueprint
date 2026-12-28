# Measuring from video

**Time.** The time in a frame's name is exact to about one source frame. An event between two frames is known only to that gap: at 10 fps, ±0.1 s. Report it as "0.4 s ±0.1". Raising `--fps` above the recording's own frame rate adds nothing. Phone recordings often have an uneven frame rate, so avoid claims finer than about 0.05 s.

**Numbers on screen.** Read them from a still, enlarged if needed. For a changing number, take the first and last readable values with their times, plus enough in between to see whether it moves in steps. Sign and digits are easy to misread when small or moving: confirm on a neighbouring frame, and write `ESTIMATED` or `UNKNOWN` if they disagree. Suffixes such as `x7` or `K` are part of the value; what they mean may be `INFERRED`.

**Counters that animate.** Totals on end screens often count up. Read them only once two later frames agree.

**Values cut off or covered.** Record the largest value that is fully readable, tag it `ESTIMATED`, and note that the real one may be higher.

**Counting.** Up to about 20, count in an enlarged still. For crowds, count one area and scale, and give a range. Use a number shown by the game when there is one. Overlapping units make any count a minimum.

**Rates.** Count events over at least two seconds in a burst: "9-11 shots in 2 s". With many shooters or fused trails the rate per unit is `UNKNOWN`.

**Size.** Compare with something at the same distance from the camera, since perspective shrinks what is far. Real-world units only with a stated assumption.

**Speed.** Prefer time to cross a known span ("lane edge to edge in 0.7 s ±0.1") over units per second.

**Damage and health.** Visible health before and after a counted number of hits gives an average for that moment only. It mixes weapon, crowd size and hits that missed. A bar's length gives a fraction, not a value.

**Comparing videos.** Measure the same way, at the same phase, with the same settings. A difference smaller than the two margins combined is not a difference.
