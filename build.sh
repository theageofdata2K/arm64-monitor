#!/bin/sh
# compiles the programs, then renders clip, sound and sheets into build/
set -e
cd "$(dirname "$0")"; mkdir -p build
python3 -m ziglang cc -target aarch64-linux-none -O2 -fno-vectorize -fno-slp-vectorize -fno-unroll-loops \
  -fno-sanitize=all -mcpu=generic -ffreestanding -fno-stack-protector -nostdlib -static -Wl,-e,touch \
  programs.c -o build/programs.elf
python3 clip.py
python3 sound.py
ffmpeg -y -loglevel error -i build/video.mp4 -i build/audio.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k \
  -movflags +faststart build/arm64-monitor.mp4
python3 sheet.py
echo "done: build/arm64-monitor.mp4, build/sheet_story.png, build/sheet_feed.png"
