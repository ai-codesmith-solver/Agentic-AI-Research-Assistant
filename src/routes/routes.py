"""
routes.py

Defines the FastAPI routes and endpoints for the application,
including the main chatbot interface and API request handling.
"""
from fastapi import APIRouter, HTTPException
from src.schema.schema import user_request, user_response
from src.main_pipeline.main_pipeline import run_agent_pipeline
from src.helper.generate_id import generate_thread_id
router = APIRouter()


@router.get("/")
def root():
    return {"message": "Welcome to the Agentic AI Research Assistant API!"}


@router.post("/chatbot", response_model=user_response)
async def chatbot_response(user_input: user_request):
    """
    Receives a user query, runs it through the LangGraph agent pipeline,
    and returns the AI response along with the tools/sources used.
    """
    if not user_input.query or not user_input.query.strip():
        raise HTTPException(
            status_code=400,
            detail="Input cannot be empty. Please provide a valid query."
        )

    try:
        # Generate a unique thread ID for this conversation
        thread_id = generate_thread_id()

        result = await run_agent_pipeline(query=user_input.query.strip(), thread_id=thread_id)

        return user_response(
            response=result["response"],
            tools_used=result["tools_used"],
            retrieved_docs=result["retrieved_docs"],
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred while processing your request: {str(e)}"
        )