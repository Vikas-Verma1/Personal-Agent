import cohere
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import get_db
from config import settings
from tools import fetch_calendar_events, fetch_notion_tasks

router = APIRouter(prefix="/api", tags=["Agent Engine"])
co = cohere.Client(api_key=settings.COHERE_API_KEY)

class ChatRequest(BaseModel):
    message: str

# Concrete JSON Tool definitions formatted directly for the Cohere Client
DEFINED_TOOLS = [
    {
        "name": "fetch_calendar_events",
        "description": "Retrieves high-priority upcoming events and scheduling parameters from the user's connected Google Calendar workspace.",
        "parameter_definitions": {}
    },
    {
        "name": "fetch_notion_tasks",
        "description": "Queries the connected internal task matrix to scan for items matching a target workflow status indicator.",
        "parameter_definitions": {
            "status": {
                "description": "Filter condition to query tasks. Defaults to 'Incomplete'.",
                "type": "str",
                "required": False
            }
        }
    }
]

@router.post("/agent/chat")
async def run_agent_loop(payload: ChatRequest, db: Session = Depends(get_db)):
    user_id = "default_user"
    current_message = payload.message
    tool_results = []

    # Orchestration Loop running execution passes sequentially
    for _ in range(3):
        response = co.chat(
            message=current_message,
            tools=DEFINED_TOOLS,
            tool_results=tool_results if tool_results else None,
            model="command-r-plus-08-2024"
        )

        # Base Condition: Response ready with complete summary
        if not response.tool_calls:
            return {"response": response.text}

        # Step Condition: Intercept calls, invoke scripts, prepare feed
        tool_results = []
        for call in response.tool_calls:
            output_data = {}
            if call.name == "fetch_calendar_events":
                output_data = await fetch_calendar_events(user_id, db)
            elif call.name == "fetch_notion_tasks":
                status_arg = call.parameters.get("status", "Incomplete")
                output_data = await fetch_notion_tasks(status=status_arg)

            tool_results.append({
                "call": call,
                "outputs": [output_data]
            })
            
    return {"response": "System pipeline processing limit hit before stable resolution."}