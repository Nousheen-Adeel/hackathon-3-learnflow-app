---
sidebar_position: 4
---

# Skills Guide

## What is a Skill?

A Skill is a reusable, self-contained unit of automation designed for AI agents. Skills follow the **MCP Code Execution** pattern — every action is expressed as executable code, making agent operations transparent and reproducible.

## Skills Library

LearnFlow was built using these 7 skills:

### agents-md-gen
**Purpose:** Generate AGENTS.md for any repository

```bash
python .claude/skills/agents-md-gen/scripts/generate_agents_md.py
```

Scans repo structure, detects tech stack, and generates a comprehensive AGENTS.md.

### kafka-k8s-setup
**Purpose:** Deploy Apache Kafka on Kubernetes via Helm

```bash
bash .claude/skills/kafka-k8s-setup/scripts/deploy.sh [namespace]
python .claude/skills/kafka-k8s-setup/scripts/verify.py [namespace]
```

### postgres-k8s-setup
**Purpose:** Deploy PostgreSQL on Kubernetes via Helm

```bash
bash .claude/skills/postgres-k8s-setup/scripts/deploy.sh [namespace]
python .claude/skills/postgres-k8s-setup/scripts/verify.py [namespace]
python .claude/skills/postgres-k8s-setup/scripts/migrate.py <migrations_dir> [namespace]
```

### fastapi-dapr-agent
**Purpose:** Scaffold FastAPI + Dapr AI agent microservices

```bash
python .claude/skills/fastapi-dapr-agent/scripts/scaffold.py <service_name> [--output-dir <dir>]
```

Generates complete service with: main.py, agent.py, models.py, config.py, Dockerfile, Dapr components.

### mcp-code-execution
**Purpose:** MCP Code Execution pattern wrapper

Provides `MCPCodeExecutor` class for wrapping operations in auditable, executable code blocks.

### nextjs-k8s-deploy
**Purpose:** Build and deploy Next.js to Kubernetes

```bash
bash .claude/skills/nextjs-k8s-deploy/scripts/build_and_deploy.sh <app_dir> [namespace]
```

### docusaurus-deploy
**Purpose:** Deploy Docusaurus documentation sites

```bash
bash .claude/skills/docusaurus-deploy/scripts/setup.sh <docs_dir>
bash .claude/skills/docusaurus-deploy/scripts/deploy.sh <docs_dir>
```

## Creating New Skills

See the [Skill Development Guide](https://github.com) in the skills-library repository for detailed instructions on creating new skills.

## Goose Compatibility

Each skill also includes a `recipe.yaml` for Goose compatibility. Goose recipes follow the AAIF standard format and can be used interchangeably with SKILL.md files.
