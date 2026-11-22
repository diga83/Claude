"""Trailer styles: an ensemble, a tempo, and a look for the lettering."""

GOLD = "&H0078C0E6"   # warm gold, in the subtitle format's blue-green-red order
WHITE = "&H00FFFFFF"

# word:  (font family, size, letter spacing, alignment 1-9 like a phone keypad, bold)
# title: (font family, size, letter spacing, bold)
# sub:   (font family, size, letter spacing)
STYLES = {
    "symphonic": dict(music="symphonic", bpm=132, about="Short strings, brass, timpani and marching snare",
                      word=("Cinzel", 50, 10, 5, 1), title=("Cinzel", 100, 12, 1), sub=("Cinzel", 19, 10), colour=GOLD),
    "wardrums": dict(music="wardrums", bpm=140, about="Percussion only over a low drone",
                     word=("Anton", 120, 4, 5, 0), title=("Anton", 170, 6, 0), sub=("Oswald Trailer Light", 20, 10), colour=WHITE),
    "tabla": dict(music="tabla", bpm=150, about="Tabla and fast sitar over a tanpura drone",
                  word=("Yeseva One", 46, 4, 2, 0), title=("Yeseva One", 118, 6, 0), sub=("Yeseva One", 21, 7), colour=WHITE),
    "electronic": dict(music="electro", bpm=128, about="Synth bass, kick on every beat, arpeggios, chord stabs",
                       word=("Space Mono", 30, 2, 5, 1), title=("Space Mono", 86, 8, 1), sub=("Space Mono", 16, 6), colour=WHITE,
                       stutter=True),
    "choir": dict(music="choir", bpm=120, about="Rhythmic choir, low brass, bass drum and bell",
                  word=("Cormorant Trailer Semi", 52, 16, 5, 0), title=("Cormorant Trailer", 118, 24, 0),
                  sub=("Cormorant Trailer Italic", 28, 3), colour=GOLD),
    "piano": dict(music="piano", bpm=144, about="Fast piano arpeggios, plucked strings, then full strings",
                  word=("Garamond Trailer Italic", 36, 1, 2, 0), title=("Garamond Trailer", 92, 18, 0),
                  sub=("Garamond Trailer Italic", 27, 3), colour=WHITE),
    "temple": dict(music="temple", bpm=138, about="A double-reed melody with temple drumming and hand cymbals",
                   word=("Marcellus SC", 48, 10, 2, 0), title=("Marcellus", 110, 14, 0), sub=("Marcellus SC", 21, 8), colour=GOLD),
    "fanfare": dict(music="fanfare", bpm=126, about="Major-key brass fanfare with timpani and snare",
                    word=("Bebas Neue", 70, 5, 1, 0), title=("Bebas Neue", 170, 14, 0), sub=("Oswald Trailer Light", 20, 10), colour=WHITE),
    "clockwork": dict(music="clock", bpm=160, about="A ticking clock, short low strings, a slow brass swell",
                      word=("Bebas Neue", 56, 6, 5, 0), title=("Bebas Neue", 160, 16, 0), sub=("Oswald Trailer Light", 20, 10), colour=WHITE),
    "breakbeat": dict(music="brk", bpm=170, about="Syncopated kick and snare, sub bass, string stabs, choir",
                      word=("Montserrat Trailer Heavy", 58, 6, 5, 0), title=("Montserrat Trailer Heavy", 104, 10, 0),
                      sub=("Montserrat Trailer", 18, 11), colour=WHITE, stutter=True),
}
