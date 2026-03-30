from fastapi import APIRouter, HTTPException, Query

from app.models.schemas import FeedbackRequest, FeedbackResponse, OptimizePromptResponse
from app.services.prompt_rl import prompt_optimizer, reward_model

router = APIRouter()


@router.post("/feedback", response_model=FeedbackResponse)
async def submit_feedback(request: FeedbackRequest):
    try:
        reward = reward_model.store_feedback(
            request.generation_id,
            rating=request.rating,
            liked=request.liked,
        )
        return FeedbackResponse(generation_id=request.generation_id, reward=reward)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/optimize-prompt", response_model=OptimizePromptResponse)
async def optimize_prompt(
    prompt: str = Query(..., min_length=3),
    mode: str = Query("text", pattern="^(text|image)$"),
):
    optimized = prompt_optimizer.optimize_prompt(prompt, mode)
    ranked = prompt_optimizer.rerank_variations(prompt, mode)
    return OptimizePromptResponse(
        original_prompt=optimized["original_prompt"],
        optimized_prompt=optimized["optimized_prompt"],
        mode=mode,
        strategy=optimized["strategy"],
        decision=optimized["decision"],
        keywords=optimized["keywords"],
        ranked_variations=ranked,
    )
