import type { Character, Location } from '../types';
import type { GENRES, TONES } from './options';

type Genre = (typeof GENRES)[number];
type Tone = (typeof TONES)[number];

/**
 * Material for the offline generator. Each premise combines with any lead and
 * any place in its genre. Slots: {lead} "a night-shift locksmith", {role}
 * "the locksmith", {name}, {place}, {obj} "the brass key", {Obj} title case.
 */
export interface GenrePack {
  leads: (Omit<Character, 'id' | 'lighting'> & { lead: string; role: string })[];
  places: (Omit<Location, 'id'> & { place: string })[];
  objects: string[];
  premises: { title: string; logline: string; hook: string; ending: string }[];
}

export const GENRE_PACKS: Record<Genre, GenrePack> = {
  Thriller: {
    leads: [
      { name: 'Mara Voss', lead: 'a night-shift locksmith', role: 'the locksmith', anchors: 'woman in her mid-40s, silver-streaked black hair in a low knot, thin scar through the left eyebrow', wardrobe: 'waxed olive work jacket, canvas tool roll on the hip' },
      { name: 'Idris Kane', lead: 'a court stenographer', role: 'the stenographer', anchors: 'man in his late 30s, close-cropped hair, wire-rimmed glasses, ink-stained right thumb', wardrobe: 'charcoal wool suit, loosened burgundy tie' },
      { name: 'Tove Lind', lead: 'a harbour pilot', role: 'the pilot', anchors: 'woman in her 50s, wind-burned cheeks, cropped white hair, pale grey eyes', wardrobe: 'orange deck jacket with a reflective band, black wool cap' },
    ],
    places: [
      { name: 'Shuttered bank', place: 'a shuttered bank branch', anchors: 'art deco teller windows, green marble counter, brass numbers on the vault door', dressing: 'dust sheets, toppled queue posts, a stopped wall clock', lighting: 'thin street light through half-closed blinds' },
      { name: 'Ferry terminal', place: 'an empty ferry terminal', anchors: 'long rows of blue moulded seats, rain-streaked glass wall facing black water', dressing: 'flickering departure board, one abandoned suitcase', lighting: 'greenish overhead tubes and wet reflections' },
      { name: 'Records basement', place: 'a records basement', anchors: 'narrow aisles of steel shelving, low concrete ceiling, painted yellow floor line', dressing: 'numbered archive boxes, a rolling ladder', lighting: 'motion-sensor lamps that click off one aisle at a time' },
    ],
    objects: ['brass key', 'unlabelled tape', 'visitor log', 'second phone', 'red envelope'],
    premises: [
      { title: 'The {Obj}', logline: '{lead} is called to {place} and finds the {obj} waiting, tagged in their own handwriting.', hook: '{name} turns over the tag on the {obj} and reads their own name.', ending: '{name} writes the same tag again, hands steady, and leaves the {obj} for the next version of the night.' },
      { title: 'Eleven Minutes Unaccounted', logline: 'Reviewing footage from {place}, {lead} spots eleven missing minutes and the {obj} that appears after them.', hook: 'The {obj} blinks into existence between two frames of security footage.', ending: '{name} looks up from the monitor and sees the {obj} on the desk beside them.' },
      { title: 'Nobody Signed for It', logline: 'When the {obj} arrives at {place}, {lead} has until dawn to learn who sent it, and why they were expected.', hook: 'A courier sets down the {obj} and says, "You are late."', ending: '{name} opens the door to the sender and finds only a mirror propped in the hall.' },
      { title: 'The Quiet Exit', logline: 'Trapped in {place} with a stranger, {lead} realises the {obj} is the only thing either of them came for.', hook: 'Every exit light goes out at once, except the one above the {obj}.', ending: '{name} slides the {obj} across the floor and walks out through the door the stranger was guarding.' },
      { title: 'Second Witness', logline: '{lead} testified that {place} was empty. Then someone returns the {obj} they left behind there.', hook: 'A gloved hand places the {obj} on the table: "You forgot this."', ending: '{name} picks up the phone, breathes in, and changes the story.' },
    ],
  },
  'Sci-Fi': {
    leads: [
      { name: 'Juno Adeyemi', lead: 'a satellite repair technician', role: 'the technician', anchors: 'woman in her early 30s, tight coiled hair under a headset, small crescent tattoo behind the right ear', wardrobe: 'patched white pressure suit with a faded yellow shoulder stripe' },
      { name: 'Emil Sato', lead: 'a memory archivist', role: 'the archivist', anchors: 'man in his 60s, trimmed grey beard, one cloudy eye, careful hands', wardrobe: 'high-collared indigo coat, thin white cotton gloves' },
      { name: 'Unit Wren', lead: 'a decommissioned survey robot', role: 'the robot', anchors: 'waist-high rover, single amber lens, dented left panel, one squeaking wheel', wardrobe: 'faded mission decals, a knotted red cord on the antenna' },
    ],
    places: [
      { name: 'Relay station', place: 'a silent relay station', anchors: 'curved white corridor, round windows onto a ringed planet, exposed cable trays', dressing: 'drifting tools, handwritten notes taped by the hatch', lighting: 'pale planet glow and small status lamps' },
      { name: 'Seed vault', place: 'a seed vault under the ice', anchors: 'frost-rimmed tunnel, endless drawers with glass fronts, steel blast door', dressing: 'paper labels in many languages, a single green sprout under glass', lighting: 'blue-white strip lamps in cold haze' },
      { name: 'Dry seabed', place: 'a dry seabed', anchors: 'cracked salt plain, stranded cargo ships leaning on the horizon', dressing: 'half-buried antenna dishes, wind-carved ridges', lighting: 'low copper sun through dust' },
    ],
    objects: ['last signal', 'glass seed', 'borrowed memory', 'return beacon', 'unsent message'],
    premises: [
      { title: 'The {Obj}', logline: 'Alone at {place}, {lead} receives the {obj}, dated forty years after everyone left.', hook: 'A dead console wakes and shows one line: "Is it still you?"', ending: '{name} types a single word, and somewhere far off a second light comes on.' },
      { title: 'Low Orbit Lullaby', logline: '{lead} finds that the {obj} hums back when sung to, and that {place} has started to listen.', hook: '{name} hums while working. The {obj} finishes the melody.', ending: 'Every light in {place} pulses in time as {name} stops singing and the song goes on.' },
      { title: 'Spare Parts for a Planet', logline: 'To restart {place}, {lead} must give up the {obj}, the only thing they kept from home.', hook: 'A slot in the wall is exactly the shape of the {obj}.', ending: 'The {obj} clicks into place, and for the first time in a century, it rains.' },
      { title: 'Version Nine', logline: '{lead} wakes at {place} beside the {obj} and eight sets of instructions in their own voice.', hook: 'A recording says, "If you are hearing this, do not touch the {obj}."', ending: '{name} starts recording message nine, and leaves the warning out.' },
      { title: 'The Long Receipt', logline: 'Something has been buying Earth one object at a time, and {lead} has just been invoiced for the {obj}.', hook: 'A printer at {place} spits out a receipt: one {obj}, paid in full.', ending: '{name} turns the receipt over and finds the next item listed is the sky.' },
    ],
  },
  Horror: {
    leads: [
      { name: 'Nell Harrow', lead: 'a live-in caretaker', role: 'the caretaker', anchors: 'woman in her 30s, long auburn braid, dark circles under hazel eyes', wardrobe: 'moss-green cardigan with a missing button, heavy key ring' },
      { name: 'Father Osei', lead: 'a retired priest', role: 'the priest', anchors: 'man in his 70s, close white beard, deep forehead lines, slight stoop', wardrobe: 'worn black overcoat, no collar, wooden cane' },
      { name: 'Dana Reyes', lead: 'an overnight radio host', role: 'the host', anchors: 'woman in her late 40s, short dark curls, chipped front tooth', wardrobe: 'oversized plaid shirt, large studio headphones round the neck' },
    ],
    places: [
      { name: 'Hill house', place: 'a house with one extra room', anchors: 'peeling floral wallpaper, a staircase that turns twice, seven identical doors', dressing: 'covered mirrors, a rocking chair facing the wall', lighting: 'one oil lamp and deep shadow' },
      { name: 'Drowned chapel', place: 'a chapel on the marsh', anchors: 'waterlogged pews, leaning bell tower, reeds growing through the floor', dressing: 'unlit candles, a hymn board with the wrong numbers', lighting: 'grey fog glow through broken windows' },
      { name: 'Radio tower', place: 'a hilltop radio station', anchors: 'wood-panelled booth, thick glass, one red bulb over the door', dressing: 'reel tapes, cold coffee cups, a wall map full of pins', lighting: 'dim desk lamp and the red bulb' },
    ],
    objects: ['music box', 'eighth door', 'answering machine', 'painted chair', 'covered mirror'],
    premises: [
      { title: 'The {Obj}', logline: '{lead} was given one rule for {place}: never be the second person to notice the {obj}.', hook: 'The {obj} has moved a hand-width to the left since the last shot.', ending: '{name} finally looks away. The {obj} does not.' },
      { title: 'It Knows the Stairs', logline: 'Each night at {place}, footsteps climb one stair further. Tonight they reach {lead} and the {obj}.', hook: 'Footsteps. Then a pause, exactly as long as a held breath.', ending: 'The footsteps begin again, going down, in {name}\'s own shoes.' },
      { title: 'Keep the Lamp Lit', logline: 'With oil for one more hour, {lead} must decide whether the {obj} fears the dark or only waits for it.', hook: 'The flame bends toward the {obj}. There is no wind.', ending: '{name} blows out the lamp first.' },
      { title: 'Caller on Line Two', logline: 'A voice keeps describing {place} to {lead}, one second before each thing happens to the {obj}.', hook: 'A voice on the line says, "Don\'t turn round yet."', ending: 'The voice says, "Now." {name} is already smiling.' },
      { title: 'Seven Places Set', logline: '{lead} lives alone at {place}, but every evening the table is laid for seven around the {obj}.', hook: 'Six empty chairs slide in together.', ending: '{name} sits down in the last chair and finds it warm.' },
    ],
  },
  Drama: {
    leads: [
      { name: 'Rosa Medina', lead: 'a widowed piano tuner', role: 'the tuner', anchors: 'woman in her late 60s, white hair pinned with a pencil, knotted knuckles, warm brown eyes', wardrobe: 'navy work apron over a cream blouse, reading glasses on a cord' },
      { name: 'Callum Byrne', lead: 'a long-haul driver', role: 'the driver', anchors: 'man in his 50s, sandy stubble, sunburnt left forearm, tired blue eyes', wardrobe: 'faded denim jacket, frayed grey cap' },
      { name: 'Amina Yusuf', lead: 'a hospital night cleaner', role: 'the cleaner', anchors: 'woman in her 40s, patterned headscarf, strong brows, small gold nose stud', wardrobe: 'pale blue uniform, soft white shoes' },
    ],
    places: [
      { name: 'Family kitchen', place: 'a kitchen being packed into boxes', anchors: 'yellow tiled walls, round wooden table, height marks pencilled on the door frame', dressing: 'half-filled boxes, one unpacked mug', lighting: 'soft window light with drifting dust' },
      { name: 'Village hall', place: 'a village hall on its last night', anchors: 'sprung wooden floor, small curtained stage, high arched windows', dressing: 'stacked chairs, sagging paper garlands', lighting: 'warm wall lamps and long shadows' },
      { name: 'Bus shelter', place: 'a rural bus shelter', anchors: 'concrete shelter painted sea green, long straight road, flat fields', dressing: 'faded timetable, a jar of wildflowers', lighting: 'pale overcast sky' },
    ],
    objects: ['unposted letter', 'spare key', 'father\'s watch', 'last photograph', 'cracked teacup'],
    premises: [
      { title: 'The {Obj}', logline: '{lead} returns to {place} for the {obj} and finds the one person they hoped had already gone.', hook: '{name} and a stranger reach for the {obj} at the same moment.', ending: 'The two of them leave it where it is, and walk out together.' },
      { title: 'What the House Kept', logline: 'Clearing {place}, {lead} finds the {obj} and a reason to forgive someone too late.', hook: '{name} finds the {obj} taped under a drawer, wrapped in a birthday card.', ending: '{name} reads the card aloud to the empty room.' },
      { title: 'Quarter to Goodbye', logline: '{lead} has fifteen minutes at {place} to say what the {obj} never could.', hook: 'A clock reads 5:45. {name} has already missed two chances to speak.', ending: 'The clock reads 6:00. {name} says it to the closing door, and the door opens again.' },
      { title: 'Small Repairs', logline: 'Every week {lead} mends the same {obj} at {place} for someone who breaks it on purpose.', hook: '{name} sees the {obj} is broken in the same place as last week.', ending: 'This week it comes back whole, with two cups of tea.' },
      { title: 'Practice Run', logline: '{lead} rehearses a difficult apology at {place}, using the {obj} as a stand-in.', hook: '{name} says to the {obj}, "I should have called."', ending: 'Behind {name}, a voice answers, "Yes. You should."' },
    ],
  },
  Comedy: {
    leads: [
      { name: 'Barnaby Finch', lead: 'an overqualified mall Santa', role: 'the Santa', anchors: 'man in his 50s, real white beard, round red cheeks, half-moon glasses', wardrobe: 'slightly too small red velvet suit, sensible brown loafers' },
      { name: 'Priya Nair', lead: 'a very serious parking attendant', role: 'the attendant', anchors: 'woman in her 30s, severe black bob, unblinking stare', wardrobe: 'immaculate grey uniform, three pens in the breast pocket' },
      { name: 'Gus', lead: 'a dog who has been promoted', role: 'the dog', anchors: 'scruffy tan terrier, one folded ear, white chest patch', wardrobe: 'small blue necktie, laminated staff badge' },
    ],
    places: [
      { name: 'Open-plan office', place: 'a painfully open-plan office', anchors: 'white desks to the horizon, motivational posters, one struggling ficus', dressing: 'sticky notes on everything, a gong for good news', lighting: 'bright, even ceiling panels' },
      { name: 'Garden centre', place: 'a rival garden centre', anchors: 'long greenhouse aisles, a wall of gnomes, squeaking trolleys', dressing: 'hand-painted sale signs, a fountain that sprays sideways', lighting: 'clear greenhouse daylight' },
      { name: 'Community pool', place: 'a community pool', anchors: 'turquoise tiles, tall lifeguard chair, a very long list of rules', dressing: 'foam noodles, one inflatable flamingo', lighting: 'bright reflections rippling on the ceiling' },
    ],
    objects: ['office kettle', 'emergency trombone', 'prize marrow', 'suggestion box', 'tiny trophy'],
    premises: [
      { title: 'The {Obj} Incident', logline: '{lead} opens a full investigation into who moved the {obj} at {place}.', hook: '{name} wraps tape round the {obj} like a crime scene.', ending: 'The culprit is {name}. {name} issues a stern warning, to {name}.' },
      { title: 'Employee of the Minute', logline: 'At {place}, awards are now given every sixty seconds, and {lead} will not lose to the {obj}.', hook: 'The {obj} wins. The applause goes on far too long.', ending: 'The {obj} gives a better acceptance speech than anyone expected.' },
      { title: 'Per My Last Memo', logline: '{lead} and the {obj} communicate only by increasingly formal notes at {place}.', hook: '{name} pins up a note. A reply is already underneath it.', ending: 'The final note says "Lunch?" and there are two sandwiches.' },
      { title: 'Training Day', logline: '{lead} has one afternoon to teach the staff of {place} how to use the {obj}. Nobody knows what it does.', hook: '{name} says, "Rule one of the {obj}: we do not ask about the {obj}."', ending: 'The {obj} turns on. Everyone claps. Nobody knows why.' },
      { title: 'Grand Reopening', logline: '{place} has reopened nine times this month. {lead} is sure the {obj} will make it stick.', hook: 'A ribbon is cut. Behind it is another ribbon.', ending: '{name} hangs a fresh sign: "Grand Re-Reopening".' },
    ],
  },
  Romance: {
    leads: [
      { name: 'Leo Marchetti', lead: 'a map restorer', role: 'the restorer', anchors: 'man in his 30s, loose dark curls, faint freckles, quiet half-smile', wardrobe: 'rolled linen sleeves, brown leather apron' },
      { name: 'Hana Kim', lead: 'a train announcer', role: 'the announcer', anchors: 'woman in her early 30s, shoulder-length black hair, small silver hoops', wardrobe: 'station-blue blazer, soft yellow scarf' },
      { name: 'Winifred Cole', lead: 'an 80-year-old dance teacher', role: 'the teacher', anchors: 'woman in her 80s, silver chignon, upright posture, bright green eyes', wardrobe: 'plum wrap dress, scuffed dance shoes' },
    ],
    places: [
      { name: 'Platform nine', place: 'a small railway platform', anchors: 'iron canopy, round station clock, single bench facing the tracks', dressing: 'potted geraniums, chalked arrivals board', lighting: 'golden low sun along the rails' },
      { name: 'Rooftop garden', place: 'a rooftop garden', anchors: 'mismatched pots, string-lit pergola, city skyline beyond a low wall', dressing: 'two folding chairs, a record player', lighting: 'warm string lights at dusk' },
      { name: 'Bookshop', place: 'a second-hand bookshop', anchors: 'crooked shelves to the ceiling, spiral stair, a bell over the door', dressing: 'stacked paperbacks, a sleeping cat', lighting: 'amber lamps and rain on the window' },
    ],
    objects: ['wrong umbrella', 'pressed flower', 'shared headphones', 'library card', 'last dance'],
    premises: [
      { title: 'The {Obj}', logline: '{lead} keeps finding the {obj} at {place}, each time with one more line of a letter.', hook: 'A note on the {obj} reads: "Same time tomorrow?"', ending: 'Tomorrow. Two people arrive early, both pretending they have not.' },
      { title: 'Delayed by Weather', logline: 'Stranded at {place}, {lead} and a stranger share the {obj} and one honest hour.', hook: 'Two strangers reach for the {obj}. Neither lets go.', ending: 'The rain stops. Neither of them mentions it.' },
      { title: 'Footnotes', logline: '{lead} falls for someone through margin notes about the {obj}, never knowing they work at {place} too.', hook: 'A pencilled note in the margin says, "You are wrong about the {obj}."', ending: '{name} writes "Prove it" and hears a pencil stop across the room.' },
      { title: 'The Second First Time', logline: 'Fifty years on, {lead} returns to {place} with the {obj} and the same bad opening line.', hook: '{name} practises a hello to a closed door.', ending: 'The door opens mid-word. The line still does not work. It never needed to.' },
      { title: 'Left on Purpose', logline: '{lead} leaves the {obj} at {place} every Friday, so that someone has a reason to run after them.', hook: 'A voice calls, "Excuse me, you forgot your {obj}. Again."', ending: 'This Friday {name} leaves nothing behind, and is followed anyway.' },
    ],
  },
  Action: {
    leads: [
      { name: 'Rook Tanaka', lead: 'a retired motorcycle courier', role: 'the courier', anchors: 'woman in her 40s, undercut black hair, burn scar on the right forearm', wardrobe: 'scuffed red leather jacket, matte black helmet' },
      { name: 'Silas Grey', lead: 'a mountain rescue climber', role: 'the climber', anchors: 'man in his 30s, frost-bitten nose, thick brown beard, steady stare', wardrobe: 'high-visibility yellow shell, coiled blue rope' },
      { name: 'Ines Duarte', lead: 'a freight train engineer', role: 'the engineer', anchors: 'woman in her 50s, broad shoulders, grey ponytail, grease on the jaw', wardrobe: 'dark coveralls, thick leather gloves' },
    ],
    places: [
      { name: 'Container port', place: 'a container port', anchors: 'canyons of stacked containers, towering blue cranes, wet asphalt', dressing: 'swinging chains, painted lane markings', lighting: 'sodium floodlights on wet ground' },
      { name: 'Glacier pass', place: 'a glacier pass', anchors: 'knife-edge ridge, deep blue crevasses, rope bridge', dressing: 'marker flags snapping in the wind', lighting: 'flat white sky and blue shadows' },
      { name: 'Runaway train', place: 'a runaway freight train', anchors: 'long line of rust-red wagons, open plain rushing by, narrow catwalk', dressing: 'rattling couplings, loose tarpaulins', lighting: 'low sun flickering between wagons' },
    ],
    objects: ['sealed case', 'signal flare', 'override key', 'heart in a cooler', 'last map'],
    premises: [
      { title: 'The {Obj}', logline: '{lead} has nine minutes to get the {obj} across {place} before everyone else wants it too.', hook: 'A timer starts. {name} is already moving.', ending: 'Zero. {name} opens an empty hand and grins: the {obj} left ten minutes ago.' },
      { title: 'No Brakes', logline: 'With {place} coming apart, {lead} has to choose between the {obj} and the rival who stole it.', hook: 'The floor drops away. {name} looks at the {obj}, then at the outstretched hand.', ending: '{name} takes the hand. The {obj} falls a very long way.' },
      { title: 'One Clean Line', logline: '{lead} plans the perfect route through {place}. The {obj} is the only thing not on the plan.', hook: '{name} draws one chalk line from start to finish.', ending: 'The line ends at the {obj}, and a second line begins.' },
      { title: 'Hold the Door', logline: '{lead} must keep one gate open at {place} until the {obj} and forty strangers are through.', hook: 'A gate groans downward. {name} gets a shoulder under it.', ending: 'Forty people push back from the other side, and the gate rises.' },
      { title: 'Return to Sender', logline: 'Everyone is chasing the {obj} out of {place}. {lead} is the only one taking it back in.', hook: 'A crowd runs one way. {name} walks the other.', ending: '{name} sets the {obj} down where it belongs. The alarms stop.' },
    ],
  },
  Documentary: {
    leads: [
      { name: 'Teodor Blaga', lead: 'the last bell founder in his valley', role: 'the founder', anchors: 'man in his 70s, soot in the lines of his hands, thick white moustache', wardrobe: 'heavy leather apron, rolled flannel shirt' },
      { name: 'Grace Mbeki', lead: 'a beekeeper on a city roof', role: 'the beekeeper', anchors: 'woman in her 60s, close grey hair, laughter lines, gold wedding band', wardrobe: 'white bee suit with the veil pushed back' },
      { name: 'Sunny Alvarez', lead: 'a neon sign bender', role: 'the bender', anchors: 'person in their 40s, shaved head, round tinted glasses, singed fingertips', wardrobe: 'black work shirt, canvas apron with chalk marks' },
    ],
    places: [
      { name: 'Workshop', place: 'a hand-built workshop', anchors: 'brick walls, long scarred workbench, tools hung in outline', dressing: 'half-finished pieces, a transistor radio', lighting: 'soft side light from tall windows' },
      { name: 'Early market', place: 'an early morning market', anchors: 'striped awnings, narrow cobbled lane, steam rising from stalls', dressing: 'crates of fruit, handwritten prices', lighting: 'pale first light and bare bulbs' },
      { name: 'Edge of town', place: 'the road at the edge of town', anchors: 'single-storey shopfronts, water tower, long horizon', dressing: 'sun-bleached signs, a parked bicycle', lighting: 'wide open sky, soft cloud' },
    ],
    objects: ['last order', 'first tool', 'handwritten ledger', 'unfinished piece', 'apprentice\'s stool'],
    premises: [
      { title: 'The {Obj}', logline: 'One day with {lead}, and the {obj} that could be the end of a craft or the start of another.', hook: 'Hands at work. A voice says, "Nobody asks how it sounds when it goes wrong."', ending: 'A younger pair of hands picks up the {obj}.' },
      { title: 'Made by Hand', logline: 'At {place}, {lead} shows why the {obj} takes forty years to learn and four minutes to make.', hook: 'Extreme detail: the {obj}, before we know what it is.', ending: 'We finally see it whole, in use, and nobody looks twice.' },
      { title: 'Before the Town Wakes', logline: 'The hour before {place} opens belongs to {lead}, the {obj}, and nobody else.', hook: 'A single light comes on in a dark street.', ending: 'The street fills. {name} is already gone.' },
      { title: 'Ask Me Again Tomorrow', logline: '{lead} has promised to retire every year for a decade. The {obj} keeps changing the answer.', hook: 'An interviewer asks, "Is this your last year?" There is a long pause.', ending: 'The same question. {name} laughs and goes back to work.' },
      { title: 'What It Is Worth', logline: 'A stranger offers {lead} a fortune for the {obj}. We follow the week it takes to answer.', hook: 'A cheque lies on the bench, unsigned, under a coffee cup.', ending: 'The cup is still there. The ring it left is the only mark on the cheque.' },
    ],
  },
};

/** How each tone shades the picture: used for lighting, lenses and sound. */
export const TONE_STYLES: Record<Tone, { lighting: string[]; lens: string[]; audio: string[] }> = {
  Tense: { lighting: ['low-key with a single source', 'narrow pools of light, deep background'], lens: ['85mm portrait compression', '35mm, natural perspective'], audio: ['low room tone, a distant hum', 'silence, then one small click'] },
  Melancholic: { lighting: ['muted, diffuse side light', 'faded ambient light, gentle contrast'], lens: ['50mm, shallow depth of field', 'vintage glass, soft halation'], audio: ['sparse piano, long decay', 'soft wind against glass'] },
  Playful: { lighting: ['bright, colourful and even', 'clean light with saturated accents'], lens: ['24mm, deep focus', '35mm, natural perspective'], audio: ['pizzicato strings', 'a quick brush-kit rhythm'] },
  Epic: { lighting: ['strong backlight with visible haze', 'broad directional light, long shadows'], lens: ['anamorphic, oval bokeh', '24mm, deep focus'], audio: ['a rising low brass swell', 'deep drum, then air'] },
  Intimate: { lighting: ['gentle side light on the face', 'small nearby practical lamp'], lens: ['85mm portrait compression', '50mm, shallow depth of field'], audio: ['close breath, fabric movement', 'quiet room tone'] },
  Surreal: { lighting: ['coloured haze, unclear source', 'slow-moving patterned light'], lens: ['wide-angle with slight edge distortion', 'vintage glass, soft halation'], audio: ['reversed chimes', 'a warped, underwater drone'] },
  Gritty: { lighting: ['available light, crushed shadows', 'bare practical bulbs, visible grain'], lens: ['16mm film grain', '35mm, natural perspective'], audio: ['raw location sound', 'traffic and footsteps, close and rough'] },
};

/** Beats for the offline storyboard, by story phase. {subject} is the lead. */
export const SHOT_BEATS = {
  setup: [
    { size: 'EWS', move: 'Slow push in', action: '{place}, empty and still, one small figure at its edge' },
    { size: 'MS', move: 'Tracking alongside', action: '{subject} walks in, scanning the space' },
    { size: 'CU', move: 'Static, locked off', action: '{subject} hesitates, jaw set, listening' },
    { size: 'ECU', move: 'Static, locked off', action: 'The {obj}, seen in close detail, dust along one edge' },
  ],
  build: [
    { size: 'MCU', move: 'Slow push in', action: '{subject} studies the {obj}, expression tightening' },
    { size: 'WS', move: 'Pan right', action: '{subject} crosses the room, small against the space' },
    { size: 'MS', move: 'Handheld, subtle drift', action: '{subject} searches the shelves with careful hands' },
    { size: 'ECU', move: 'Static, locked off', action: 'Fingertips of {subject} rest on the {obj}' },
    { size: 'CU', move: 'Slow pull back', action: '{subject} glances over one shoulder, breath held' },
    { size: 'WS', move: 'Static, locked off', action: '{subject} waits alone beside the {obj}' },
  ],
  turn: [
    { size: 'CU', move: 'Slow push in', action: '{subject} understands, eyes widening slightly' },
    { size: 'MS', move: 'Orbit', action: '{subject} grips the {obj} with both hands' },
    { size: 'WS', move: 'Dolly out', action: '{subject} stands motionless as the space seems to grow around them' },
    { size: 'MCU', move: 'Handheld, subtle drift', action: '{subject} makes a decision and turns toward the {obj}' },
  ],
} as const;
