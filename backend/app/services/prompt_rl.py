import json
import logging
import random
import re
import sqlite3
import threading
import uuid
from collections import Counter
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

DB_PATH = Path("data") / "feedback_rl.db"


class RewardModel:
    def __init__(self, db_path: str | Path = DB_PATH):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS ad_generations (
                    generation_id TEXT PRIMARY KEY,
                    mode TEXT NOT NULL,
                    original_prompt TEXT NOT NULL,
                    optimized_prompt TEXT NOT NULL,
                    headline TEXT NOT NULL,
                    description TEXT NOT NULL,
                    cta TEXT NOT NULL,
                    strategy TEXT NOT NULL,
                    metadata_json TEXT,
                    reward REAL,
                    rating INTEGER,
                    liked INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            conn.commit()

    def create_generation(
        self,
        *,
        mode: str,
        original_prompt: str,
        optimized_prompt: str,
        headline: str,
        description: str,
        cta: str,
        strategy: str,
        metadata: dict[str, Any] | None = None,
    ) -> str:
        generation_id = uuid.uuid4().hex
        payload = (
            generation_id,
            mode,
            original_prompt,
            optimized_prompt,
            headline,
            description,
            cta,
            strategy,
            json.dumps(metadata or {}),
        )
        with self._lock, self._connect() as conn:
            conn.execute(
                """
                INSERT INTO ad_generations (
                    generation_id, mode, original_prompt, optimized_prompt,
                    headline, description, cta, strategy, metadata_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                payload,
            )
            conn.commit()
        return generation_id

    def store_feedback(
        self,
        generation_id: str,
        *,
        rating: int | None = None,
        liked: bool | None = None,
    ) -> float:
        reward = self._normalize_reward(rating=rating, liked=liked)
        with self._lock, self._connect() as conn:
            cursor = conn.execute(
                "SELECT generation_id FROM ad_generations WHERE generation_id = ?",
                (generation_id,),
            )
            row = cursor.fetchone()
            if not row:
                raise ValueError("Generation ID not found.")

            conn.execute(
                """
                UPDATE ad_generations
                SET rating = ?, liked = ?, reward = ?
                WHERE generation_id = ?
                """,
                (rating, None if liked is None else int(liked), reward, generation_id),
            )
            conn.commit()
        return reward

    def get_strategy_stats(self, mode: str) -> dict[str, dict[str, float]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT strategy, COUNT(*) AS count, AVG(reward) AS avg_reward
                FROM ad_generations
                WHERE mode = ? AND reward IS NOT NULL
                GROUP BY strategy
                """,
                (mode,),
            ).fetchall()
        return {
            row["strategy"]: {
                "count": row["count"],
                "avg_reward": row["avg_reward"] or 0.0,
            }
            for row in rows
        }

    def get_high_reward_keywords(self, mode: str, min_reward: float = 0.75, limit: int = 50) -> list[str]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT optimized_prompt
                FROM ad_generations
                WHERE mode = ? AND reward >= ?
                ORDER BY reward DESC, created_at DESC
                LIMIT ?
                """,
                (mode, min_reward, limit),
            ).fetchall()

        tokens = Counter()
        stopwords = {
            "the", "and", "for", "with", "your", "into", "from", "this", "that",
            "have", "will", "just", "about", "their", "create", "make", "more",
            "brand", "product", "scene", "image", "advertisement", "poster",
        }
        for row in rows:
            words = re.findall(r"[a-zA-Z]{4,}", row["optimized_prompt"].lower())
            tokens.update(word for word in words if word not in stopwords)
        return [word for word, _ in tokens.most_common(8)]

    def get_top_patterns(self, mode: str, min_reward: float = 0.75, limit: int = 5) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT original_prompt, optimized_prompt, headline, description, cta, strategy, reward
                FROM ad_generations
                WHERE mode = ? AND reward >= ?
                ORDER BY reward DESC, created_at DESC
                LIMIT ?
                """,
                (mode, min_reward, limit),
            ).fetchall()
        return [dict(row) for row in rows]

    def get_generation(self, generation_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT generation_id, mode, original_prompt, optimized_prompt, headline,
                       description, cta, strategy, metadata_json, reward, rating, liked, created_at
                FROM ad_generations
                WHERE generation_id = ?
                """,
                (generation_id,),
            ).fetchone()
        if not row:
            return None
        item = dict(row)
        item["metadata"] = json.loads(item.pop("metadata_json") or "{}")
        if item.get("liked") is not None:
            item["liked"] = bool(item["liked"])
        return item

    def list_generations(self, limit: int = 20) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT generation_id, mode, original_prompt, optimized_prompt, headline,
                       description, cta, strategy, metadata_json, reward, rating, liked, created_at
                FROM ad_generations
                ORDER BY datetime(created_at) DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        items = []
        for row in rows:
            item = dict(row)
            item["metadata"] = json.loads(item.pop("metadata_json") or "{}")
            if item.get("liked") is not None:
                item["liked"] = bool(item["liked"])
            items.append(item)
        return items

    def _normalize_reward(self, *, rating: int | None, liked: bool | None) -> float:
        if rating is not None:
            if rating < 1 or rating > 5:
                raise ValueError("Rating must be between 1 and 5.")
            return (rating - 1) / 4
        if liked is not None:
            return 1.0 if liked else 0.0
        raise ValueError("Either rating or liked must be provided.")


class PromptOptimizer:
    def __init__(self, reward_model: RewardModel, epsilon: float = 0.2):
        self.reward_model = reward_model
        self.epsilon = epsilon
        self.templates = {
            "text": {
                "baseline": "",
                "benefit_focused": " Highlight the strongest customer benefit and keep the tone premium.",
                "conversion_focused": " Make the message conversion-focused with urgency and a clear offer.",
                "luxury_editorial": " Use a luxury editorial style with polished, aspirational language.",
            },
            "image": {
                "baseline": "",
                "scene_storytelling": " Emphasize the visual mood, setting, and emotional appeal.",
                "product_clarity": " Keep the product or subject as the hero and add clear selling points.",
                "social_campaign": " Make it feel like a social media campaign with catchy, modern phrasing.",
            },
        }

    def optimize_prompt(self, prompt: str, mode: str) -> dict[str, Any]:
        mode_templates = self.templates.get(mode, self.templates["text"])
        strategy, decision = self._choose_strategy(mode, list(mode_templates.keys()))
        suffix = mode_templates[strategy]

        keywords = self.reward_model.get_high_reward_keywords(mode)
        keyword_suffix = ""
        if keywords:
            keyword_suffix = " Successful themes from past high-rated ads: " + ", ".join(keywords[:4]) + "."

        top_patterns = self.reward_model.get_top_patterns(mode, limit=3)
        pattern_hint = ""
        if top_patterns:
            top_headlines = ", ".join(p["headline"] for p in top_patterns[:2] if p.get("headline"))
            if top_headlines:
                pattern_hint = f" Reuse winning headline energy similar to: {top_headlines}."

        optimized_prompt = f"{prompt.strip()}{suffix}{keyword_suffix}{pattern_hint}".strip()
        return {
            "original_prompt": prompt,
            "optimized_prompt": optimized_prompt,
            "strategy": strategy,
            "keywords": keywords[:4],
            "decision": decision,
        }

    def rerank_variations(self, prompt: str, mode: str, top_k: int = 3) -> list[dict[str, Any]]:
        mode_templates = self.templates.get(mode, self.templates["text"])
        stats = self.reward_model.get_strategy_stats(mode)
        ranked = []
        for strategy, suffix in mode_templates.items():
            avg_reward = stats.get(strategy, {}).get("avg_reward", 0.5)
            variation = f"{prompt.strip()}{suffix}".strip()
            ranked.append(
                {
                    "strategy": strategy,
                    "prompt": variation,
                    "score": round(avg_reward, 4),
                }
            )
        ranked.sort(key=lambda item: item["score"], reverse=True)
        return ranked[:top_k]

    def _choose_strategy(self, mode: str, strategies: list[str]) -> tuple[str, str]:
        stats = self.reward_model.get_strategy_stats(mode)
        if not stats or random.random() < self.epsilon:
            chosen = random.choice(strategies)
            logger.info("[RL] Exploring prompt strategy: %s", chosen)
            return chosen, "explore"

        chosen = max(
            strategies,
            key=lambda strategy: stats.get(strategy, {}).get("avg_reward", 0.0),
        )
        logger.info("[RL] Exploiting prompt strategy: %s", chosen)
        return chosen, "exploit"


reward_model = RewardModel()
prompt_optimizer = PromptOptimizer(reward_model=reward_model)
