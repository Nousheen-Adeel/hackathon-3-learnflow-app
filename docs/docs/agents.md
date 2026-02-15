---
sidebar_position: 3
---

# Agent Services

## Triage Agent

**Purpose:** Routes incoming learning requests to the appropriate specialized agent.

**How it works:** Analyzes user input using keyword matching to classify intent (concept explanation, code review, debugging, exercises, or progress tracking), then forwards the request via Dapr service invocation.

**Endpoint:** `POST /process`

## Concepts Agent

**Purpose:** Explains programming concepts with structured responses.

**Features:**
- Fuzzy-matches user queries to a concept catalog
- Returns: concept name, explanation, code example, related concepts
- Tracks visited topics in session state for personalized tips

## Code Review Agent

**Purpose:** Analyzes code for quality issues.

**Detection patterns:**
- **Security:** `eval()`, `exec()`, hardcoded passwords, `pickle`, `shell=True`
- **Style:** bare except, wildcard imports, global variables, type comparison with `type()`
- Computes metrics: line count, docstring presence, type hints

**Output:** Structured findings with line numbers and severity rating.

## Debug Agent

**Purpose:** Helps diagnose and fix code errors.

**Supported errors:** NameError, TypeError, IndexError, KeyError, AttributeError, SyntaxError, ImportError, ValueError

**Output:** Error type, likely cause, suggested fix, line reference, and next steps.

## Exercise Agent

**Purpose:** Generates coding exercises matched to skill level.

**Features:**
- Exercise bank covering strings, lists, dictionaries, recursion, algorithms
- Difficulty levels: beginner, intermediate, advanced
- Tracks completed exercises to avoid repeats
- Returns: problem statement, hints, expected output format

## Progress Agent

**Purpose:** Tracks learning journey across sessions.

**Actions:**
- `record_topic` — Records a topic studied and increments skill score
- `record_exercise` — Tracks completed exercise IDs
- `summary` — Returns full progress dashboard with skill levels

**Skill levels:** Beginner (0-2), Intermediate (3-5), Advanced (6+)
