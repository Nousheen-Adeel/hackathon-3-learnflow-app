"""Code Review Agent - Analyzes code for quality, security, and best practices."""

import json
import re
import httpx
from config import settings
from models import TaskRequest, TaskResponse


class Agent:
    """Reviews code snippets and returns structured feedback."""

    SECURITY_PATTERNS = [
        (r"eval\(", "Avoid eval() -- it can execute arbitrary code."),
        (r"exec\(", "Avoid exec() -- it can execute arbitrary code."),
        (r"password\s*=\s*['\"].+['\"]", "Hardcoded password detected."),
        (r"import\s+pickle", "pickle can deserialize malicious objects."),
        (r"shell\s*=\s*True", "shell=True in subprocess is a command-injection risk."),
    ]

    STYLE_PATTERNS = [
        (r"except:", "Bare except catches all exceptions including SystemExit."),
        (r"import \*", "Wildcard imports reduce code clarity."),
        (r"global\s+", "Global variables make code harder to test and reason about."),
        (r"type\(\w+\)\s*==", "Prefer isinstance() over type() comparison."),
    ]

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
        """Scan the submitted code and return categorized feedback."""
        code = request.input

        review = {
            "security_issues": self._check_patterns(code, self.SECURITY_PATTERNS),
            "style_issues": self._check_patterns(code, self.STYLE_PATTERNS),
            "metrics": {
                "total_lines": len(code.splitlines()),
                "blank_lines": sum(1 for l in code.splitlines() if not l.strip()),
                "has_docstrings": '"""' in code or "'''" in code,
                "has_type_hints": bool(re.search(r":\s*(str|int|float|bool|list|dict|None)", code)),
            },
            "suggestions": self._generate_suggestions(code),
        }

        severity = "clean"
        if review["security_issues"]:
            severity = "critical"
        elif review["style_issues"]:
            severity = "needs improvement"

        review["overall"] = severity
        return json.dumps(review, indent=2)

    def _check_patterns(self, code: str, patterns: list) -> list:
        """Run regex patterns against code, return list of matched warnings."""
        findings = []
        for pattern, message in patterns:
            matches = list(re.finditer(pattern, code))
            if matches:
                findings.append({
                    "warning": message,
                    "occurrences": len(matches),
                    "line_numbers": [
                        code[:m.start()].count("\n") + 1 for m in matches
                    ],
                })
        return findings

    def _generate_suggestions(self, code: str) -> list:
        """Produce general improvement suggestions based on code characteristics."""
        tips = []
        if len(code.splitlines()) > 50:
            tips.append("Consider breaking this into smaller functions.")
        if '"""' not in code and "'''" not in code:
            tips.append("Add docstrings to improve readability.")
        if "TODO" in code or "FIXME" in code:
            tips.append("There are outstanding TODOs/FIXMEs to address.")
        if not tips:
            tips.append("Code looks reasonable. Keep writing clean code!")
        return tips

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
