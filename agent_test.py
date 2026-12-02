from pathlib import Path
import shutil
import subprocess

SAMPLE_DIR = Path(__file__).resolve().parent / "sample_files"
VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".avi", ".webm"}
OUTPUT_SUFFIXES = ("_cut", "_small")

EXTRA_FFMPEG_CANDIDATES = [
    Path(__file__).resolve().parent / "ffmpeg.exe",
    Path(__file__).resolve().parent / "bin" / "ffmpeg.exe",
    Path(r"C:\ffmpeg\bin\ffmpeg.exe"),
]


def get_ffmpeg_path() -> str:
    found = shutil.which("ffmpeg")
    if found:
        return found
    for candidate in EXTRA_FFMPEG_CANDIDATES:
        if candidate.is_file():
            return str(candidate)
    raise FileNotFoundError("Khong tim thay ffmpeg.exe.")


def cut_video(input_video: Path, ffmpeg_exe: str, start: str = "00:00:00", duration: str = "00:00:10") -> Path:
    out_file = input_video.with_name(f"{input_video.stem}_cut.mp4")
    cmd = [
        ffmpeg_exe,
        "-y",
        "-ss",
        start,
        "-i",
        str(input_video),
        "-t",
        duration,
        "-c",
        "copy",
        str(out_file),
    ]
    subprocess.run(cmd, check=True)
    return out_file


def extract_thumb(input_video: Path, ffmpeg_exe: str, at_time: str = "00:00:02") -> Path:
    out_file = input_video.with_name(f"{input_video.stem}_thumb.jpg")
    cmd = [
        ffmpeg_exe,
        "-y",
        "-ss",
        at_time,
        "-i",
        str(input_video),
        "-vframes",
        "1",
        "-q:v",
        "2",
        str(out_file),
    ]
    subprocess.run(cmd, check=True)
    return out_file


def extract_audio(input_video: Path, ffmpeg_exe: str) -> Path:
    out_file = input_video.with_name(f"{input_video.stem}_audio.mp3")
    cmd = [
        ffmpeg_exe,
        "-y",
        "-i",
        str(input_video),
        "-vn",
        "-acodec",
        "libmp3lame",
        "-q:a",
        "2",
        str(out_file),
    ]
    subprocess.run(cmd, check=True)
    return out_file


def compress_video(input_video: Path, ffmpeg_exe: str) -> Path:
    out_file = input_video.with_name(f"{input_video.stem}_small.mp4")
    cmd = [
        ffmpeg_exe,
        "-y",
        "-i",
        str(input_video),
        "-vf",
        "scale=-2:720",
        "-c:v",
        "libx264",
        "-crf",
        "28",
        "-preset",
        "fast",
        "-c:a",
        "aac",
        "-b:a",
        "128k",
        str(out_file),
    ]
    subprocess.run(cmd, check=True)
    return out_file


def main() -> None:
    if not SAMPLE_DIR.exists():
        print(f"Khong thay thu muc: {SAMPLE_DIR}")
        return

    ffmpeg_exe = get_ffmpeg_path()
    videos = [
        f
        for f in SAMPLE_DIR.iterdir()
        if f.is_file()
        and f.suffix.lower() in VIDEO_EXTS
        and not any(f.stem.endswith(suf) for suf in OUTPUT_SUFFIXES)
    ]
    if not videos:
        print("Khong co file video goc nao trong sample_files.")
        return

    print("\nChon skill muon chay:")
    print("1. Cat 10s dau (_cut.mp4)")
    print("2. Tach anh bia (_thumb.jpg)")
    print("3. Tach am thanh (_audio.mp3)")
    print("4. Nen nhe video 720p (_small.mp4)")
    print("5. Chay ca 4 skill")
    choice = input("Nhap so (1-5): ").strip()

    for vid in videos:
        if choice in ("1", "5"):
            print("Da cat:", cut_video(vid, ffmpeg_exe))
        if choice in ("2", "5"):
            print("Da tach anh:", extract_thumb(vid, ffmpeg_exe))
        if choice in ("3", "5"):
            print("Da tach nhac:", extract_audio(vid, ffmpeg_exe))
        if choice in ("4", "5"):
            print("Da nen video:", compress_video(vid, ffmpeg_exe))


if __name__ == "__main__":
    main()