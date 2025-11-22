from __future__ import annotations

import shutil
from pathlib import Path
from typing import Union, List
from datetime import date
from enum import Enum
from pydantic import BaseModel, Field

from video_to_frames import (
    delete_extracted_frames,
    extract_frames_every_second,
)
from step_extraction import extract_steps
from frames_analysis import frames_analysis


PathLike = Union[str, Path]




def sliding_window_frames(frame_paths: List[PathLike], 
                          window_size: int = 8,
                          overlap: int = 2) -> List[List[PathLike]]:

    if window_size <= 0:
        raise ValueError("window_size must be positive")
    if overlap < 0:
        raise ValueError("overlap cannot be negative")
    if overlap >= window_size:
        raise ValueError("overlap must be smaller than window_size to ensure progress")

    if len(frame_paths) < window_size:
        return []

    step = window_size - overlap
    windows: List[List[PathLike]] = []

    for start in range(0, len(frame_paths) - window_size + 1, step):
        windows.append(frame_paths[start : start + window_size])

    # Ensure the tail is represented by anchoring the last window to the end.
    last_start = len(frame_paths) - window_size
    if windows and last_start > 0 and windows[-1][0] != frame_paths[last_start]:
        windows.append(frame_paths[last_start : last_start + window_size])

    return windows


def save_windows_to_disk(
    windows: List[List[PathLike]],
    frames_directory: PathLike,
) -> Path:
    """
    Persist sliding windows by copying each window's frames into its own folder.

    Parameters
    ----------
    windows:
        Nested list where each inner list represents a window of frame paths.
    frames_directory:
        Original directory that holds all extracted frames; used as the base
        reference to determine where the window folders should live.

    Returns
    -------
    pathlib.Path
        The path to the root folder that contains all window subdirectories.
    """
    frames_dir = Path(frames_directory).expanduser().resolve()
    windows_root = frames_dir.parent / f"{frames_dir.name}_windows"

    if windows_root.exists():
        shutil.rmtree(windows_root)
    windows_root.mkdir(parents=True, exist_ok=True)

    for index, window in enumerate(windows, start=1):
        window_dir = windows_root / f"window_{index:04d}"
        window_dir.mkdir(parents=True, exist_ok=True)
        for frame in window:
            frame_path = Path(frame).expanduser().resolve()
            target_path = window_dir / frame_path.name
            if not target_path.exists():
                shutil.copy2(frame_path, target_path)

    return windows_root


def video_analysis(video_path: PathLike, 
                   agent_logs_path: PathLike,
                   test_result_path: PathLike) -> tuple[Path, list[str]]:
    
    
    agent_steps = extract_steps(agent_logs_path=agent_logs_path)
    destination, frame_paths = extract_frames_every_second(video_path=video_path)
    
    print(f"Extracted {len(frame_paths)} images from the video.")
    window_size = 8
    overlap = 2
    windows = sliding_window_frames(frame_paths, 
                                    window_size=window_size, 
                                    overlap=overlap)
    windows_dir = save_windows_to_disk(windows, destination) if windows else None
    if windows_dir:
        print(f"Windowed frames saved under: {windows_dir}")
    
    print(f"Converted frames to {len(windows)} windows.")
    step_results = []
    
    current_step_window = 0
    for step in agent_steps.steps[1:]:
        window_increment = 0
        is_step_action_performed = False
        step_start_index = 0
        step_end_index = 0
        for window in windows[current_step_window:]:
            window_increment += 1
            frames_analysis_output = frames_analysis(window, step)
            if frames_analysis_output.action_performed:
                is_step_action_performed = True
                current_step_window += window_increment
                step_start_index = frames_analysis_output.start_frame_index
                # step_end_index = frames_analysis_output.end_frame_index
                break
        step_result = {
            "step_name": frames_analysis_output.step_name,
            "action_performed": is_step_action_performed,
            "timestamp": current_step_window*(window_size-overlap) + step_start_index
        }
        step_results.append(step_result)
        print(step_result)
        if not is_step_action_performed:
            break

    delete_extracted_frames(destination)
    return None
    
    
if __name__ == "__main__":
    agent_logs_path = r"D:\Code\Assignment\testzeus\logs\agent_inner_logs.json"
    video_path = r"D:\Code\Assignment\testzeus\logs\video.webm"
    test_result_path = r"D:\Code\Assignment\testzeus\logs\test_result.xml"
    
    video_analysis(video_path, agent_logs_path, test_result_path)
