"""Run the synthesis engine for one trailer and write the mixed soundtrack."""
import os

ENGINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "synth_engine.py")


def render(marks, music, film_sound, out_path, keep_audio=0.3, seed=1, loudness=-13.5):
    """marks: section times from the edit; music: an ensemble name from synth_engine.STYLES."""
    ns = dict(sr=48000, T=marks["T"], SEED=seed)
    with open(ENGINE, encoding="utf-8") as f:
        exec(compile(f.read(), ENGINE, "exec"), ns)
    if music not in ns["STYLES"]:
        raise SystemExit(f"Unknown ensemble '{music}'. Choose from: {', '.join(sorted(ns['STYLES']))}")
    ns["STYLES"][music](marks)
    ns["mixdown"](film_sound, out_path, stop=marks["S"], ref=(marks["C"], marks["S"]), target=loudness, keep_audio=keep_audio)
