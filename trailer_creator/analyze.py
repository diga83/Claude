"""Find the shots in a film and choose which ones go in the trailer."""
import json, random, re, subprocess


def probe(path):
    """Return width, height, frame rate, duration and whether the file has sound."""
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "stream=codec_type,width,height,r_frame_rate:format=duration", "-of", "json", path],
        capture_output=True, text=True, check=True).stdout
    info = json.loads(out)
    video = next(s for s in info["streams"] if s["codec_type"] == "video")
    num, den = video["r_frame_rate"].split("/")
    fps = float(num) / float(den)
    return dict(width=video["width"], height=video["height"], fps=round(fps) if abs(fps - round(fps)) < 0.01 else fps,
                duration=float(info["format"]["duration"]),
                has_audio=any(s["codec_type"] == "audio" for s in info["streams"]))


def find_shots(path, threshold=0.25, min_len=1.2):
    """Detect cuts and measure each shot's brightness. Returns a list of shots."""
    meta = probe(path)
    # one pass: scene-change times, plus average brightness once a second
    proc = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-filter_complex",
         f"[0:v]scale=320:-2,split[a][b];[a]select='gt(scene,{threshold})',showinfo[s];"
         f"[b]fps=1,signalstats,metadata=print:key=lavfi.signalstats.YAVG[y]",
         "-map", "[s]", "-f", "null", "-", "-map", "[y]", "-f", "null", "-"],
        capture_output=True, text=True)
    log = proc.stderr
    cuts = sorted(float(m) for m in re.findall(r"Parsed_showinfo.*?pts_time:([0-9.]+)", log))
    luma = [float(m) for m in re.findall(r"lavfi\.signalstats\.YAVG=([0-9.]+)", log)]
    edges = [0.0] + cuts + [meta["duration"]]
    shots = []
    for a, b in zip(edges, edges[1:]):
        if b - a < min_len:
            continue
        secs = luma[int(a):max(int(a) + 1, int(b))] or [128.0]
        shots.append(dict(start=round(a, 3), end=round(b, 3), length=round(b - a, 3),
                          brightness=round(sum(secs) / len(secs), 1)))
    return meta, shots


def choose(shots, counts, duration, until=0.9, skip_start=0.0, seed=1, min_brightness=18.0):
    """Pick shots for each section, spread across the film in story order.

    counts: dict of section name -> number of shots, in the order the sections play.
    until:  fraction of the film to draw from, so the ending is not given away.
    """
    rng = random.Random(seed)
    pool = [s for s in shots
            if s["brightness"] >= min_brightness and s["start"] >= skip_start and s["end"] <= duration * until]
    if not pool:
        raise SystemExit("No usable shots found. Try a lower --scene-threshold or a higher --until.")
    total = sum(counts.values())
    # spread evenly through the pool, with a little jitter so different seeds give different trailers
    picks = []
    for i in range(total):
        centre = (i + 0.5) * len(pool) / total
        j = int(min(len(pool) - 1, max(0, centre + rng.uniform(-0.4, 0.4) * len(pool) / total)))
        picks.append(pool[j])
    out, k = {}, 0
    for name, n in counts.items():
        out[name] = [round(p["start"] + min(0.15, p["length"] * 0.1), 3) for p in picks[k:k + n]]
        k += n
    # the hero shot: the longest bright shot in the second half of what we may use
    late = [s for s in pool if s["start"] > duration * until * 0.45] or pool
    hero = max(late, key=lambda s: s["length"])
    out["hero"] = [round(hero["start"] + 0.2, 3)]
    out["hero_length"] = hero["length"]
    return out
