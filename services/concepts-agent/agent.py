"""Concepts Agent - Explains programming concepts in a structured format."""

import json
import httpx
from config import settings
from models import TaskRequest, TaskResponse


CONCEPT_CATALOG = {
    "recursion": ["base case", "stack overflow", "iteration", "memoization"],
    "closure": ["scope", "first-class functions", "lexical environment"],
    "polymorphism": ["inheritance", "interfaces", "method overriding"],
    "async": ["event loop", "promises", "concurrency", "coroutines"],
    "api": ["rest", "http methods", "endpoints", "authentication"],
    "oop": ["classes", "encapsulation", "inheritance", "polymorphism"],
    "database": ["sql", "normalization", "indexing", "transactions"],
}


class Agent:
    """Explains programming concepts with structured, educational responses."""

    def __init__(self):
        self.dapr_url = f"http://localhost:{settings.DAPR_HTTP_PORT}"

    async def process(self, request: TaskRequest) -> TaskResponse:
        state = await self._get_state(request.session_id)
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
        """Build a structured concept explanation from the user's query."""
        topic = request.input.strip()
        concept_key = self._match_concept(topic)

        related = CONCEPT_CATALOG.get(concept_key, [])
        previously_covered = state.get("topics_seen", [])

        explanation = {
            "concept": concept_key or topic,
            "explanation": (
                f"Here is a breakdown of '{concept_key or topic}': "
                f"This is a fundamental concept in software development. "
                f"Study the example below and try to modify it to deepen your understanding."
            ),
            "code_example": f"# TODO: insert runnable example for '{concept_key or topic}'",
            "related_concepts": related,
            "tip": (
                "You've already seen: " + ", ".join(previously_covered)
                if previously_covered
                else "This is your first concept -- welcome!"
            ),
        }

        # Track topics for this session
        updated_topics = list(set(previously_covered + [concept_key or topic]))
        await self._save_state(
            f"{request.session_id}:concepts",
            {"topics_seen": updated_topics},
        )

        return json.dumps(explanation, indent=2)

    def _match_concept(self, text: str) -> str:
        """Fuzzy-match the user query to a known concept key."""
        text_lower = text.lower()
        for key in CONCEPT_CATALOG:
            if key in text_lower:
                return key
        return ""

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
