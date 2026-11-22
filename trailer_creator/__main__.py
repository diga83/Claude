"""Command line for the trailer creator.

    python -m trailer_creator styles
    python -m trailer_creator analyze film.mp4
    python -m trailer_creator make film.mp4 --style symphonic --title "MY FILM" --credit "DIRECTED BY ME"
"""
import argparse, json, os, subprocess, sys, tempfile

from . import analyze, score
from .edit import Timeline, Titles
from .styles import STYLES

# how many shots each section holds, and how many beats each shot lasts
SECTIONS = [("A", 8, 2.0), ("B", 16, 1.0), ("C", 12, 1.0), ("Q", 8, 0.5)]
INTRO_BEATS, HERO_BEATS, STOP_BEATS, TITLE_SECONDS, CREDIT_SECONDS = 4, 8, 2, 5.2, 3.4


def build(args):
    st = dict(STYLES[args.style])
    if args.bpm:
        st["bpm"] = args.bpm
    beat = 60.0 / st["bpm"]
    work = args.workdir or tempfile.mkdtemp(prefix="trailer_")
    os.makedirs(work, exist_ok=True)

    print("Finding shots ...")
    meta, shots = analyze.find_shots(args.film, threshold=args.scene_threshold)
    print(f"  {len(shots)} usable shots in {meta['duration'] / 60:.1f} minutes, {meta['width']}x{meta['height']} at {meta['fps']} fps")
    counts = {name: n for name, n, _ in SECTIONS}
    picks = analyze.choose(shots, counts, meta["duration"], until=args.until, skip_start=args.skip_start, seed=args.seed)
    if args.shots:                      # shot times supplied by hand override the automatic choice
        with open(args.shots) as f:
            picks.update(json.load(f))
    with open(os.path.join(work, "shots.json"), "w") as f:
        json.dump(picks, f, indent=1)

    tl, tx = Timeline(args.film, meta, work), Titles()
    wf, ws, wsp, wal, wb = st["word"]
    tf, tsz, tsp, tb = st["title"]
    sf, ssz, ssp = st["sub"]
    tx.style("Word", wf, ws, wsp, wal, wb, st["colour"], shadow=1.6, outline=1.1)
    tx.style("Open", sf, max(ssz + 6, 24), ssp, 5, 0, st["colour"])
    tx.style("Title", tf, tsz, tsp, 5, tb, st["colour"])
    tx.style("Sub", sf, ssz, ssp, 5, 0)

    marks = dict(b=beat)
    tl.black(INTRO_BEATS * beat)
    if args.opening:
        tx.add(0.15, INTRO_BEATS * beat - 0.05, "Open", args.opening, r"\fad(250,150)")
    words = [w.strip() for w in args.words.split(";")] if args.words else []
    for idx, (name, n, beats) in enumerate(SECTIONS):
        if name == "C":                 # the held shot sits between the two fast halves
            marks["K"] = tl.t
            hold = min(HERO_BEATS * beat, max(beat, picks.get("hero_length", 99) - 0.4))
            tl.clip(picks["hero"][0], HERO_BEATS * beat if hold >= HERO_BEATS * beat else hold, gain=1.0)
            if hold < HERO_BEATS * beat:
                tl.black(HERO_BEATS * beat - hold)
        marks[name] = tl.t
        if idx < len(words) and words[idx]:
            tx.add(tl.t + 0.02, tl.t + 4 * beat, "Word", words[idx], r"\fad(40,160)")
        for start in picks[name]:
            if name == "Q" and st.get("stutter"):
                continue
            tl.clip(start, beats * beat, gain=0.6)
        if name == "Q" and st.get("stutter"):       # each half-beat image plays twice
            for start in picks["Q"][:4]:
                for _ in range(2):
                    tl.clip(start, beats * beat, gain=0.6)
    marks["S"] = tl.t
    tl.black(STOP_BEATS * beat)
    marks["TT"] = tl.t
    tl.black(TITLE_SECONDS)
    tx.add(marks["TT"] + 0.03, marks["TT"] + TITLE_SECONDS, "Title", args.title,
           r"\fad(50,600)\pos(%d,212)" % (427 + tsp // 2))
    if args.subtitle:
        tx.add(marks["TT"] + 1.2, marks["TT"] + TITLE_SECONDS, "Sub", args.subtitle,
               r"\fad(600,600)\pos(%d,%d)" % (427 + ssp // 2, 212 + tsz * 0.36 + 34))
    marks["TC"] = tl.t
    tl.black(CREDIT_SECONDS)
    if args.credit:
        tx.add(marks["TC"] + 0.25, marks["TC"] + CREDIT_SECONDS, "Sub", args.credit, r"\fad(500,900)")
    marks["T"] = round(tl.t, 3)

    ass = os.path.join(work, "titles.ass")
    tx.save(ass)
    print(f"Cutting picture ({marks['T']:.1f} s at {st['bpm']} beats a minute) ...")
    video, film_sound = tl.render(ass, crf=args.crf)
    print(f"Composing the score ({st['about'].lower()}) ...")
    mix = os.path.join(work, "mix.wav")
    score.render(marks, st["music"], film_sound if meta["has_audio"] else None, mix,
                 keep_audio=args.keep_audio, seed=args.seed, loudness=args.loudness)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", mix, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-af", "alimiter=limit=0.94:attack=3:release=80", "-c:a", "aac", "-b:a", "256k",
                    "-shortest", "-movflags", "+faststart", args.out], check=True)
    print(f"Done: {args.out}\nWorking files (shot list, titles, stems): {work}")


def main(argv=None):
    p = argparse.ArgumentParser(prog="trailer_creator", description="Cut a beat-synced trailer from any film.")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("styles", help="list the available styles")
    a = sub.add_parser("analyze", help="list the shots found in a film")
    a.add_argument("film")
    a.add_argument("--scene-threshold", type=float, default=0.25)
    m = sub.add_parser("make", help="make a trailer")
    m.add_argument("film")
    m.add_argument("--style", default="symphonic", choices=sorted(STYLES))
    m.add_argument("--title", required=True, help="main title, shown at the end")
    m.add_argument("--subtitle", default="", help="smaller line under the title")
    m.add_argument("--credit", default="", help="final card, for example 'DIRECTED BY ...'")
    m.add_argument("--opening", default="", help="text on the opening black card")
    m.add_argument("--words", default="", help="up to four words or phrases, separated by semicolons, one per section")
    m.add_argument("--out", default="trailer.mp4")
    m.add_argument("--seed", type=int, default=1, help="change this to get a different choice of shots")
    m.add_argument("--until", type=float, default=0.9, help="only use this fraction of the film, to protect the ending")
    m.add_argument("--skip-start", type=float, default=0.0, help="ignore this many seconds at the start (logos, credits)")
    m.add_argument("--shots", help="JSON file of shot start times to use instead of the automatic choice")
    m.add_argument("--bpm", type=float, help="override the style's tempo")
    m.add_argument("--keep-audio", type=float, default=0.3, help="how much of the film's own sound to keep (0 to 1)")
    m.add_argument("--loudness", type=float, default=-13.5, help="level of the score in the loudest section, in dB")
    m.add_argument("--scene-threshold", type=float, default=0.25, help="lower finds more cuts")
    m.add_argument("--crf", type=int, default=16, help="picture quality: lower is better and larger")
    m.add_argument("--workdir", help="keep working files here")
    args = p.parse_args(argv)
    if args.cmd == "styles":
        for name in sorted(STYLES):
            print(f"{name:11s} {STYLES[name]['bpm']:>3} bpm   {STYLES[name]['about']}")
    elif args.cmd == "analyze":
        meta, shots = analyze.find_shots(args.film, threshold=args.scene_threshold)
        json.dump(dict(film=meta, shots=shots), sys.stdout, indent=1)
        print()
    else:
        build(args)


if __name__ == "__main__":
    main()
