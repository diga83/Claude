# The Divya look

## Seven signatures
1. **Heroic realism.** Realistic anatomy, idealised: calm symmetrical face, large lotus-petal eyes, long limbs. Clearly
   3D-animated cinema, neither a photo of a person nor a toy cartoon.
2. **Living divine skin.** Fine pores, soft light passing through ears and fingers, a faint inner radiance. Blue skin is
   a deep natural pigment with warm undertones in the lips and palms, not body paint.
3. **Temple gold.** Hand-wrought antique gold with granulation, engraved vines, rubies, emeralds and pearls; tiny scratches.
4. **Real cloth.** Heavy handwoven silk with visible zari thread, weighty folds, edges moving in wind.
5. **Prabha, the aura.** Thin gold filigree light behind the head, turning slowly, in the deity's colour. Quiet at rest,
   it widens when power is used. This is the channel's signature: include it in every deity's hero shot.
6. **Two lights.** One warm key (sun, fire, lamp) against one cool world tone (ocean, night, snow).
7. **Awe through scale.** A tiny human, bird, tree or temple in frame whenever a god reveals power.

## STYLE text: paste unchanged into each prompt's STYLE block
```
Premium feature-film 3D animation, heroic realism, richly detailed. Skin with fine pores and soft subsurface glow, antique hand-wrought temple gold with engraved vines and gemstones, heavy handwoven silk with visible gold thread, individually groomed hair strands. Physically based light, volumetric haze, deep natural shadows, soft highlight roll-off, fine film grain, real-time motion.
```

## Character sheet template (image model, 16:9)
```
Character reference sheet of [NAME], [ROLE], for a premium 3D animated film. Plain mid-grey studio background, soft even light.
Left: full-body front view, relaxed standing pose, feet visible. Centre: full-body three-quarter view and full-body back view. Right: large face close-up with a calm expression, and one detail of the crown and jewellery.
The same single character in every view, identical face, costume and proportions.
LOOK: [LOOK from characters.md]
HANDS: [HANDS from characters.md]
STYLE: [STYLE text above, first two sentences]
Original face design. Clean image free of lettering.
```
The aura is left off the sheet and added per shot, so the reference stays clean. If hands fail on a many-armed deity,
approve the body first, then edit the hands and attributes one at a time.

## World plate template (image model, in the video's aspect ratio)
```
Wide environment view of [PLACE], empty of characters, for a premium 3D animated film.
FOREGROUND: [..] MIDGROUND: [..] BACKGROUND: [..]
LIGHT: [source, direction from camera, Kelvin]. ATMOSPHERE: [haze %, wind, particles]. SCALE: [one familiar object].
STYLE: [STYLE text]
```

## Video prompt template (Seedance)
```
SCENE CONTEXT
[1-2 sentences.]

ACTIVE REFERENCES
@div_[name] = [Name]: defines face, body, costume and jewellery. [Skin], [n] arms, [what each hand holds]. 100% matches the reference.
@loc_[place] = defines architecture, landscape and palette.

FIRST FRAME / BLOCKING
[Who is where, facing where; foreground, midground, background.]

FORMAT MODE
[One continuous shot, the camera does not cut on its own. | Timed stages with HARD CUT times.]

OPTICS
[Shot size, FOV from: 107, 84, 63, 47, 29, 18, 12 degrees.]

CAMERA
[Height, movement, speed, motivation.]

ACTION
[Beats in order, cause then effect, each ending in a clear state.]

PERFORMANCE
[What the character is trying to do; where the eyes go.]

PHYSICS
[Weight of gold and cloth, dust, water, contact.]

LIGHTING
[Key, fill, Kelvin, haze %. Aura: thin turning gold filigree in the deity's colour behind the head.]

AUDIO
[Ambience and effects only; narration and music are added in the edit.]

STYLE
[STYLE text.]

POSITIVE LOCKS
[Face and costume match the reference throughout. Arm count. Hand contents. Clean frame free of lettering.]
```

## Camera habits
- Reveal order: feet or weapon, then silhouette, then eyes. The full face is earned.
- Low angle for power (47-63 degrees), eye level for tenderness (18-29), high and far for loneliness (84-107).
- Slow and heavy for gods; fast camera only for weapons and flight. One motivated move per shot.
