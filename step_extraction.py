import os
from datetime import date
from enum import Enum
from typing import List
from pydantic import BaseModel, Field
from xai_sdk import Client
from xai_sdk.chat import system, user
from enum import Enum
from pydantic import BaseModel, Field
from pathlib import Path
from typing import Union, List
from dotenv import load_dotenv

from prompts import (
    STEP_EXTRACTION_PROMPT
)

load_dotenv()

PathLike = Union[str, Path]

client = Client(api_key=os.getenv("XAI_API_KEY"))

class StepItem(BaseModel):
    step_name: str = Field(description="The name of the action step taken by the agent")
    preconditions: List[str] = Field("The list of conditions that need to be met to perform this step")
    events: List[str] = Field("The list of events that should happen in this step")
    success_indicators: List[str] = Field(description="The list of success indicators indicating the step has been successfully completed")
    

class Steps(BaseModel):
    steps: List[StepItem] = Field(description="The list of all steps performed by the agent")


def extract_steps(agent_logs_path: PathLike) -> Union[Steps, None]:
    with open(agent_logs_path, 'r') as f:
        logs_content = f.read()
    chat = client.chat.create(model="grok-4-1-fast-non-reasoning")
    chat.append(system(STEP_EXTRACTION_PROMPT))
    chat.append(user(str(logs_content)))
    
    response, steps = chat.parse(Steps)
    assert isinstance(steps, Steps)
    
    print(steps.steps)
    
    counter = 0
    for step in steps.steps:
        print(counter + 1)
        print("Step name: ", step.step_name)
        print("Precondiitons: ", step.preconditions)
        print("Events: ", step.events)
        print("Success Indicators: ", step.success_indicators)
        print("-"*20)
        counter +=1
        
    return steps
    

if __name__ == "__main__":
    agent_logs_path = r"D:\Code\Assignment\testzeus\logs\agent_inner_logs.json"
    extract_steps(agent_logs_path)
    
    