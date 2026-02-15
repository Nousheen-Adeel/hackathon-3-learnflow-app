"""Triage Agent - Routes learning requests to the appropriate specialist agent."""

import httpx
from config import settings
from models import TaskRequest, TaskResponse


class Agent:
    """Routes incoming requests to the correct LearnFlow agent based on intent."""

    ROUTING_KEYWORDS = {
        "concepts-agent": [
            "explain", "what is", "how does", "concept", "define", "theory",
            "meaning", "understand", "learn about", "tell me about",
        ],
        "code-review-agent": [
            "review", "improve", "refactor", "clean up", "best practice",
            "code quality", "optimize my code", "feedback on",
        ],
        "debug-agent": [
            "error", "bug", "fix", "debug", "traceback", "exception",
            "not working", "fails", "crash", "broken", "issue",
        ],
        "exercise-agent": [
            "exercise", "practice", "challenge", "problem", "quiz",
            "assignment", "task", "drill", "test me", "give me a",
        ],
        "progress-agent": [
            "progress", "track", "history", "score", "stats",
            "how am i doing", "summary", "dashboard", "skill level",
        ],
    }

    def __init__(self):
        self.dapr_url = f"http://localhost:{settings.DAPR_HTTP_PORT}"

    async def process(self, request: TaskRequest) -> TaskResponse:
        """Process a task request by routing it to the appropriate agent."""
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
        """Analyze user input and route to the appropriate specialist agent."""
        user_input = request.input.lower()
        target = self._classify_intent(user_input)

        response = await self._invoke_service(target, "process", {
            "session_id": request.session_id,
            "input": request.input,
            "context": request.context or {},
        })

        if "error" in response:
            return f"[triage] Routed to {target}, but it returned: {response['error']}"
        return response.get("output", str(response))

    def _classify_intent(self, text: str) -> str:
        """Match user input against keyword lists to determine target agent."""
        scores = {agent: 0 for agent in self.ROUTING_KEYWORDS}
        for agent, keywords in self.ROUTING_KEYWORDS.items():
            for kw in keywords:
                if kw in text:
                    scores[agent] += 1
        best = max(scores, key=scores.get)
        return best if scores[best] > 0 else "concepts-agent"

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

    async def _invoke_service(self, app_id: str, method: str, data: dict) -> dict:
        try:
            async with httpx.AsyncClient() as client:
                resp = await client.post(
                    f"{self.dapr_url}/v1.0/invoke/{app_id}/method/{method}",
                    json=data,
                )
                return resp.json()
        except httpx.ConnectError:
            return {"error": "Service unavailable"}
