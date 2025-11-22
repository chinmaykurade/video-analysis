# Video Analysis Workflow

## Installation

- Ensure Python 3.10+ is available.
- Install dependencies with `pip install -r requirements.txt`.

## Inputs

- Video file (e.g., `logs/video.webm`).
- Agent logs JSON (e.g., `logs/agent_inner_logs.json`).
- Final result XML (e.g., `logs/test_result.xml`).

## Running The Pipeline

- Execute `python video_analysis.py`.
- The script reads the inputs defined near the bottom of `video_analysis.py`’s `__main__` block; adjust paths as needed before running.

## Output

- Processed results and analysis are written to `report.md` alongside any frame/window artifacts referenced in the log output.

## Approach

1. Break down the video into frames of images.  
    - For each image, we should have the timestamp of when it appears in the video.
    - TODO improvements: (avg. duration of action, frame deduplication)
    - Simplification: Extract at interval of 1 second.
2. Create windows of frames to analyze sequences of actions.
    - Each window should contain a set number of frames = 8 frames.
    - This will help in understanding the context of actions over time.
3. Extract the steps from the agent logs
    - Step name
    - Preconditions
    - Core events
    - Success indicators
4. For each step, identify the first window, and corresponding frames that contain that step being performed.
    - window_number, start_frame, end_frame
    ((- We can check if the action is completed in the start_window itself
    in this case we dont need to go further and can break.))
    - For the next step, consider only windows after the window where the previous step was identified as observed

5. Generate the final deviation report.
    - For each step, list the identified start and end frames/windows.
    - Highlight any discrepancies or deviations from expected actions.
    - Provide timestamps for easy reference.
