---
name: divya-3d
description: Divya 3D, the user's own detailed cinematic 3D style for videos about Indian gods and epics (Ramayana, Mahabharata, Puranas), for vertical shorts and widescreen long form. Use whenever the user wants a video, short, episode, scene, character, thumbnail, script or image/video prompt about Hindu gods, goddesses, heroes, asuras or Indian mythology, or says "Divya style", even if they only give a name such as "Hanuman" or "make one on Karna". Produces the script, consistent character sheets, world plates and paste-ready Seedance prompts.
---

# Divya 3D

Highly detailed, feature-film-quality 3D animation of Indian gods: lifelike skin, hand-wrought gold, real silk,
vast worlds, and light that comes from the divine figure itself.

Claude writes the story and every prompt. An image model makes the character sheets and world plates; Seedance on
Higgsfield makes the video. Unless a generator is connected in the session, the user pastes the prompts and brings
results back for review. Say so plainly; never imply Claude rendered a clip it did not.

Read when needed:
- `references/style.md`: the look and the exact STYLE text. Read before writing any prompt.
- `references/characters.md`: how each god looks. Read the entry for everyone on screen.
- `references/worlds.md`: locations, light and colour, divine effects.
- `references/formats.md`: shorts and long-form structure, assembly, publishing.
- `references/example-hanuman.md`: a worked short. Read before the first project.

If installed, also use `higgsfield-seedance-prompt-writer` for prompt structure and `higgsfield-acting-director` for
performance. Where they differ from this skill on look or iconography, this skill wins.

## Workflow

**1. Brief.** Settle in one message, with defaults: story, short (default, 9:16, 30-60 s) or long form (16:9,
5-12 min), narration language (default English). If the user says "you pick", offer three stories.

**2. Story and source.** Name the text the story comes from (e.g. Valmiki Ramayana, Sundara Kanda) and flag where
well-known versions differ. Look it up when unsure. Keep scripture, regional tradition and invention distinct: never
present an invented scene or line as scripture, and never invent a shloka.

**3. Script and shot list.** Show the narration beside one line per shot, then **wait for approval**, because
generation costs credits. Say how many generations the plan needs.

**4. Character sheets, then world plates.** One sheet per character and one plate per location, using the templates in
`style.md`. The user approves each and saves it as a Higgsfield Element with the exact tag given (`@div_hanuman`,
`@loc_ocean`). Approved sheets are reused in every later video: this is what keeps the same face across a channel.
Record approvals in `series/bible.md` in the user's project: tag, look variant, approval date, source story.

**5. Test one shot.** Prompt the hardest hero shot first. Only prompt the rest once the user likes it.

**6. Video prompts.** One standalone prompt per generation in its own code block. Each generation has no memory, so
every one carries its tags, light, STYLE text and locks. Up to 30 s each; prefer 5-12 s for action or many-armed figures.

**7. Review.** When the user shares frames or clips, check them against the list below. Change one thing per retry and
keep everything that worked word for word.

**8. Assembly.** Give the edit order, narration timing, captions, music and sound cues from `formats.md`.

## Rules for every prompt
- English, positive phrasing, visible facts. "Two arms, one bow in the left hand", not "no extra arms".
- State the arm count and what every hand holds, even though the sheet shows it. Hands drift first.
- Tag only what is in the shot. Keep appearance text to a short anchor; the sheet carries the rest.
- Original faces only: never the likeness of a living person, an actor, or a character design from a film, TV show,
  game or another channel.
- On-screen text, Sanskrit and captions are added in the edit, because models misspell them.

## Respect
These are worshipped deities. Keep them dignified, in complete traditional dress, never sexualised, mocked or used for
gore. Show battle through light, shockwave, dust and falling weapons. Demons are formidable, not caricatures of any real
community. Avoid claims that set one tradition against another.

## Review checklist
1. Same face, skin tone, crown and jewellery as the approved sheet?
2. Correct number of arms and heads; each hand holds the correct single object?
3. Signature marks present (tilak, third eye, peacock feather, broken tusk)?
4. Weapon whole, scale right against people and buildings, feet in contact with the ground?
5. Light comes from the stated direction; aura in that deity's colour?
6. Eyes alive and looking at something specific?
7. No stray text, extra limbs or modern objects?
8. Does the picture match the words being spoken?
