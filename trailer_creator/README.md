# Trailer creator

Cuts a short, beat-synced trailer from any film: it finds the shots, picks a spread of
them in story order, cuts them to the beat, adds titles, and writes a score to match.

The picture is left alone. There is no colour grading, sharpening, scaling or letterbox;
the trailer comes out at the film's own size and frame rate.

## What you need

- Python 3.9 or later
- numpy
- ffmpeg, built with libass and libx264 (the standard builds have both)

```bash
pip install numpy
```

Run the commands below from the folder that contains `trailer_creator/`.

## Make a trailer

```bash
python -m trailer_creator make film.mp4 --style symphonic --title "MY FILM" --subtitle "A STORY" --credit "DIRECTED BY ME" --out trailer.mp4
```

Add words that appear over the picture, one per section, separated by semicolons:

```bash
python -m trailer_creator make film.mp4 --style choir --title "MY FILM" --opening "FROM AN OLD TALE" --words "A KING;A FISH;A WARNING;A FLOOD"
```

A trailer runs 30 to 40 seconds, depending on the style's tempo.

## Styles

```bash
python -m trailer_creator styles
```

| Style | Beats a minute | Ensemble | Lettering |
|---|---|---|---|
| symphonic | 132 | Short strings, brass, timpani, marching snare | Cinzel, gold |
| wardrums | 140 | Percussion only over a low drone | Anton |
| tabla | 150 | Tabla and fast sitar over a tanpura drone | Yeseva One |
| electronic | 128 | Synth bass, kick, arpeggios, chord stabs | Space Mono |
| choir | 120 | Rhythmic choir, low brass, bass drum, bell | Cormorant, gold |
| piano | 144 | Piano arpeggios, plucked strings, full strings | Garamond italic |
| temple | 138 | Double-reed melody, temple drumming, hand cymbals | Marcellus, gold |
| fanfare | 126 | Major-key brass fanfare, timpani, snare | Bebas Neue |
| clockwork | 160 | Ticking clock, short low strings, brass swell | Bebas Neue |
| breakbeat | 170 | Syncopated kick and snare, sub bass, string stabs | Montserrat |

## How a trailer is laid out

Every style uses the same plan, measured in beats:

1. An opening black card (4 beats), with `--opening` text if given.
2. Eight shots at two beats each.
3. Sixteen shots at one beat each.
4. One held shot (8 beats): the longest bright shot from the later part of the film.
5. Twelve shots at one beat each, then eight at half a beat.
6. Two beats of black and silence.
7. The title (5.2 seconds), then the credit card (3.4 seconds).

## Choosing the shots

By default the tool spreads its choices evenly through the film, in order, and skips
shots that are very dark or shorter than 1.2 seconds.

- `--seed 2` (or any number) gives a different choice of shots.
- `--until 0.9` uses only the first 90% of the film, so the ending is not given away. Lower it to hold back more.
- `--skip-start 30` ignores the first 30 seconds (logos, opening credits).
- `--scene-threshold 0.25` controls cut detection; lower finds more cuts.

To choose shots yourself, run once with `--workdir work`, edit `work/shots.json`, and pass
it back with `--shots`. The file lists a start time in seconds for every shot:

```json
{"A": [12.0, 40.5, 71.2, 95.0, 120.3, 150.0, 181.4, 210.9],
 "hero": [640.0]}
```

Sections you leave out keep the automatic choice. `A` needs 8 times, `B` 16, `C` 12, `Q` 8, `hero` 1.

To see every shot the tool found:

```bash
python -m trailer_creator analyze film.mp4 > shots_found.json
```

## Sound

- The score is synthesized with numpy. The instruments are approximations, not recordings.
- `--keep-audio 0.3` sets how much of the film's own sound stays under the music (0 removes it, 1 is loud).
- `--loudness -13.5` sets the level of the score in its loudest section, in dB.
- `--bpm 120` overrides a style's tempo.

## Limits

- Shot choice is automatic and does not understand the story. It will sometimes pick a dull
  shot or one that reveals too much; change `--seed`, lower `--until`, or edit `shots.json`.
- It does not use dialogue. Lines of speech are not detected or protected from being cut mid-word.
- It was developed and tested on one film (854x480, 30 frames a second, 36 minutes).
  Other sizes and frame rates should work but have not been tried.
- Long films take longer to scan: finding the shots reads the whole film once.

## Adding a style

A style is an entry in `styles.py` (tempo and lettering) that names an ensemble in
`synth_engine.py`. An ensemble is a function that receives the section times and places notes:

```python
def st_mine(M):
    b = M['b']                      # one beat, in seconds
    for i, t in steps(M['A'], M['S'], b):
        addn(kick(1.0), t)          # a kick drum on every beat
    finish(M, [110.0, 164.81, 220.0])   # the title chord
STYLES['mine'] = st_mine
```

`M` holds the times of each section: `A`, `B`, `K` (the held shot), `C`, `Q`, `S` (the stop),
`TT` (title) and `TC` (credit).

## Files

| File | What it does |
|---|---|
| `__main__.py` | The command line and the trailer plan |
| `analyze.py` | Finds shots and chooses which to use |
| `edit.py` | Cuts picture and film sound with ffmpeg; writes the titles |
| `styles.py` | Tempo and lettering for each style |
| `score.py` | Runs the synthesis engine for one trailer |
| `synth_engine.py` | Instruments, ensembles and the final mix |
| `fonts/` | Bundled typefaces (SIL Open Font License) |
