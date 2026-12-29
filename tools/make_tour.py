"""Assemble the campus and classroom renders as a silent 50-second MP4.

Python 3.9+ and FFmpeg with libx264. The two input directories contain the
original rendered PNGs. No other files from either directory are read.
"""
import argparse
import hashlib
from pathlib import Path
import struct
import subprocess

FPS = 24
FRAMES = 60
# Two-digit IDs refer to the interior scene, four-digit IDs to exterior frames.
SHOTS = (
    "0036", "0105", "0196", "0268",
    "04", "08", "05", "01", "03", "07", "02", "09", "06",
    "0400", "0597", "0735", "0800", "0959", "1056", "1248",
)


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exterior", type=Path, required=True)
    parser.add_argument("--interior", type=Path, required=True)
    parser.add_argument("--ffmpeg", default="ffmpeg")
    parser.add_argument("--output", type=Path, default=Path("campus-tour.mp4"))
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Output already exists. Choose another path with --output.")
    cmd = [args.ffmpeg, "-hide_banner", "-nostdin", "-loglevel", "error", "-n",
           "-filter_complex_threads", "4"]
    filters = []
    for i, key in enumerate(SHOTS):
        exterior = len(key) == 4
        path = (args.exterior if exterior else args.interior) / (key + ".png")
        expected = (2240, 952) if exterior else (1920, 1280)
        with path.open("rb") as src:
            header = src.read(24)
        if (header[:8] != b"\x89PNG\r\n\x1a\n"
                or struct.unpack(">II", header[16:24]) != expected):
            parser.error(f"{path} must be a {expected[0]} x {expected[1]} PNG")
        cmd += ["-threads", "1", "-framerate", str(FPS), "-i", str(path)]
        # Fit the entire image, preserving each camera's original aspect ratio.
        # Scale once before holding the shot. Use a short dip to black between
        # the two formats and at the change from the sports field to sunset.
        w, h = (1920, 816) if exterior else (1620, 1080)
        chain = (f"[{i}:v]scale={w}:{h}:flags=lanczos:out_color_matrix=bt709:"
                 "out_range=tv,format=yuv420p,setsar=1,"
                 "pad=1920:1080:(ow-iw)/2:(oh-ih)/2:black,"
                 f"tpad=stop_mode=clone:stop={FRAMES - 1}")
        if key in ("0036", "04", "0400", "0959"):
            duration = 12 if i == 0 else 6
            chain += f",fade=in:s=0:n={duration}"
        if key in ("0268", "06", "0800", "1248"):
            duration = 17 if key == "1248" else 6
            chain += f",fade=out:s={FRAMES - duration - 1}:n={duration}"
        filters.append(chain + f"[s{i}]")
    count = len(SHOTS)
    labels = "".join(f"[s{i}]" for i in range(count))
    filters.append(labels + f"concat=n={count}:v=1:a=0[out]")
    cmd += ["-filter_complex", ";".join(filters), "-map", "[out]",
            "-an", "-sn", "-dn", "-map_metadata", "-1",
            "-r", str(FPS), "-fps_mode", "cfr", "-threads", "6",
            "-c:v", "libx264", "-preset", "fast", "-crf", "15",
            "-pix_fmt", "yuv420p", "-colorspace", "bt709",
            "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
            "-movflags", "+faststart", str(args.output)]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(cmd, check=True)
    # Verify by actually decoding all video frames, without requiring ffprobe.
    result = subprocess.run(
        [args.ffmpeg, "-nostdin", "-hide_banner", "-v", "error", "-xerror",
         "-i", str(args.output), "-map", "0:v:0", "-progress", "pipe:1",
         "-fps_mode", "passthrough", "-f", "null", "-"],
        check=True, capture_output=True, text=True)
    progress = dict(s.split("=", 1) for s in result.stdout.splitlines() if "=" in s)
    total = count * FRAMES
    if int(progress["frame"]) != total or progress["progress"] != "end":
        raise RuntimeError("Unexpected decoded frame count")
    sha = hashlib.sha256()
    with args.output.open("rb") as f:
        for block in iter(lambda: f.read(1048576), b""):
            sha.update(block)
    print(f"{total} frames at {FPS} fps, {total / FPS:g} seconds, {args.output.stat().st_size} bytes")
    print(f"{sha.hexdigest()}  {args.output.name}")


if __name__ == "__main__":
    run()
