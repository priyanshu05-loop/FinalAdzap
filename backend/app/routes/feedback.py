from fastapi import APIRouter, HTTPException, Query

from app.models.schemas import FeedbackRequest, FeedbackResponse, HistoryItem, OptimizePromptResponse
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


@router.get("/history", response_model=list[HistoryItem])
async def get_history(limit: int = Query(20, ge=1, le=100)):
    rows = reward_model.list_generations(limit=limit)
    return [
        HistoryItem(
            generation_id=row["generation_id"],
            mode=row["mode"],
            original_prompt=row["original_prompt"],
            optimized_prompt=row["optimized_prompt"],
            headline=row["headline"],
            description=row["description"],
            cta=row["cta"],
            strategy=row["strategy"],
            platform=row["metadata"].get("platform", "instagram"),
            image_url=row["metadata"].get("image_url"),
            source_image_url=row["metadata"].get("source_image_url"),
            reward=row.get("reward"),
            rating=row.get("rating"),
            liked=row.get("liked"),
            created_at=row["created_at"],
            metadata=row["metadata"],
        )
        for row in rows
    ]
