# ARM64 Monitor

Extracting what's underneath the surface.

Six tiny programs run in an ARM64 emulator. Their memory, registers and machine code are drawn directly: one bit, one pixel. Seven seconds, 1,741,931,245 instructions.

![Three frames of the clip](images/frames.png)

**Warning:** the clip contains fast flashing images.

## Run it

You need Python 3, ffmpeg with libx264 and a Unix shell.

```sh
pip install -r requirements.txt
sh build.sh
```

The results land in `build/`:

| File | What it is |
|---|---|
| `arm64-monitor.mp4` | the clip, 1080 × 1920, 30 fps, with sound |
| `sheet_story.png` | "Every word is an act", 9:16 |
| `sheet_feed.png` | the same sheet, 4:5 |

For single frames: `python3 clip.py 14 74 165`

## How it works

1. `programs.c` holds the six programs. They are compiled to ARM64, the instruction set iPhone chips use. Nothing is read from an actual phone.
2. `emu.py` loads them into the [Unicorn](https://www.unicorn-engine.org) emulator, steps through them and counts instructions. [Capstone](https://www.capstone-engine.org) turns the machine words into readable assembly.
3. `clip.py` runs the programs for every frame and draws what is in memory. A script cuts to a new grid on every beat, 16 beats in 7 seconds.
4. `sound.py` turns instruction words into pitches and clicks, and memory bytes into raw samples. Beat and bass are composed.
5. `sheet.py` takes one complete program apart: bits, words, meaning, and how often each word really ran.
6. `font.py` is a 3 × 5 pixel font with filled counters, made for this repo. The posted clip and sheet use a different cut.

## The programs

| Name | What it does |
|---|---|
| `touch` | a pressure wave XORed with memory addresses |
| `glass` | rotates and zooms the program's own machine code as a texture |
| `neural` | one convolution layer, repeated until noise settles into a pattern |
| `cipher` | real ChaCha20, decrypts noise back into the program's own code |
| `radio` | chirp interference |
| `sleep_` | erases the last picture from both ends, then `WFI`, wait for interrupt |

![Every word is an act](images/every-word-is-an-act.png)

## Start playing

* Change a formula in `programs.c` and rebuild. The picture, the listing and the sound all follow.
* `LAY` in `clip.py` holds the grids, `SEQ` says which beat uses which.
* If you change `neural`, the hand written meanings in `sheet.py` no longer match and need an update.

## Credits

Concept and direction: Christoph Grünberger. Code written with Claude.

## License

[MIT](LICENSE), © 2026 Christoph Grünberger. The font used in the posted clip and sheet is not part of this repo and not covered by the license.
