"""
Utility helpers for extracting still frames from a video file.

The main entry-point, ``extract_frames_every_second``, accepts any video path
that OpenCV can decode (including WebM) and saves one frame per second into a
newly created folder that shares the video's name plus a random suffix.
"""

from __future__ import annotations

import secrets
from pathlib import Path
from typing import Iterable, Union
import shutil
import cv2



PathLike = Union[str, Path]


def _unique_output_dir(video_path: Path) -> Path:
    """
    Create a unique directory next to the video that starts with the video's
    base name and ends with a short random suffix.
    """
    while True:
        suffix = secrets.token_hex(3)
        candidate = video_path.parent / f"{video_path.stem}_{suffix}"
        if not candidate.exists():
            candidate.mkdir(parents=True)
            return candidate


def _second_indices(duration_seconds: float | None) -> Iterable[int]:
    """
    Yield successive whole-second marks.

    If the duration is unknown we keep yielding until frame extraction fails.
    """
    second = 0
    if duration_seconds and duration_seconds > 0:
        limit = int(duration_seconds)
        # Include the trailing partial second if it exists.
        if duration_seconds - limit > 1e-3:
            limit += 1
        while second <= limit:
            yield second
            second += 1
    else:
        while True:
            yield second
            second += 1


def extract_frames_every_second(video_path: PathLike) -> tuple[Path, list[str]]:
    """
    Extract one still frame per second from ``video_path``.

    Parameters
    ----------
    video_path:
        Path to any video file supported by OpenCV (mp4, mov, webm, etc.).

    Returns
    -------
    (pathlib.Path, list[str])
        A tuple containing the destination directory and an ordered list of frame
        filenames (relative to the destination) in extraction order.

    Raises
    ------
    FileNotFoundError
        If the provided path does not exist.
    RuntimeError
        If the video cannot be decoded or yields zero frames.
    """
    print(1)
    input_path = Path(video_path).expanduser().resolve()
    if not input_path.is_file():
        raise FileNotFoundError(f"No video file found at {input_path}")

    output_dir = _unique_output_dir(input_path)

    capture = cv2.VideoCapture(str(input_path))
    if not capture.isOpened():
        raise RuntimeError(f"Failed to open video file: {input_path}")

    try:
        fps = capture.get(cv2.CAP_PROP_FPS) or 0
        frame_count = capture.get(cv2.CAP_PROP_FRAME_COUNT) or 0
        duration_seconds = None
        if fps > 0 and frame_count > 0:
            duration_seconds = frame_count / fps

        saved_frames = 0
        frame_paths: list[PathLike] = []
        for second_mark in _second_indices(duration_seconds):
            capture.set(cv2.CAP_PROP_POS_MSEC, second_mark * 1000)
            success, frame = capture.read()
            if not success:
                # Stop once OpenCV can no longer decode a frame at this mark.
                break

            frame_name = f"{input_path.stem}_frame_{second_mark:05d}.jpg"
            frame_path = output_dir / frame_name
            if not cv2.imwrite(str(frame_path), frame):
                raise RuntimeError(f"Failed to write frame to {frame_path}")
            saved_frames += 1
            frame_paths.append(frame_path)

        if saved_frames == 0:
            raise RuntimeError(
                "No frames could be extracted. "
                "Ensure the video has readable content."
            )

        return output_dir, frame_paths
    finally:
        capture.release()


def delete_extracted_frames(destination: PathLike) -> None:
    """
    Delete a destination folder and all saved frames inside it.

    Parameters
    ----------
    destination:
        Path returned by ``extract_frames_every_second``.
    """
    target = Path(destination).expanduser().resolve()
    if not target.exists():
        raise FileNotFoundError(f"No directory found at {target}")
    if not target.is_dir():
        raise NotADirectoryError(f"Expected directory but found {target}")
    shutil.rmtree(target)

print(__name__)
if __name__ == "__main__":
    print(1)
    video_path = r"D:\Code\Assignment\testzeus\logs\video.webm"
    destination, frames = extract_frames_every_second(video_path)

    print(f"Frames saved to: {destination}")
    print("Extracted frames:")
    for frame in frames:
        print(f"  {frame}")
