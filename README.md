# gameplay-blueprint

A skill for the AI you already use. It watches gameplay video of any game, 2D or 3D, and reports with timed evidence what is
on screen, where it is, what it looks like and how it works, so you can design **your own** content.

It only analyses. It does not extract, generate or copy models, art, audio or text.

## What it does

| You ask | You get |
|---|---|
| "List every weapon the player uses" | Only that list, with times, pictures and doubtful cases kept apart |
| "Only the rail shooter sections, ignore the base building" | The video split into segments, with only the wanted ones analysed. A time range works too |
| "Break down this game" | A full blueprint: inventory, model descriptions, mechanics, stage layout and pacing |
| "These videos are stages of the same game" | A baseline, then what each video adds, changes or drops |
| "Compare these games" | One blueprint per game and a comparison by function |
| "Check it against my own project" | Each idea sorted into exists, fits, conflicts or new. Your project is only read, never changed |

Every finding is tagged `SEEN`, `ESTIMATED`, `INFERRED` or `UNKNOWN`. Before delivering, the AI has to review the cited
pictures against the claims they support.

## Requirements

- An AI assistant that can read a skill folder, **open image files** and run commands on your computer.
- Python 3.10 or later.
- `ffmpeg` and `ffprobe` on PATH.
- Optional: the `faster-whisper` Python package, to transcribe spoken commentary.

## Install

Download this repository (**Code > Download ZIP**, or `git clone`) and copy the folder `skills/gameplay-blueprint` into the
skills folder of your AI:

| Your AI | Folder (on Windows, `~` is `%USERPROFILE%`) |
|---|---|
| Codex, Gemini CLI, Cursor | `~/.agents/skills/` |
| Claude Code | `~/.claude/skills/` |
| Another one | The skills folder in its documentation. If it has none, give it the folder and say: "Read SKILL.md and follow it" |

Then start a new chat, so that your AI finds the skill.

## Use

Tell your AI something like:

- *"List all the enemies in this video, how they appear and how they attack: `<video>`"*
- *"Analyse only from 3:20 to 7:45 of `<video>`"*
- *"Use gameplay-blueprint in series mode. These videos are stages of the same game: `<folder>`"*

The answer comes in the language you write in.

## Where the result is saved

1. If you name a folder in your request, the analysis goes there.
2. If you do not, the AI asks where to save it and uses the folder you answer.
3. If you do not choose one, it goes to `gameplay-blueprint\<video name>\` in your Documents folder. With several videos, the
   name comes from their folder or from the first video.

A second video with the same name gets its own folder (`<video name>-2`), so analyses never mix.

## Privacy and disk space

- Video and audio are processed on your computer, and the script never uses the network. The frames are read by the AI model
  you are using, so take that into account for confidential footage.
- Your source videos are never changed. An analysis can take tens of megabytes per video; `blueprint.py tidy` shows what can
  be removed and deletes it only with `--apply`.

## Status

- Tested on Windows with footage of one 3D mobile shooter: short clips, and a 15-minute video that mixes base building, menus
  and shooting.
- Not yet tested with other genres, on other systems or across different AIs. Please open an issue with what you find.
- The pictures and times make claims easy to check, but the AI can still misread a frame.

## Layout

```
skills/gameplay-blueprint/
├─ SKILL.md       workflow and rules
├─ references/    focused requests, selecting parts, series, models, mechanics, genres, measuring, project fit
├─ assets/        report templates
└─ scripts/       blueprint.py, the local helper (standard library only)
```

## License

[MIT](LICENSE)
