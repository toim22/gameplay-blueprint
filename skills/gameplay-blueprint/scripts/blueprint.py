#!/usr/bin/env python3
"""Local media and bookkeeping helper for the gameplay-blueprint skill.

Needs Python 3.10+ and ffmpeg/ffprobe on PATH. Standard library only.
Nothing here opens a network connection. Run any subcommand with --help.
"""
from __future__ import annotations

import argparse
import array
import csv
import ctypes
import difflib
import hashlib
import json
import math
import re
import shutil
import subprocess
import sys
import wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

VIDEO_EXT = {".mp4", ".mkv", ".mov", ".webm", ".avi", ".m4v"}
STATUSES = {"NEW", "SAME", "CHANGED", "RETURNED", "NOT_SEEN"}
EVIDENCE = {"SEEN", "ESTIMATED", "INFERRED", "UNKNOWN"}
ELEMENT_COLS = ["element_id", "category", "name", "role", "summary"]
OBS_COLS = ["video_id", "element_id", "status", "attribute", "previous", "value",
            "time", "evidence", "frame", "note"]
SEG_COLS = ["video_id", "segment_id", "start", "end", "kind", "selected", "note"]
FONTS = ["C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/arial.ttf",
         "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"]


def die(msg: str) -> None:
    sys.exit(f"error: {msg}")


def run(cmd: list[str]) -> subprocess.CompletedProcess:
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode:
        die(f"{cmd[0]} failed:\n{p.stderr[-1500:]}")
    return p


def natural(path: Path) -> list:
    return [int(x) if x.isdigit() else x.lower() for x in re.split(r"(\d+)", path.name)]


def parse_time(text: str) -> float:
    try:
        total = 0.0
        for part in str(text).split(":"):
            total = total * 60 + float(part)
        return total
    except ValueError:
        die(f"bad time {text!r}; use SS, SS.s, MM:SS or HH:MM:SS")
    return 0.0


def stamp(seconds: float) -> str:
    minutes, rest = divmod(max(seconds, 0), 60)
    return f"{int(minutes):02d}m{rest:05.2f}s".replace(".", "_")


def load_manifest(out: Path) -> dict:
    f = out / "manifest.json"
    if not f.exists():
        die(f"{f} not found; run 'probe' first")
    return json.loads(f.read_text(encoding="utf-8"))


def find_video(out: Path, video_id: str) -> dict:
    for v in load_manifest(out)["videos"]:
        if v["id"] == video_id:
            return v
    die(f"video id {video_id!r} is not in the manifest")
    return {}


# ---------------------------------------------------------------- probe
def probe_one(path: Path) -> dict:
    info: dict = {"path": str(path.resolve()), "name": path.name}
    p = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json",
                        str(path)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    try:
        data = json.loads(p.stdout or "{}")
    except json.JSONDecodeError:
        data = {}
    video = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"
                  and not s.get("disposition", {}).get("attached_pic")), None)
    if p.returncode or not video:
        return info | {"usable": False, "reason": "no readable video stream"}
    num, _, den = video.get("avg_frame_rate", "0/1").partition("/")
    fps = float(num) / float(den or 1) if float(den or 1) else 0.0
    duration = float(video.get("duration") or data.get("format", {}).get("duration") or 0)
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            digest.update(block)
    info |= {"duration": round(duration, 3), "width": video.get("width"),
             "height": video.get("height"), "fps": round(fps, 2),
             "has_audio": any(s.get("codec_type") == "audio" for s in data["streams"]),
             "sha256": digest.hexdigest(), "usable": True, "reason": ""}
    if duration < 1.0:
        info |= {"usable": False, "reason": f"only {duration:.2f}s long"}
    return info


def documents_folder() -> Path:
    """The user's Documents folder. Windows is asked, because it may be moved or synced elsewhere."""
    if sys.platform == "win32":
        buffer = ctypes.create_unicode_buffer(260)
        if ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, buffer) == 0 and buffer.value:
            return Path(buffer.value)
    return Path.home() / "Documents"


def covers(manifest: dict, files: list[Path]) -> bool:
    """Whether every one of these videos is already part of that analysis."""
    known = {Path(v["path"]) for v in manifest["videos"]}
    return all(f.resolve() in known for f in files)


def default_out(inputs: list[Path], files: list[Path]) -> Path:
    """Documents/gameplay-blueprint/<video name>, never mixing two analyses in one folder."""
    first = inputs[0].resolve()
    name = (first.name if first.is_dir() else first.stem).strip(" .") or "video"
    if len(inputs) > 1:
        name += f" and {len(inputs) - 1} more"
    base = documents_folder() / "gameplay-blueprint"
    out, n = base / name, 2
    while out.exists():
        if (out / "manifest.json").exists():
            if covers(load_manifest(out), files):
                break
        elif out.is_dir() and not any(out.iterdir()):
            break
        out, n = base / f"{name}-{n}", n + 1
    return out


def cmd_probe(a: argparse.Namespace) -> None:
    files: list[Path] = []
    for item in map(Path, a.inputs):
        if item.is_dir():
            files += sorted((f for f in item.iterdir() if f.suffix.lower() in VIDEO_EXT), key=natural)
        elif item.is_file():
            files.append(item)
        else:
            die(f"{item} does not exist")
    if not files:
        die("no video files found")
    out = Path(a.out).expanduser().resolve() if a.out else default_out([Path(x) for x in a.inputs], files)
    existing = out / "manifest.json"
    if existing.exists() and not a.force and (a.focus or a.part):
        manifest = load_manifest(out)
        if not covers(manifest, files):
            die(f"{out} already holds an analysis of other videos; choose another folder")
        manifest |= {k: v for k, v in (("focus", a.focus), ("part", a.part)) if v}
        existing.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
        if a.part and not (out / "segments.csv").exists():
            with (out / "segments.csv").open("w", newline="", encoding="utf-8") as fh:
                csv.writer(fh).writerow(SEG_COLS)
        print(f"updated focus/part in {existing}; videos and mode were left as they are")
        print(f"analysis folder: {out}")
        return
    with ThreadPoolExecutor(4) as pool:
        videos = list(pool.map(probe_one, files))
    seen: dict[str, str] = {}
    used: set[str] = set()
    for order, v in enumerate(videos, 1):
        base = re.sub(r"[^A-Za-z0-9_-]+", "-", Path(v["name"]).stem).strip("-") or f"video-{order}"
        vid, n = base, 2
        while vid.lower() in used:
            vid, n = f"{base}-{n}", n + 1
        used.add(vid.lower())
        v |= {"id": vid, "order": order, "track": "", "label": ""}
        if v["usable"] and v["sha256"] in seen:
            v |= {"usable": False, "reason": f"byte-identical to {seen[v['sha256']]}"}
        elif v["usable"]:
            seen[v["sha256"]] = vid
    out.mkdir(parents=True, exist_ok=True)
    target = out / "manifest.json"
    if target.exists() and not a.force:
        die(f"{target} already exists; add --focus or --part to continue that analysis, or --force to rebuild the manifest (track/label/order are reset)")
    target.write_text(json.dumps({"mode": a.mode, "focus": a.focus, "part": a.part, "videos": videos}, indent=2, ensure_ascii=False),
                      encoding="utf-8")
    ledgers = [("elements.csv", ELEMENT_COLS), ("observations.csv", OBS_COLS)]
    if a.part:
        ledgers.append(("segments.csv", SEG_COLS))
    for name, cols in ledgers:
        if not (out / name).exists():
            with (out / name).open("w", newline="", encoding="utf-8") as fh:
                csv.writer(fh).writerow(cols)
    for v in videos:
        state = "ok  " if v["usable"] else "SKIP"
        detail = v["reason"] or f"{v['duration']:.1f}s {v['width']}x{v['height']} {v['fps']}fps" + (
            " audio" if v["has_audio"] else " no-audio")
        print(f"{state} {v['id']}: {detail}")
    print(f"analysis folder: {out}")


# ---------------------------------------------------------------- segments
def load_segments(out: Path, videos: list[dict]) -> tuple[list[dict], list[str], list[str]]:
    """Rows of segments.csv with numeric times, plus errors and warnings about the split."""
    if not (out / "segments.csv").exists():
        return [], [], []
    rows, errors, warnings = [], [], []
    length = {v["id"]: v["duration"] for v in videos}
    for n, row in enumerate(read_csv(out / "segments.csv", SEG_COLS), 2):
        where = f"segments.csv line {n}"
        if row["video_id"] not in length:
            errors.append(f"{where}: unknown or unusable video {row['video_id']!r}")
            continue
        if not re.fullmatch(r"[\w-]+", row["segment_id"]):
            errors.append(f"{where}: segment_id may only contain letters, digits, _ and -")
        if row["selected"].lower() not in {"yes", "no"}:
            errors.append(f"{where}: selected must be yes or no")
        times = [row["start"], row["end"]]
        if not all(re.fullmatch(r"\d+(:\d+)*(\.\d+)?", t) for t in times):
            errors.append(f"{where}: start and end must be SS.s or MM:SS")
            continue
        start, end = map(parse_time, times)
        if end <= start or end > length[row["video_id"]] + 1:
            errors.append(f"{where}: end must be after start and inside the video")
            continue
        rows.append(row | {"start": start, "end": min(end, length[row["video_id"]]),
                           "selected": row["selected"].lower() == "yes"})
    for v in videos:
        mine = sorted((x for x in rows if x["video_id"] == v["id"]), key=lambda x: x["start"])
        names = [x["segment_id"] for x in mine]
        errors += [f"segments.csv repeats {i} in {v['id']}" for i in sorted({i for i in names if names.count(i) > 1})]
        at = 0.0
        for x in [*mine, {"start": v["duration"], "end": v["duration"], "segment_id": "the end"}]:
            if x["start"] < at - 0.05:
                errors.append(f"{v['id']}: segment {x['segment_id']} overlaps the one before it")
            elif x["start"] > at + 1:
                warnings.append(f"{v['id']}: {at:.1f}s to {x['start']:.1f}s is in no segment")
            at = max(at, x["end"])
    return rows, errors, warnings


def selection(out: Path, videos: list[dict]) -> dict[str, list[dict]] | None:
    """Selected segments per video, or None when the whole footage is in play."""
    rows, errors, _ = load_segments(out, videos)
    if errors:
        die("fix segments.csv first:\n" + "\n".join(errors))
    if not rows and not load_manifest(out).get("part"):
        return None
    return {v["id"]: [x for x in rows if x["video_id"] == v["id"] and x["selected"]] for v in videos}


def inside(t: float, chosen: list[dict], slack: float = 0.5) -> bool:
    return any(x["start"] - slack <= t <= x["end"] + slack for x in chosen)


# ---------------------------------------------------------------- frames
def label_filter(offset: float) -> str:
    font = next((f for f in FONTS if Path(f).exists()), None)
    if not font:
        return ""
    escaped = font.replace(":", "\\:")
    return (f",drawtext=fontfile='{escaped}':text='%{{pts\\:hms\\:{offset:.3f}}}'"
            ":x=6:y=6:fontsize=20:fontcolor=white:box=1:boxcolor=black@0.7:boxborderw=4")


def check_crop(video: dict, crop: str | None) -> str | None:
    """Validate w:h:x:y, turning percentages of the frame into pixels."""
    if not crop:
        return None
    parts = crop.split(":")
    if len(parts) != 4 or not all(re.fullmatch(r"\d+(\.\d+)?%|\d+", p) for p in parts):
        die("--crop must be w:h:x:y, each a whole number of pixels or a percentage")
    size = (video["width"], video["height"]) * 2
    w, h, x, y = (int(float(p[:-1]) * n / 100) if p.endswith("%") else int(p) for p, n in zip(parts, size))
    if not w or not h or x + w > video["width"] or y + h > video["height"]:
        die(f"--crop {crop} does not fit inside {video['width']}x{video['height']}")
    return f"{w}:{h}:{x}:{y}"


def grab(video: dict, t: float, dest: Path, vf: list[str]) -> bool:
    """Save one frame. Returns False when nothing decodes there, as near the end of a file."""
    dest.unlink(missing_ok=True)
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", video["path"],
                        "-frames:v", "1", *(["-vf", ",".join(vf)] if vf else []), "-q:v", "2",
                        str(dest)], capture_output=True)
    return p.returncode == 0 and dest.exists()


def grid(video: dict, a: argparse.Namespace) -> tuple[int, int, int]:
    """Tile width, columns and rows that keep a sheet readable for this aspect ratio."""
    wide = video["width"] > video["height"]
    return (400 if wide else 270), a.cols or (4 if wide else 6), a.rows or (4 if wide else 2)


def extract(video: dict, dest: Path, start: float, end: float, rate: float, width: int,
            tile_width: int, cols: int, rows: int, crop: str | None, activity: bool = False) -> str:
    """Write timestamped frames plus labelled contact sheets for [start, end).

    With activity=True the same decode also returns scene-change metadata.
    """
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    pre = f"crop={crop}," if crop else ""
    graph = (f"[0:v]{pre}{'split[m][s];[m]' if activity else ''}fps={rate:.6f}:start_time=0:round=up,split[a][b];"
             f"[a]scale={width}:-2[full];"
             f"[b]scale={tile_width}:-2{label_filter(start)},tile={cols}x{rows}:padding=4[sheet]")
    extra: list[str] = []
    if activity:
        graph += ";[s]fps=10,scale=160:-2,select='eq(n,0)+gt(scene,0.02)',metadata=print:file=-[act]"
        extra = ["-map", "[act]", "-f", "null", "-"]
    done = run(["ffmpeg", "-v", "error", "-y", "-ss", f"{start:.3f}", "-t", f"{end - start:.3f}",
         "-i", video["path"], "-filter_complex", graph,
         "-map", "[full]", "-q:v", "3", str(dest / "raw_%05d.jpg"),
         "-map", "[sheet]", "-fps_mode", "passthrough", "-q:v", "3", str(dest / "sheet_%02d.jpg"), *extra])
    index = []
    for i, f in enumerate(sorted(dest.glob("raw_*.jpg"))):
        t = start + i / rate
        name = f"t{stamp(t)}.jpg"
        f.rename(dest / name)
        index.append({"time": round(t, 3), "frame": name,
                      "sheet": f"sheet_{i // (cols * rows) + 1:02d}.jpg",
                      "row": i % (cols * rows) // cols + 1, "col": i % cols + 1})
    (dest / "index.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
    sheets = len(list(dest.glob("sheet_*.jpg")))
    print(f"{video['id']}: {len(index)} frames, {sheets} sheet(s), one every {1 / rate:.2f}s -> {dest}")
    return done.stdout


def sampling_step(length: float, a: argparse.Namespace) -> float:
    if a.every:
        return a.every
    if a.max_frames:
        return max(0.1, length / a.max_frames)
    if a.scan:
        return min(max(1, length / 200), 5)
    return min(max(0.5, length / 59.5), 5)  # just under 60 frames, so no sheet holds a stray tile


def save_peaks(text: str, offset: float, target: Path, limit: int) -> None:
    times = [float(x) for x in re.findall(r"pts_time:([\d.]+)", text)]
    scores = [float(x) for x in re.findall(r"scene_score=([\d.]+)", text)]
    peaks: list[tuple[float, float]] = []
    for t, s in sorted(zip(times, scores), key=lambda x: -x[1]):
        if s > 0.02 and all(abs(t - q) >= 0.7 for q, _ in peaks):
            peaks.append((t, s))
        if len(peaks) == limit:
            break
    rows = [{"time": round(offset + t, 2), "score": round(s, 3)} for t, s in sorted(peaks)]
    target.write_text(json.dumps(rows, indent=1), encoding="utf-8")


def cmd_overview(a: argparse.Namespace) -> None:
    out = Path(a.out)
    usable = [v for v in load_manifest(out)["videos"] if v["usable"]]
    chosen = [v for v in usable if not a.video or v["id"] in a.video]
    if not chosen:
        die("no usable video selected")
    parts = None if a.scan else selection(out, usable)
    if parts is not None and not any(parts[v["id"]] for v in chosen):
        die("no selected segment; run overview --scan, then mark the wanted rows 'yes' in segments.csv")

    def whole(v: dict) -> None:
        base = out / "videos" / v["id"]
        if a.scan:
            wide = v["width"] > v["height"]
            shape = (300, a.cols or 5, a.rows or 6) if wide else (180, a.cols or 8, a.rows or 3)
            dest, width = base / "scan", 400
        else:
            shape, dest, width = grid(v, a), base / "overview", a.width
        text = extract(v, dest, 0, v["duration"], 1 / sampling_step(v["duration"], a), width,
                       *shape, None, activity=True)
        save_peaks(text, 0, base / "activity.json", max(15, min(int(v["duration"] / 15), 80)))
        edges = base / "edges"
        edges.mkdir(exist_ok=True)
        grab(v, 0, edges / "first.jpg", [f"scale={a.width}:-2"])
        for back in (0.05, 0.15, 0.4):  # the last frames of a phone recording may not decode
            if grab(v, max(v["duration"] - back, 0), edges / "last.jpg", [f"scale={a.width}:-2"]):
                break

    def segment(job: tuple[dict, dict]) -> None:
        v, x = job
        length = x["end"] - x["start"]
        dest = out / "videos" / v["id"] / "segments" / x["segment_id"]
        text = extract(v, dest, x["start"], x["end"], 1 / sampling_step(length, a), a.width,
                       *grid(v, a), None, activity=True)
        save_peaks(text, x["start"], dest / "activity.json", max(15, min(int(length / 15), 80)))

    with ThreadPoolExecutor(3) as pool:
        if parts is None:
            list(pool.map(whole, chosen))
        else:
            jobs = [(v, x) for v in chosen for x in parts[v["id"]]]
            for v in chosen:  # drop frames of segments that are no longer selected
                old = out / "videos" / v["id"] / "segments"
                keep = {x["segment_id"] for x in parts[v["id"]]}
                for d in old.iterdir() if old.exists() else []:
                    if d.is_dir() and d.name not in keep:
                        shutil.rmtree(d)
            list(pool.map(segment, jobs))
            used = sum(x["end"] - x["start"] for _, x in jobs)
            print(f"selected {used:.0f}s of {sum(v['duration'] for v in chosen):.0f}s in {len(jobs)} segment(s)")


def cmd_burst(a: argparse.Namespace) -> None:
    out = Path(a.out)
    v = find_video(out, a.video)
    a.crop = check_crop(v, a.crop)
    start, end = parse_time(a.start), min(parse_time(a.end), v["duration"])
    if end <= start:
        die("--end must be after --start and inside the video")
    if (end - start) * a.fps > 400:
        die("more than 400 frames; shorten the interval or lower --fps")
    name = a.name or f"{stamp(start)}-{stamp(end)}"
    if not re.fullmatch(r"[\w-]+", name):
        die("--name may only contain letters, digits, _ and -")
    extract(v, out / "videos" / v["id"] / "bursts" / name, start, end, a.fps, a.width,
            *grid(v, a), a.crop)


def cmd_still(a: argparse.Namespace) -> None:
    out = Path(a.out)
    v = find_video(out, a.video)
    dest = out / "videos" / v["id"] / "stills"
    dest.mkdir(parents=True, exist_ok=True)
    crops: list[str | None] = []
    made: list[tuple[float, Path]] = []
    for item in a.at:
        text, _, own = item.partition("@")
        t, crop = parse_time(text), check_crop(v, own or a.crop)
        crops.append(crop)
        vf = [f"crop={crop}"] if crop else []
        if a.zoom != 1:
            vf.append(f"scale=iw*{a.zoom}:-2:flags=lanczos")
        suffix = "_" + re.sub(r"\D+", "-", crop) if crop else ""
        f = dest / f"t{stamp(t)}{suffix}.jpg"
        if t >= v["duration"] or not grab(v, t, f, vf):
            die(f"no frame at {text}; {v['id']} lasts {v['duration']}s")
        made.append((t, f))
        print(f)
    if a.sheet and len(made) > 1:
        cols = min(len(made), a.cols)
        rows = math.ceil(len(made) / cols)
        width = a.tile or (600 if any(crops) else 400)
        fit = f"scale={width}:-2"
        if len(set(crops)) > 1:  # different shapes must be padded to share one sheet
            fit = f"scale={width}:{width}:force_original_aspect_ratio=decrease,pad={width}:{width}:(ow-iw)/2:(oh-ih)/2"
            suffix = "_mixed"
        cmd, graph = ["ffmpeg", "-v", "error", "-y"], ""
        for n, (t, f) in enumerate(made):
            cmd += ["-i", str(f)]
            graph += f"[{n}:v]{fit},setsar=1{label_filter(t)}[v{n}];"
        graph += "".join(f"[v{n}]" for n in range(len(made)))
        graph += f"concat=n={len(made)}:v=1,tile={cols}x{rows}:padding=4"
        target = dest / f"sheet_{stamp(made[0][0])}-{stamp(made[-1][0])}{suffix}.jpg"
        run(cmd + ["-filter_complex", graph, "-frames:v", "1", "-q:v", "3", str(target)])
        print("sheet:", target)


# ---------------------------------------------------------------- audio
def cmd_audio(a: argparse.Namespace) -> None:
    out = Path(a.out)
    v = find_video(out, a.video)
    if not v.get("has_audio"):
        print(f"{v['id']}: no audio stream; mark every sound finding UNKNOWN")
        return
    dest = out / "videos" / v["id"] / "audio"
    dest.mkdir(parents=True, exist_ok=True)
    wav = dest / "audio.wav"
    run(["ffmpeg", "-v", "error", "-y", "-i", v["path"], "-vn", "-ac", "1", "-ar", "16000", str(wav)])
    with wave.open(str(wav)) as w:
        data = array.array("h", w.readframes(w.getnframes()))
    if sys.byteorder == "big":
        data.byteswap()
    hop, levels = 1600, []
    for i in range(0, len(data) - hop + 1, hop):
        rms = math.sqrt(sum(x * x for x in data[i:i + hop]) / hop)
        levels.append(round(20 * math.log10(max(rms, 1) / 32768), 1))
    rises = sorted(((levels[i] - levels[i - 1], i) for i in range(1, len(levels))), reverse=True)
    onsets: list[int] = []
    parts = selection(out, ordered_videos(out))
    wanted = None if parts is None else parts[v["id"]]
    for gain, i in rises:
        if gain < 4:
            break
        if wanted is not None and not inside(i * 0.1, wanted):
            continue
        if all(abs(i - j) >= 3 for j in onsets):
            onsets.append(i)
    total = len(onsets)
    onsets = onsets[:a.top]
    silent = not levels or max(levels) < -70
    result = {"silent": silent, "step_seconds": 0.1, "level_db": levels,
              "rises_found": total, "rises_listed": len(onsets),
              "sudden_rises": [{"time": round(i * 0.1, 1), "db": levels[i]} for i in sorted(onsets)]}
    if a.transcribe and not silent:
        try:
            from faster_whisper import WhisperModel  # optional, runs locally
        except ImportError:
            print("faster-whisper is not importable; skipped transcription")
        else:
            segments, meta = WhisperModel(a.model, device="cpu", compute_type="int8").transcribe(str(wav))
            result |= {"language": meta.language, "speech": [
                {"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip()}
                for s in segments if wanted is None or inside(s.start, wanted)]}
    (dest / "audio.json").write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
    print(f"{v['id']}: {'silent track' if silent else f'strongest {len(onsets)} of {total} sudden rises'} -> {dest / 'audio.json'}")


# ---------------------------------------------------------------- series
def read_csv(path: Path, cols: list[str]) -> list[dict]:
    if not path.exists():
        die(f"{path} not found")
    with path.open(newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        missing = [c for c in cols if c not in (reader.fieldnames or [])]
        if missing:
            die(f"{path.name} lacks column(s): {', '.join(missing)}")
        rows = []
        for n, row in enumerate(reader, 2):
            if None in row:
                die(f"{path.name} line {n} has extra fields; quote values that contain commas")
            rows.append({k: (val or "").strip() for k, val in row.items()})
        return rows


def ordered_videos(out: Path) -> list[dict]:
    return sorted((v for v in load_manifest(out)["videos"] if v["usable"]), key=lambda v: v["order"])


def cmd_matrix(a: argparse.Namespace) -> None:
    out = Path(a.out)
    videos = ordered_videos(out)
    elements = read_csv(out / "elements.csv", ELEMENT_COLS)
    obs = read_csv(out / "observations.csv", OBS_COLS)
    letters = {"NEW": "N", "SAME": "=", "CHANGED": "C", "RETURNED": "R", "NOT_SEEN": "-"}
    cell: dict[tuple[str, str], set[str]] = {}
    for o in obs:
        cell.setdefault((o["element_id"], o["video_id"]), set()).add(o["status"])
    lines = ["N = new, C = changed, R = returned, = same, - looked for and not seen, blank = not recorded", ""]
    table = [["element", "name"] + [v["id"] for v in videos]]
    for e in elements:
        row = [e["element_id"], e["name"]]
        for v in videos:
            got = cell.get((e["element_id"], v["id"]), set())
            row.append("".join(letters[s] for s in ("NEW", "RETURNED", "CHANGED", "SAME", "NOT_SEEN") if s in got))
        table.append(row)
    with (out / "matrix.csv").open("w", newline="", encoding="utf-8") as fh:
        csv.writer(fh).writerows(table)

    def md(row: list[str]) -> str:
        return "| " + " | ".join(str(x).replace("|", "\\|") for x in row) + " |"

    lines += ["## Presence", "", md(table[0]), md(["---"] * len(table[0])), *map(md, table[1:]), ""]
    track = {v["id"]: v.get("track") or "" for v in videos}
    rank = {v["id"]: i for i, v in enumerate(videos)}
    names = {e["element_id"]: e["name"] for e in elements}
    lines += ["## Attribute history", "",
              "Values in order. `||` separates tracks: do not read a trend across it.", "",
              md(["element", "attribute", "video: value"]), md(["---"] * 3)]
    history: dict[tuple[str, str], list[dict]] = {}
    for o in obs:
        if o["attribute"] and o["value"] and o["video_id"] in rank:
            history.setdefault((o["element_id"], o["attribute"]), []).append(o)
    for (eid, attr), rows in sorted(history.items()):
        rows.sort(key=lambda o: rank[o["video_id"]])
        text, last = "", None
        for o in rows:
            now = track[o["video_id"]]
            if last is None or now != last:
                text += (" || " if text else "") + (f"[{now}] " if now else "")
            else:
                text += " -> "
            text += f"{o['video_id']}: {o['value']}"
            last = now
        lines.append(md([f"{eid} {names.get(eid, '?')}", attr, text]))
    (out / "matrix.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {out / 'matrix.csv'} and {out / 'matrix.md'}")


def prose(report: Path) -> list[str]:
    """Long lines with digits removed, so a pasted line with new numbers still matches."""
    found = []
    for line in report.read_text(encoding="utf-8").splitlines():
        text = re.sub(r"[\d\W_]+", " ", re.sub(r"!?\[[^\]]*\]\([^)]*\)", "", line)).strip().lower()
        if len(text) >= 50:
            found.append(text)
    return found


def documents(out: Path) -> list[Path]:
    return [*out.glob("*.md"), *out.glob("answers/*.md"), *out.glob("videos/*/*.md")]


def cmd_proof(a: argparse.Namespace) -> None:
    """Join every cited picture into numbered sheets, next to what each is supposed to show."""
    out = Path(a.out)
    names = {e["element_id"]: e["name"] for e in read_csv(out / "elements.csv", ELEMENT_COLS)}
    claims: dict[Path, list[str]] = {}

    def cite(f: Path, claim: str) -> None:
        if f.is_file() and claim not in claims.setdefault(f.resolve(), []):
            claims[f.resolve()].append(claim)

    for o in read_csv(out / "observations.csv", OBS_COLS):
        if o["frame"] and o["status"] != "NOT_SEEN":
            cite(out / o["frame"], f"{o['element_id']} {names.get(o['element_id'], '?')}: "
                                   f"{o['attribute']} = {o['value']} [{o['evidence']}]")
    for f in documents(out):
        for alt, link in re.findall(r"!\[([^\]]*)\]\(<?([^)>]+)>?\)", f.read_text(encoding="utf-8")):
            if "://" not in link:
                cite(f.parent / link, f"picture in {f.name}: {alt}")
    if not claims:
        die("no cited frame yet; fill in observations.csv first")
    dest = out / "proof"
    dest.mkdir(exist_ok=True)
    for old in dest.glob("sheet_*.jpg"):
        old.unlink()
    font = next((f for f in FONTS if Path(f).exists()), None)
    items, per, lines = list(claims.items()), 20, ["# Proof sheets", ""]
    for start in range(0, len(items), per):
        page, target = items[start:start + per], dest / f"sheet_{start // per + 1:02d}.jpg"
        cmd, graph = ["ffmpeg", "-v", "error", "-y"], ""
        lines += [f"## {target.name}", ""]
        for i, (f, said) in enumerate(page):
            n = start + i + 1
            label = ("" if not font else f",drawtext=fontfile='{font.replace(':', chr(92) + ':')}':text='{n}'"
                     ":x=6:y=6:fontsize=30:fontcolor=white:box=1:boxcolor=black@0.7:boxborderw=6")
            cmd += ["-i", str(f)]
            graph += (f"[{i}:v]scale=400:400:force_original_aspect_ratio=decrease,"
                      f"pad=400:400:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p{label}[v{i}];")
            lines.append(f"{n}. `{f.relative_to(out.resolve()).as_posix()}`: " + "; ".join(said))
        graph += "".join(f"[v{i}]" for i in range(len(page)))
        graph += f"concat=n={len(page)}:v=1,tile=5x{math.ceil(len(page) / 5)}:padding=4"
        run(cmd + ["-filter_complex", graph, "-frames:v", "1", "-q:v", "3", str(target)])
        lines.append("")
        print(target)
    (dest / "index.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"{len(items)} picture(s); open every sheet and compare each number with {dest / 'index.md'}")


def cmd_check(a: argparse.Namespace) -> None:
    out = Path(a.out)
    manifest, videos = load_manifest(out), ordered_videos(out)
    elements = read_csv(out / "elements.csv", ELEMENT_COLS)
    obs = read_csv(out / "observations.csv", OBS_COLS)
    segments, errors, warnings = load_segments(out, videos)
    parts = None
    if segments or manifest.get("part"):
        parts = {v["id"]: [x for x in segments if x["video_id"] == v["id"] and x["selected"]] for v in videos}
        if not any(parts.values()):
            errors.append("no segment is selected in segments.csv")
        for v in videos:
            if not parts[v["id"]]:
                warnings.append(f"{v['id']} has no selected segment and was left out")
        videos = [v for v in videos if parts[v["id"]]]
    ids = [e["element_id"] for e in elements]
    errors += [f"elements.csv repeats id {i}" for i in sorted({i for i in ids if ids.count(i) > 1})]
    rank = {v["id"]: i for i, v in enumerate(videos)}
    durations = {v["id"]: v["duration"] for v in videos}
    first: dict[str, int] = {}
    for n, o in enumerate(obs, 2):
        where = f"observations.csv line {n} ({o['video_id']}/{o['element_id']})"
        if o["video_id"] not in rank:
            errors.append(f"{where}: unknown or unusable video")
            continue
        if o["element_id"] not in ids:
            errors.append(f"{where}: element is not in elements.csv")
        if o["status"] not in STATUSES:
            errors.append(f"{where}: status must be one of {sorted(STATUSES)}")
        if o["evidence"] not in EVIDENCE:
            errors.append(f"{where}: evidence must be one of {sorted(EVIDENCE)}")
        if o["status"] == "CHANGED" and not (o["attribute"] and o["previous"] and o["value"]):
            errors.append(f"{where}: CHANGED needs attribute, previous and value")
        if o["status"] == "CHANGED" and o["previous"] == o["value"]:
            errors.append(f"{where}: CHANGED but previous equals value")
        if o["status"] != "NOT_SEEN":
            first[o["element_id"]] = min(first.get(o["element_id"], 10**6), rank[o["video_id"]])
            if not o["time"]:
                errors.append(f"{where}: missing time")
            elif not re.fullmatch(r"\d+(:\d+)*(\.\d+)?", o["time"]):
                errors.append(f"{where}: time must be one instant (SS.s or MM:SS), put ranges in note")
            elif parse_time(o["time"]) > durations[o["video_id"]] + 0.5:
                errors.append(f"{where}: time is past the end of the video")
            elif parts and not inside(parse_time(o["time"]), parts[o["video_id"]]):
                errors.append(f"{where}: time is outside the selected segments")
        if o["evidence"] == "SEEN" and o["status"] != "NOT_SEEN":
            if not o["frame"]:
                errors.append(f"{where}: SEEN needs a frame path")
            elif not (out / o["frame"]).is_file():
                errors.append(f"{where}: frame not found: {o['frame']}")
            elif f"videos/{o['video_id']}/" not in o["frame"].replace("\\", "/"):
                errors.append(f"{where}: frame belongs to another video")
    for n, o in enumerate(obs, 2):
        if o["video_id"] in rank and o["element_id"] in first:
            at_first = rank[o["video_id"]] == first[o["element_id"]]
            if o["status"] == "NEW" and not at_first:
                errors.append(f"observations.csv line {n}: {o['element_id']} is NEW but appears earlier")
            if at_first and o["status"] in {"SAME", "RETURNED"}:
                errors.append(f"observations.csv line {n}: first sighting of {o['element_id']} should be NEW")
    errors += [f"element {i} has no observation" for i in ids if i not in {o["element_id"] for o in obs}]
    focus = manifest.get("focus")
    if focus:
        answers = "\n".join(f.read_text(encoding="utf-8") for f in out.glob("answers/*.md"))
        if not answers:
            errors.append("missing answers/<name>.md for the focused request")
        else:
            errors += [f"{i} is in elements.csv but in no answer" for i in ids
                       if not re.search(rf"(?<![\w-]){re.escape(i)}(?![\w-])", answers)]
        for f in out.glob("answers/*.md"):
            text = f.read_text(encoding="utf-8")
            stated = re.search(r"^\*\*(\d+)\b", re.sub(r"<!--.*?-->", "", text, flags=re.S), re.M)
            table = re.search(r"^\|.*\n\|[-:| ]+\n((?:\|.*\n?)+)", text, re.M)
            if stated and table and int(stated[1]) != len(table[1].strip().splitlines()):
                warnings.append(f"{f.name} states {stated[1]} but its first table has "
                                f"{len(table[1].strip().splitlines())} rows")
        related = {o["element_id"] for o in obs if o["attribute"] == "relation"}
        if related:
            warnings += [f"{i} has no relation observation, unlike the others" for i in ids if i not in related]
        warnings += [f"{v['id']} has no observations; say in the answer that it was examined"
                     for v in videos if not any(o["video_id"] == v["id"] for o in obs)]
    reports = {}
    for v in [] if focus else videos:
        r = out / "videos" / v["id"] / "report.md"
        if not r.exists():
            errors.append(f"missing {r.relative_to(out)}")
        else:
            reports[v["id"]] = prose(r)
        if not any(o["video_id"] == v["id"] for o in obs):
            errors.append(f"{v['id']} has no observations")
    if manifest["mode"] == "series" and not focus:
        if not (out / "series.md").exists():
            errors.append("missing series.md")
        for v in videos[1:]:
            mine = [o for o in obs if o["video_id"] == v["id"]]
            if mine and not any(o["status"] in {"NEW", "CHANGED", "RETURNED", "NOT_SEEN"} for o in mine):
                warnings.append(f"{v['id']} records no difference at all; look again before accepting that")
        names = list(reports)
        for i, x in enumerate(names):
            for y in names[i + 1:]:
                if not reports[y]:
                    continue
                shared = sum(1 for line in reports[y]
                             if difflib.get_close_matches(line, reports[x], 1, 0.92))
                share = shared / len(reports[y])
                if share > 0.25 and shared >= 3:
                    errors.append(f"reports {x} and {y} share {share:.0%} of their prose; "
                                  "rewrite around what is specific to each video")
    for f in documents(out):
        for link in re.findall(r"!\[[^\]]*\]\(<?([^)>]+)>?\)", f.read_text(encoding="utf-8")):
            if "://" not in link and not (f.parent / link).is_file():
                errors.append(f"{f.relative_to(out)}: image not found: {link}")
    proof = out / "proof" / "index.md"
    sources = [f for f in [out / "observations.csv", *documents(out)] if f.exists()]
    if any(o["frame"] for o in obs) and (
            not proof.exists() or max(f.stat().st_mtime for f in sources) > proof.stat().st_mtime):
        warnings.append("the pictures were not reviewed since the last change; run proof and open its sheets")
    for w in warnings:
        print("warning:", w)
    for e in errors:
        print("ERROR:", e)
    print(f"{len(errors)} error(s), {len(warnings)} warning(s), {len(videos)} video(s), "
          f"{len(elements)} element(s), {len(obs)} observation(s)")
    sys.exit(1 if errors else 0)


def cmd_tidy(a: argparse.Namespace) -> None:
    out = Path(a.out)
    text = "\n".join(f.read_text(encoding="utf-8-sig") for f in
                     [*out.glob("*.md"), *out.glob("*.csv"), *out.glob("videos/*/*.md"),
                      *out.glob("answers/*.md")])
    if not any(out.glob("videos/*/report.md")) and not any(out.glob("answers/*.md")):
        die("no report yet; tidy is for finished analyses")
    unused = [f for v in load_manifest(out)["videos"]
              for part in ("overview", "scan", "segments", "bursts", "stills", "edges", "audio")
              for f in (out / "videos" / v["id"] / part).rglob("*")
              if f.is_file() and f.suffix in {".jpg", ".wav"}
              and f.relative_to(out / "videos" / v["id"]).as_posix() not in text]
    unused += out.glob("proof/sheet_*.jpg")
    size = sum(f.stat().st_size for f in unused) / 1e6
    if a.apply:
        for f in unused:
            f.unlink()
    print(f"{'removed' if a.apply else 'would remove'} {len(unused)} uncited media files, {size:.0f} MB"
          + ("" if a.apply else "; add --apply to do it"))


def main() -> None:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def add(name: str, fn, text: str) -> argparse.ArgumentParser:
        s = sub.add_parser(name, help=text, description=text)
        s.add_argument("--out", required=name != "probe", help="analysis folder" + (
            "; default: gameplay-blueprint/<video name> in your Documents folder" if name == "probe" else ""))
        s.set_defaults(fn=fn)
        return s

    s = add("probe", cmd_probe, "List videos, flag unusable ones, create the analysis folder")
    s.add_argument("inputs", nargs="+", help="video files (kept in this order) or folders")
    s.add_argument("--mode", choices=["single", "series", "compare"], required=True)
    s.add_argument("--focus", default="", help="the specific request, when it is not a full blueprint")
    s.add_argument("--part", default="", help="the only kind of play or stretch wanted, when the rest is to be ignored")
    s.add_argument("--force", action="store_true")
    s = add("overview", cmd_overview, "Evenly spaced frames, labelled sheets and activity peaks")
    s.add_argument("--video", action="append", help="video id; repeatable; default all")
    s.add_argument("--scan", action="store_true", help="small sparse frames of the whole video, to split it into segments")
    s.add_argument("--every", type=float, help="seconds between frames")
    s.add_argument("--max-frames", type=int, help="spread this many frames over the video")
    s.add_argument("--width", type=int, default=540)
    s.add_argument("--cols", type=int, help="default depends on the video's shape")
    s.add_argument("--rows", type=int)
    s = add("burst", cmd_burst, "Dense frames for a short interval")
    s.add_argument("--video", required=True)
    s.add_argument("--start", required=True)
    s.add_argument("--end", required=True)
    s.add_argument("--fps", type=float, default=10)
    s.add_argument("--crop", help="w:h:x:y in source pixels or percentages, e.g. 50%%:20%%:25%%:10%%")
    s.add_argument("--name")
    s.add_argument("--width", type=int, default=720)
    s.add_argument("--cols", type=int, help="default depends on the video's shape")
    s.add_argument("--rows", type=int)
    s = add("still", cmd_still, "Full-resolution frames, optionally cropped and enlarged")
    s.add_argument("--video", required=True)
    s.add_argument("--at", nargs="+", required=True, help="times; add @w:h:x:y to give one its own crop")
    s.add_argument("--crop", help="w:h:x:y in source pixels or percentages, e.g. 50%%:20%%:25%%:10%%")
    s.add_argument("--zoom", type=float, default=1)
    s.add_argument("--sheet", action="store_true", help="also join the frames into one labelled sheet")
    s.add_argument("--tile", type=int, help="tile width in the sheet")
    s.add_argument("--cols", type=int, default=4)
    s = add("audio", cmd_audio, "Loudness curve, sudden rises, optional local transcription")
    s.add_argument("--video", required=True)
    s.add_argument("--transcribe", action="store_true")
    s.add_argument("--model", default="small")
    s.add_argument("--top", type=int, default=25, help="how many rises to list")
    add("matrix", cmd_matrix, "Build matrix.csv and matrix.md from the two ledgers")
    add("proof", cmd_proof, "Numbered sheets of every cited picture beside what it should show")
    add("check", cmd_check, "Validate evidence, statuses and repeated prose")
    s = add("tidy", cmd_tidy, "Remove generated frames and audio that no report or ledger cites")
    s.add_argument("--apply", action="store_true", help="delete; without it, only report the size")
    a = ap.parse_args()
    if a.cmd in {"probe", "overview", "burst", "still", "audio"}:
        for tool in ("ffmpeg", "ffprobe"):
            if not shutil.which(tool):
                die(f"{tool} is not on PATH")
    a.fn(a)


if __name__ == "__main__":
    main()
