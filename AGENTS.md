# AGENTS.md

> Auto-generated on 2026-02-16 02:19 by agents-md-gen skill.

## Repository Overview

This document provides AI agents with context about this repository's structure, conventions, and architecture.

## Directory Structure

```
learnflow-app/
├── .claude/
│   └── skills/
├── docs/
├── frontend/
│   ├── public/
│   │   ├── file.svg
│   │   ├── globe.svg
│   │   ├── next.svg
│   │   ├── vercel.svg
│   │   └── window.svg
│   ├── src/
│   │   ├── app/
│   │   └── components/
│   ├── .gitignore
│   ├── Dockerfile
│   ├── README.md
│   ├── eslint.config.mjs
│   ├── next-env.d.ts
│   ├── next.config.ts
│   ├── package-lock.json
│   ├── package.json
│   ├── postcss.config.mjs
│   └── tsconfig.json
├── k8s/
│   ├── migrations/
│   │   └── 001_init.sql
│   ├── agents.yaml
│   ├── dapr-components.yaml
│   ├── deploy-all.sh
│   ├── frontend.yaml
│   └── namespace.yaml
├── services/
│   ├── code-review-agent/
│   │   ├── dapr/
│   │   ├── Dockerfile
│   │   ├── agent.py
│   │   ├── config.py
│   │   ├── main.py
│   │   ├── models.py
│   │   └── requirements.txt
│   ├── concepts-agent/
│   │   ├── dapr/
│   │   ├── Dockerfile
│   │   ├── agent.py
│   │   ├── config.py
│   │   ├── main.py
│   │   ├── models.py
│   │   └── requirements.txt
│   ├── debug-agent/
│   │   ├── dapr/
│   │   ├── Dockerfile
│   │   ├── agent.py
│   │   ├── config.py
│   │   ├── main.py
│   │   ├── models.py
│   │   └── requirements.txt
│   ├── exercise-agent/
│   │   ├── dapr/
│   │   ├── Dockerfile
│   │   ├── agent.py
│   │   ├── config.py
│   │   ├── main.py
│   │   ├── models.py
│   │   └── requirements.txt
│   ├── progress-agent/
│   │   ├── dapr/
│   │   ├── Dockerfile
│   │   ├── agent.py
│   │   ├── config.py
│   │   ├── main.py
│   │   ├── models.py
│   │   └── requirements.txt
│   └── triage-agent/
│       ├── dapr/
│       ├── Dockerfile
│       ├── agent.py
│       ├── config.py
│       ├── main.py
│       ├── models.py
│       └── requirements.txt
├── .env.example
├── README.md
└── docker-compose.yml
```

## Tech Stack

- Docker
- Docker Compose
- FastAPI
- Kubernetes
- Next.js
- Node.js
- Python
- React

## Conventions

- Follow existing code patterns in the repository

## Key Files

- `README.md` — Project overview and setup instructions
- `AGENTS.md` — This file, context for AI agents
- `docker-compose.yml` — Docker Compose service definitions
- `.env.example` — Environment variable template

## Agent Instructions

1. Read this file first to understand the repository structure.
2. Check SKILL.md files in `.claude/skills/` for available automation.
3. Follow existing patterns when adding new code.
4. Run tests before committing changes.
5. Keep AGENTS.md updated when making structural changes.
