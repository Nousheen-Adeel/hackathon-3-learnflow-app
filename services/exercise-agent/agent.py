"""Exercise Agent - Generates coding exercises for learners."""

import json
import hashlib
import httpx
from config import settings
from models import TaskRequest, TaskResponse


EXERCISE_BANK = [
    {
        "topic": "strings",
        "difficulty": "beginner",
        "problem": "Write a function that reverses a string without using slicing.",
        "hints": ["Use a loop", "Build a new string character by character"],
        "expected_output": "reverse_string('hello') -> 'olleh'",
    },
    {
        "topic": "lists",
        "difficulty": "beginner",
        "problem": "Write a function that returns the second largest number in a list.",
        "hints": ["Sort the list or track two maximums", "Handle duplicates"],
        "expected_output": "second_largest([3, 1, 4, 1, 5]) -> 4",
    },
    {
        "topic": "dictionaries",
        "difficulty": "intermediate",
        "problem": "Write a function that counts word frequency in a sentence.",
        "hints": ["Use str.split()", "Store counts in a dict"],
        "expected_output": "word_freq('the cat and the hat') -> {'the': 2, 'cat': 1, 'and': 1, 'hat': 1}",
    },
    {
        "topic": "recursion",
        "difficulty": "intermediate",
        "problem": "Write a recursive function to compute the nth Fibonacci number.",
        "hints": ["Base cases: fib(0)=0, fib(1)=1", "Consider memoization for efficiency"],
        "expected_output": "fib(6) -> 8",
    },
    {
        "topic": "algorithms",
        "difficulty": "advanced",
        "problem": "Implement a binary search function that returns the index of a target in a sorted list.",
        "hints": ["Track low and high pointers", "Compare midpoint value to target"],
        "expected_output": "binary_search([1,3,5,7,9], 5) -> 2",
    },
]


class Agent:
    """Generates and serves coding exercises matched to the learner's level."""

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
        """Select an appropriate exercise based on topic and difficulty preferences."""
        text = request.input.lower()
        completed = state.get("completed_ids", [])

        # Filter by topic if mentioned
        candidates = EXERCISE_BANK
        for ex in EXERCISE_BANK:
            if ex["topic"] in text:
                candidates = [e for e in EXERCISE_BANK if e["topic"] == ex["topic"]]
                break

        # Filter by difficulty if mentioned
        for level in ("beginner", "intermediate", "advanced"):
            if level in text:
                candidates = [e for e in candidates if e["difficulty"] == level]
                break

        # Skip already-completed exercises
        remaining = [e for e in candidates if self._exercise_id(e) not in completed]
        if not remaining:
            remaining = candidates  # cycle back if all done

        exercise = remaining[0]
        eid = self._exercise_id(exercise)

        # Track completion
        updated = list(set(completed + [eid]))
        await self._save_state(request.session_id, {"completed_ids": updated})

        return json.dumps({
            "exercise_id": eid,
            "topic": exercise["topic"],
            "difficulty": exercise["difficulty"],
            "problem": exercise["problem"],
            "hints": exercise["hints"],
            "expected_output": exercise["expected_output"],
        }, indent=2)

    @staticmethod
    def _exercise_id(exercise: dict) -> str:
        return hashlib.md5(exercise["problem"].encode()).hexdigest()[:8]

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
