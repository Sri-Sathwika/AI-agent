print("CHAT A")

from fastapi import APIRouter
from pydantic import BaseModel
from agents.rag_agent import rag_agent
from langchain_core.messages import HumanMessage, ToolMessage
from memory.chat_memory import (
    get_session_history,
    add_user_message,
    add_ai_message
)
print("CHAT B")

router = APIRouter()

# @router.get("/")
# def chat_test():
#     return {"message":"Chat router works"}

class ChatRequest(BaseModel):
    session_id:str
    message:str

@router.post("/")
async def chat(request: ChatRequest):
    add_user_message(
    request.session_id,
    request.message
)
    messages = get_session_history(
    request.session_id
)
    print("\n=== SESSION HISTORY ===")

    for msg in messages:
        print(type(msg).__name__, ":", msg.content[:100])
        # Remember where the current request starts
    initial_message_count = len(messages)

    result = rag_agent.invoke({
        "messages": messages
    })

    # Extract the final answer
    last_message = result["messages"][-1]

    if isinstance(last_message.content, list):
        answer = ""

        for item in last_message.content:
            if isinstance(item, dict) and item.get("type") == "text":
                answer += item.get("text", "")
    else:
        answer = str(last_message.content)

    # Extract sources from tool artifacts generated in this request
    sources = []

    new_messages = result["messages"][initial_message_count:]

    for msg in new_messages:
        if isinstance(msg, ToolMessage):
            artifact = msg.artifact

            if isinstance(artifact, dict):
                sources.extend(artifact.get("sources", []))

    print("\n=== ANSWER ===")
    print(answer)

    print("\n=== SOURCES ===")
    print(sources)

    add_ai_message(
        request.session_id,
        answer
    )

    return {
        "answer": answer,
        "sources": sources
    }