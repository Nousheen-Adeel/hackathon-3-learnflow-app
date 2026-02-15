"""Debug Agent - Analyzes errors and code to help learners fix bugs."""

import json
import re
import httpx
from config import settings
from models import TaskRequest, TaskResponse


ERROR_HINTS = {
    "NameError": {
        "cause": "A variable or function is used before it is defined.",
        "fix": "Check spelling and ensure the name is defined or imported before use.",
    },
    "TypeError": {
        "cause": "An operation was applied to an object of the wrong type.",
        "fix": "Verify argument types. Use type() or isinstance() to inspect values.",
    },
    "IndexError": {
        "cause": "A list or sequence index is out of range.",
        "fix": "Check the length of the sequence before accessing by index.",
    },
    "KeyError": {
        "cause": "A dictionary key does not exist.",
        "fix": "Use dict.get(key, default) or check membership with 'if key in dict'.",
    },
    "AttributeError": {
        "cause": "An object does not have the requested attribute or method.",
        "fix": "Verify the object type and check available attributes with dir().",
    },
    "SyntaxError": {
        "cause": "The code has invalid Python syntax.",
        "fix": "Look for missing colons, unmatched brackets, or incorrect indentation.",
    },
    "ImportError": {
        "cause": "A module or name could not be imported.",
        "fix": "Ensure the package is installed (pip install) and the name is correct.",
    },
    "ValueError": {
        "cause": "A function received an argument with the right type but wrong value.",
        "fix": "Validate inputs before passing them. Check expected ranges or formats.",
    },
}


class Agent:
    """Helps learners debug code by analyzing error messages and code snippets."""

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
        """Parse the error from the user's input and provide debugging guidance."""
        text = request.input
        error_type = self._detect_error_type(text)
        line_number = self._extract_line_number(text)

        if error_type and error_type in ERROR_HINTS:
            hint = ERROR_HINTS[error_type]
            diagnosis = {
                "error_type": error_type,
                "likely_cause": hint["cause"],
                "suggested_fix": hint["fix"],
                "line_reference": line_number,
                "next_steps": [
                    "Add a print() statement before the failing line to inspect values.",
                    "Read the full traceback from bottom to top.",
                    f"Search for common {error_type} patterns in your code.",
                ],
            }
        else:
            diagnosis = {
                "error_type": "Unknown",
                "likely_cause": "Could not auto-detect the error type from your input.",
                "suggested_fix": "Paste the full traceback so I can give specific guidance.",
                "line_reference": line_number,
                "next_steps": [
                    "Copy the complete error traceback and share it here.",
                    "Include the code snippet that triggers the error.",
                ],
            }

        return json.dumps(diagnosis, indent=2)

    def _detect_error_type(self, text: str) -> str:
        """Extract the Python exception class name from the text."""
        match = re.search(r"(\w*Error)\b", text)
        return match.group(1) if match else ""

    def _extract_line_number(self, text: str) -> str:
        """Pull a line number reference from a traceback if present."""
        match = re.search(r"line\s+(\d+)", text, re.IGNORECASE)
        return f"line {match.group(1)}" if match else "not detected"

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
