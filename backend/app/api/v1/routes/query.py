"""AI Natural Language Query route."""
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.deps import get_db, CurrentUserDep
from app.services.ai_query_service import answer_demand_query

router = APIRouter(tags=["query"])


class QueryRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=3,
        max_length=1000,
        description="Natural language question about FMCG demand, gaps, or opportunities.",
        examples=["Where is the biggest demand gap for biscuits in Bengaluru?"],
    )


@router.post("/")
async def ask_demand_question(
    body: QueryRequest,
    db: Session = Depends(get_db),
    current_user: CurrentUserDep = None,
) -> dict:
    """Answer a natural-language demand intelligence question.

    Automatically uses whichever LLM key is configured in .env:
    ANTHROPIC_API_KEY → Claude, OPENAI_API_KEY → GPT-4o, GOOGLE_API_KEY → Gemini.
    Falls back to a structured mock when no key is present.

    Returns a structured 5-part response: WHERE / WHAT / WHY / DO / IMPACT.
    """
    return await answer_demand_query(db=db, question=body.question)
