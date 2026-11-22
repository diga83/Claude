"""Assemble picture and the film's own sound with ffmpeg. No colour, sharpening or scaling is applied."""
import os, subprocess

FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")


class Timeline:
    def __init__(self, src, meta, workdir):
        self.src, self.meta, self.dir = src, meta, workdir
        self.w, self.h, self.fps, self.audio = meta["width"], meta["height"], meta["fps"], meta["has_audio"]
        self.inputs, self.graph, self.vlabels, self.alabels, self.t, self.n, self.k = [], [], [], [], 0.0, 0, 0

    def _frames(self, d):
        """Frames for a piece of length d, rounded against the running total so cuts never drift."""
        return round((self.t + d) * self.fps) - round(self.t * self.fps)

    def _label(self):
        self.n += 1
        return f"[x{self.n}]"

    def clip(self, start, d, gain=1.0):
        """A piece of the film, d seconds long, starting at `start`."""
        i = self.k
        self.k += 1
        self.inputs += ["-ss", f"{start:.3f}", "-t", f"{d + 0.5:.3f}", "-i", self.src]
        n = self._frames(d)
        v = self._label()
        self.graph.append(f"[{i}:v]setpts=PTS-STARTPTS,fps={self.fps},setsar=1,format=yuv420p,"
                          f"tpad=stop_mode=clone:stop_duration=0.5,trim=end_frame={n},setpts=PTS-STARTPTS{v}")
        self.vlabels.append(v)
        a = self._label()
        length = n / self.fps
        if self.audio:
            fade = min(0.03, length / 4)
            self.graph.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{length:.5f},"
                              f"afade=in:st=0:d={fade:.3f},afade=out:st={length - fade:.5f}:d={fade:.3f},"
                              f"volume={gain}{a}")
        else:
            self.graph.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{length:.5f}{a}")
        self.alabels.append(a)
        self.t += d

    def black(self, d):
        n = self._frames(d)
        length = n / self.fps
        i = self.k
        self.k += 1
        self.inputs += ["-f", "lavfi", "-t", f"{d + 0.5:.3f}", "-i", f"color=black:s={self.w}x{self.h}:r={self.fps}"]
        v, a = self._label(), self._label()
        self.graph.append(f"[{i}:v]format=yuv420p,setsar=1,trim=end_frame={n},setpts=PTS-STARTPTS{v}")
        self.graph.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{length:.5f}{a}")
        self.vlabels.append(v)
        self.alabels.append(a)
        self.t += d

    def render(self, ass_path, crf=16):
        """Write video.mp4 (picture with titles) and film_sound.wav into the work folder."""
        k = len(self.vlabels)
        g = ";".join(self.graph)
        g += ";" + "".join(self.vlabels) + f"concat=n={k}:v=1:a=0,ass={ass_path}:fontsdir={FONTS},format=yuv420p[v]"
        g += ";" + "".join(self.alabels) + f"concat=n={k}:v=0:a=1[a]"
        script = os.path.join(self.dir, "graph.txt")
        with open(script, "w") as f:
            f.write(g)
        video, sound = os.path.join(self.dir, "video.mp4"), os.path.join(self.dir, "film_sound.wav")
        done = subprocess.run(["ffmpeg", "-v", "error", "-y", *self.inputs, "-filter_complex_script", script,
                               "-map", "[v]", "-an", "-c:v", "libx264", "-crf", str(crf), "-preset", "medium", video,
                               "-map", "[a]", "-c:a", "pcm_s16le", sound], capture_output=True, text=True)
        if done.returncode:
            raise SystemExit("ffmpeg could not cut the picture:\n" + done.stderr[-1500:])
        return video, sound


def _ts(t):
    return "%d:%02d:%05.2f" % (int(t // 3600), int(t % 3600 // 60), t % 60)


class Titles:
    """On-screen text, written as an .ass subtitle file. Coordinates are on an 854x480 canvas and scale to any size."""

    def __init__(self):
        self.styles, self.events = [], []

    def style(self, name, font, size, spacing=0, align=5, bold=0, colour="&H00FFFFFF", shadow=0, outline=0):
        self.styles.append(f"Style: {name},{font},{size},{colour},&H000000FF,&H20000000,&H80000000,{bold},0,0,0,"
                           f"100,100,{spacing},0,1,{outline},{shadow},{align},46,46,44,1")

    def add(self, start, end, style, text, tags=""):
        self.events.append(f"Dialogue: 0,{_ts(start)},{_ts(end)},{style},,0,0,0,,{{{tags}}}{text}")

    def save(self, path):
        with open(path, "w", encoding="utf-8") as f:
            f.write("[Script Info]\nScriptType: v4.00+\nPlayResX: 854\nPlayResY: 480\nWrapStyle: 2\n"
                    "ScaledBorderAndShadow: yes\n\n[V4+ Styles]\n"
                    "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
                    "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, "
                    "Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n" + "\n".join(self.styles) +
                    "\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n" +
                    "\n".join(self.events) + "\n")
