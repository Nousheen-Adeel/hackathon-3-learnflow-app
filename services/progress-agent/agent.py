"""Progress Agent - Tracks and reports learner progress via Dapr state."""

import json
from datetime import datetime, timezone
import httpx
from config import settings
from models import TaskRequest, TaskResponse


class Agent:
    """Tracks topics covered, exercises completed, and skill levels per learner."""

    SKILL_THRESHOLDS = {"beginner": 0, "intermediate": 3, "advanced": 7}

    def __init__(self):
        self.dapr_url = f"http://localhost:{settings.DAPR_HTTP_PORT}"

    async def process(self, request: TaskRequest) -> TaskResponse:
        state = await self._get_state(f"progress:{request.session_id}")
        result = await self._think(request, state)
        await self._save_state(request.session_id, {
            "last_input": request.input,
            "last_output": result,
        })
        return TaskResponse(
            session_id=request.session_id,
            output=result,
            agent=settings.SERVICE_NAME,
        )

    async def _think(self, request: TaskRequest, state: dict) -> str:
        """Return a progress summary or record new activity from context."""
        context = request.context or {}
        action = context.get("action", "summary")
        progress = state if state else self._empty_progress()

        if action == "record_topic":
            topic = context.get("topic", "unknown")
            progress["topics_covered"].append(topic)
            progress["topics_covered"] = list(set(progress["topics_covered"]))
            progress["skill_levels"][topic] = progress["skill_levels"].get(topic, 0) + 1
            progress["last_activity"] = datetime.now(timezone.utc).isoformat()
            await self._save_state(f"progress:{request.session_id}", progress)
            return json.dumps({"status": "recorded", "topic": topic}, indent=2)

        if action == "record_exercise":
            ex_id = context.get("exercise_id", "unknown")
            progress["exercises_completed"].append(ex_id)
            progress["exercises_completed"] = list(set(progress["exercises_completed"]))
            progress["total_exercises"] = len(progress["exercises_completed"])
            progress["last_activity"] = datetime.now(timezone.utc).isoformat()
            await self._save_state(f"progress:{request.session_id}", progress)
            return json.dumps({"status": "recorded", "exercise_id": ex_id}, indent=2)

        # Default: return full summary
        summary = {
            "session_id": request.session_id,
            "topics_covered": progress.get("topics_covered", []),
            "total_topics": len(progress.get("topics_covered", [])),
            "exercises_completed": len(progress.get("exercises_completed", [])),
            "skill_levels": self._compute_labels(progress.get("skill_levels", {})),
            "last_activity": progress.get("last_activity", "none"),
        }
        return json.dumps(summary, indent=2)

    def _compute_labels(self, skill_scores: dict) -> dict:
        """Convert numeric skill scores into human-readable labels."""
        labels = {}
        for topic, score in skill_scores.items():
            if score >= self.SKILL_THRESHOLDS["advanced"]:
                labels[topic] = "advanced"
            elif score >= self.SKILL_THRESHOLDS["intermediate"]:
                labels[topic] = "intermediate"
            else:
                labels[topic] = "beginner"
        return labels

    @staticmethod
    def _empty_progress() -> dict:
        return {
            "topics_covered": [],
            "exercises_completed": [],
            "skill_levels": {},
            "total_exercises": 0,
            "last_activity": "none",
        }

    async def _get_state(self, key: str) -> dict:
        try:
            async with httpx.AsyncClient() as client:
                resp = await client.get(f"{self.dapr_url}/v1.0/state/statestore/{key}")
                if resp.status_code == 200 and resp.text:
                    return resp.json()
        except httpx.ConnectError:
            pass
        return {}

    async def _save_state(self, key: str, value: dict) -> None:
        try:
            async with httpx.AsyncClient() as client:
                await client.post(
                    f"{self.dapr_url}/v1.0/state/statestore",
                    json=[{"key": key, "value": value}],
                )
        except httpx.ConnectError:
            pass
