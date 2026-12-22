---
name: divya-3d
description: Divya 3D, the user's own detailed cinematic 3D style for videos about Indian gods and epics (Ramayana, Mahabharata, Puranas), for vertical shorts and widescreen long form. Modelled and rendered in code with Blender Cycles, no AI video service. Use whenever the user wants a video, short, episode, scene, character, image or thumbnail about Hindu gods, goddesses, heroes, asuras or Indian mythology, or says "Divya style", even if they only give a name such as "Hanuman" or "make one on Karna".
---

# Divya 3D

Detailed 3D Indian gods: anatomical bodies, pored skin, strand-by-strand hair, engraved gold, and light that comes from
the divine figure. Everything is built and rendered here by the Python engine in `divya3d/` (Blender's `bpy`, Cycles).
**Do not route the user to Higgsfield, Seedance or any AI video or image service: they have said no to that.**

Read when needed: `references/engine.md` before building anything; `references/characters.md` for everyone on screen;
`references/worlds.md` for places, light and effects; `references/formats.md` for shorts, long form and publishing.

## Status: be honest about it
- Working: Shiva (portrait, eyes open or shut, hand poses, blue throat), Parvati (portrait, hand on Shiva), Samudra Manthan
  ocean set, narration, word-by-word captions, original score and effects, 9:16 film assembly.
  Finished example: `divya3d/films/neelkanth/`, video in `divya3d/renders/neelkanth.mp4`.
- Motion is **layered**: detailed 3D stills moved in 2.5D (camera, breath, blink, hair, water, smoke). Characters do not turn,
  walk or talk. A fully rendered HD frame takes 4-8 minutes on 4 CPU cores, so say this before promising motion.
- Not built yet: other gods, full-body shots, true character animation, lip sync, 16:9. Update this list as they arrive.

## Workflow
1. **Brief** in one message, with defaults: story, short (9:16, 30-60 s) or long form (16:9), language (English).
2. **Story and source.** Name the text it comes from and flag where versions differ. Never present an invented scene as
   scripture and never invent a shloka.
3. **Script and shot list**, with an estimated render time from a real test frame. Wait for approval.
4. **Characters first.** Build one god at a time and show a still. An approved god is reused in every later video.
5. **Shots.** Low-resolution still of every shot, look at each one, then motion, then the final render.
6. **Assembly.** Narration, captions, music and grade.

## Look rules
- Heroic realism: idealised, calm, large lotus eyes. Slight asymmetry keeps faces alive.
- Warm key from one side against a cool world; rim lights separate hair from background.
- Prabha, the thin filigree aura behind the head, in the deity's colour, always dimmer than the face.
- Shallow depth of field, slow camera, a tiny familiar object for scale when power is shown.
- Original faces only: never a real person, an actor, or a design from a film, show or game.

## Respect
These are worshipped deities: dignified, properly dressed, never sexualised, mocked or gory. Show battle through light,
shockwave and dust. Do not set one tradition against another.

## Check every render before showing it
Correct arms, heads and hand contents · sacred marks right (tilak, third eye, feather, tusk) · nothing poking through hair or
skin · no seams, floating beads or cropped weapons · eyes looking at something · face brighter than the aura.
