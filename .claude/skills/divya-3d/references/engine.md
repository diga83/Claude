# Engine (`divya3d/`)

| File | Gives you |
|---|---|
| `body.py` | `Body(morphs)`: anatomical human from MakeHuman's CC0 mesh. `.rig()`, `.pose({bone: (x,y,z) degrees})`, `.mesh(name, groups, attrs)`, `.mask(targets)`, `.eyes()` for eye positions |
| `kit.py` | `G` shader helper, `gold()`, `glow()`, `hairmat()`, `Hair` (`.lock()` winds strands round a path), `tube()`, `spline()`, `beads()`, `Surface` (`.ray()`, `.push()` rest things on skin), `aura()`, `light()`, `camera()`, `render()` |
| `shiva.py` | Worked example: face shape, skin, eyes, brows, lashes, jata, moon, rudraksha, Vasuki, trishul, damaru, Ganga, tiger skin with fur, armbands, Kailash |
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
