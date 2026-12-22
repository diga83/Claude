# Engine (`divya3d/`)

| File | Gives you |
|---|---|
| `body.py` | `Body(morphs)`: anatomical human from MakeHuman's CC0 mesh. `.rig()`, `.pose({bone: (x,y,z) degrees})`, `.mesh(name, groups, attrs)`, `.mask(targets)`, `.eyes()` for eye positions |
| `kit.py` | `G` shader helper, `gold()`, `glow()`, `hairmat()`, `Hair` (`.lock()` winds strands round a path), `tube()`, `spline()`, `beads()`, `Surface` (`.ray()`, `.push()` rest things on skin), `aura()`, `light()`, `camera()`, `render()` |
| `shiva.py` | Worked example: face shape, skin, eyes, brows, lashes, jata, moon, rudraksha, Vasuki, trishul, damaru, Ganga, tiger skin with fur, armbands, Kailash |
| `parvati.py`, `ocean.py` | Parvati; Samudra Manthan set, cameras C (wide), D (pullers), E (poison) |
| `narrate.py` | Local Kokoro voice, line and word timings checked with Whisper |
| `films/<name>/` | `script.json`, `plates.py` (3D stills), `masks.py`, `sound.py` (score, effects, mix), `comp.py` (motion, captions, encode) |
| `grade.sh in out` | Bloom, vignette, grain |

## Setup in a fresh session
```bash
python3 -m venv ~/bv && ~/bv/bin/pip install bpy
```
```bash
git clone --depth 1 https://github.com/makehumancommunity/makehuman ~/makehuman
```
```bash
MAKEHUMAN_DATA=~/makehuman/makehuman/data ~/bv/bin/python divya3d/shiva.py out.png 432 24 bust
```
`bpy` needs the Python version its current release targets (3.13 for Blender 5.3). Use only MakeHuman's **assets**, which
are CC0; its program code is AGPL, so do not copy code from it.

## Conventions
Metres, z up, the figure faces -y, its left is +x (camera right). `EZ` is eye height: place face details relative to it.
The `rest` attribute holds unposed positions, so painted marks stay put when the figure moves. `hp()` maps an unposed head point to the
posed head. Pose first, then build `Surface`, then hair and ornaments.

## A new god
Copy `shiva.py`; change `MORPH` (options are the file names in `data/targets`; `~` means both sides), skin colours, hair,
crown, ornaments, weapon, world and aura colour. Take iconography from `characters.md`.

## Lessons
- Check detail with a crop, a fraction of the time of a full frame: add `"(.38,.78,.0,.34)"` (left, right, bottom, top) after `bust`, at width 1080.
- Build pelts and garments first, then `Surface(body, garment)`, so beads and hair rest on top of them.
- Coils need rope spacing wider than the rope radius, or they merge into one soft lump.
- Preview at 432 wide, 24 samples (about 45 s on 4 CPU cores). Judge hair only at full size: denoising blurs it.
- Masks built on `prof` or similar must fade to 0 at the ends, or they draw a line down the whole body.
- Emissive parts above strength 2 go flat white. Keep the third eye skin-toned with a thin glow, or it reads as a wound.
- `tube(..., up=)` sets which way a flattened section faces; keep `up` off-parallel to the path.
- Each render ends with a saved path and a `RENDER n s` line: use it to estimate a video as frames x seconds.

## Making a film
Copy `films/neelkanth/` and work in this order. Two environments: the `bpy` one for plates, and a Python 3.12 one with
`kokoro-onnx faster-whisper scipy pillow opencv-python-headless` for everything else.
1. `script.json`: `say` can respell a name for the voice; captions use the correct spelling. "Neelkahnt" is the spelling used so far (not yet confirmed by the user);
   test spellings by transcribing them, because some respellings of "kanth" sound like a swear word.
2. `KOKORO_DIR=<models> HF_HUB_DISABLE_XET=1 python narrate.py <film folder> am_onyx`, then `python sound.py`.
3. `plates.py <set> <out dir> 360 16` for previews, `1080 32` for finals (about an hour for 17 plates; run in background).
4. `comp.py <plates> sheet out.jpg 1,5,9` for a contact sheet at those seconds; `comp.py <plates> out.mp4` for the film (about 5 minutes).
5. Check the encoded file: frame count, black or frozen stretches, loudness near -15 LUFS, and a Whisper transcript of the mix.

Film lessons: keep 3 workers, 4 run out of memory; never run two encodes at once · keep smoke and light effects off the face ·
fill sky and sea behind solids before moving them, or edges ghost · captions sit at y 1400 of 1920, clear of app buttons.
