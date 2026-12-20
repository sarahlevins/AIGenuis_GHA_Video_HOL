"""Join two 30-second workshop cuts with matching SRT and VTT sidecars."""
import argparse
import subprocess
import sys
from pathlib import Path

if __package__:
    from .render import check_subtitles, participant_dir, run, subtitles, verify_media
else:
    from render import check_subtitles, participant_dir, run, subtitles, verify_media


def chapter_lines(video):
    blocks = video.with_suffix(".srt").read_text(encoding="utf-8").strip().split("\n\n")
    lines = [block.split("\n", 2)[-1] for block in blocks]
    if len(lines) != 6 or any(not line.strip() or "\n" in line or "-->" in line for line in lines):
        raise ValueError(f"{video}: expected six single-line narration cues")
    check_subtitles(video, lines)
    return lines


def assemble(first, second, output_dir):
    out = participant_dir(output_dir)
    target = out / "recap.mp4"
    chapters = [first.resolve(), second.resolve()]
    lines = []
    for chapter in chapters:
        if chapter == target.resolve():
            raise ValueError("Choose an output directory separate from the input recap")
        lines.extend(chapter_lines(chapter))
        verify_media(chapter, 30)
    out.mkdir(parents=True, exist_ok=True)
    filters = (
        "[0:a]aresample=48000,atrim=end_sample=1440000,asetpts=PTS-STARTPTS[a0];"
        "[1:a]aresample=48000,atrim=end_sample=1440000,asetpts=PTS-STARTPTS[a1];"
        "[0:v][a0][1:v][a1]concat=n=2:v=1:a=1[v][a]"
    )
    run(["ffmpeg", "-v", "error", "-xerror", "-y", "-i", chapters[0], "-i", chapters[1],
         "-filter_complex", filters, "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", target])
    verify_media(target, 60)
    for ext in (".srt", ".vtt"):
        target.with_suffix(ext).write_text(subtitles(lines, ext == ".vtt", numbered=True), encoding="utf-8")
    check_subtitles(target, lines, numbered=True)
    print(f"Verified {target}: 60 seconds, 1440 frames at 24 fps, audible audio, 12 cues ending at 01:00")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("first", type=Path)
    parser.add_argument("second", type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args()
    try:
        assemble(args.first, args.second, args.output_dir)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(f"Recap failed: {error}")


if __name__ == "__main__":
    main()
