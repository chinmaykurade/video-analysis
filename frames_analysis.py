import os
from datetime import date
from enum import Enum
from typing import List
from pydantic import BaseModel, Field
from xai_sdk import Client
from xai_sdk.chat import system, user, image
from enum import Enum
from pydantic import BaseModel, Field
from pathlib import Path
from typing import Union, List
from dotenv import load_dotenv
import base64

from prompts import (
    FRAMES_ANALYSIS_PROMPT,
    REPORT_GENERATION_PROMPT
)
from step_extraction import StepItem

load_dotenv()

PathLike = Union[str, Path]

client = Client(api_key=os.getenv("XAI_API_KEY"))

def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        encoded_string = base64.b64encode(image_file.read()).decode("utf-8")
    return encoded_string


class FramesAnalysisOutput(BaseModel):
    step_name: str = Field(description="The name of the action step taken by the agent")
    action_performed: bool = Field(
        description="Whether the claimed action step is performed in the frames")
    reason: str = Field(description="The reasoning behind whether the action "
                        "is performed or not")
    start_frame_index: Union[int, None] = Field(
        description="If the action is performed, the starting frame "
        "index, else None")
    end_frame_index: Union[int, None] = Field(
        description="If the action is performed, the ending frame index, "
        "else None")
    
    
def format_step_item(step: StepItem):
    formatted_step_item = "This is the step performed by the user:\n"
    formatted_step_item += "Step name:\n"
    formatted_step_item += str(step.step_name) + "\n"
    formatted_step_item += "Preconditions:\n"
    formatted_step_item += str(step.preconditions) + "\n"
    formatted_step_item += "Events:\n"
    formatted_step_item += str(step.events) + "\n"
    formatted_step_item += "Success Indicators:\n"
    formatted_step_item += str(step.success_indicators)
    
    # print(formatted_step_item)
    
    return formatted_step_item


def frames_analysis(window: List[PathLike], step: StepItem, num_retries:int = 3):

    base64_images = [encode_image(image_path) for image_path in window]
    
    user_images = [image(image_url=f"data:image/jpeg;base64,{base64_image}",
                         detail="high") for base64_image in base64_images]
    
    got_output = False
    retries = 0
    while not got_output and retries < num_retries:
        try:
            chat = client.chat.create(model="grok-4-1-fast-non-reasoning")
            chat.append(system(FRAMES_ANALYSIS_PROMPT))
            chat.append(user(format_step_item(step),
                            *user_images))
            
            response, frame_analysis_output = chat.parse(FramesAnalysisOutput)
            assert isinstance(frame_analysis_output, FramesAnalysisOutput)
            got_output = True
        except:
            retries += 1
    
    print("Frame analysis output:")
    print(frame_analysis_output)
    print("-"*20)
    return frame_analysis_output


def report_generation(steps: List[dict], final_result: str) -> str:
    chat = client.chat.create(model="grok-4-1-fast-non-reasoning")
    chat.append(system(REPORT_GENERATION_PROMPT))
    chat.append(user(str(steps)))
    
    response = chat.sample()
    
    print(response.content)
    
    return response.content
    

if __name__ == "__main__":
    agent_logs_path = r"D:\Code\Assignment\testzeus\logs\agent_inner_logs.json"
    frames_analysis(agent_logs_path)