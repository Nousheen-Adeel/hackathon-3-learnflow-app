# LearnFlow

AI-powered learning platform built with cloud-native microservices. Each learning domain is handled by a specialized AI agent communicating via Dapr pub/sub over Kafka.

## Architecture

```
┌─────────────┐     ┌──────────────┐     ┌─────────────────┐
│  Next.js UI  │────▶│ Triage Agent │────▶│ Specialized     │
│  + Monaco    │◀────│  (Router)    │◀────│ Agent Services  │
└─────────────┘     └──────────────┘     └─────────────────┘
                           │                      │
                    ┌──────┴──────┐         ┌─────┴─────┐
                    │    Kafka    │         │ PostgreSQL │
                    │  (Pub/Sub)  │         │  (State)   │
                    └─────────────┘         └───────────┘
```

## Agent Services

| Service | Port | Purpose |
|---------|------|---------|
| `triage-agent` | 8001 | Routes requests to specialized agents |
| `concepts-agent` | 8002 | Explains programming concepts |
| `code-review-agent` | 8003 | Reviews code for quality and issues |
| `debug-agent` | 8004 | Helps debug errors and exceptions |
| `exercise-agent` | 8005 | Generates coding exercises |
| `progress-agent` | 8006 | Tracks learning progress |
| `frontend` | 3000 | Next.js web interface |

## Quick Start

### Docker Compose (Development)
```bash
docker-compose up --build
```

### Kubernetes (Minikube)
```bash
minikube start
bash k8s/deploy-all.sh
minikube service learnflow-frontend -n learnflow
```

## Tech Stack

- **Frontend:** Next.js, React, TypeScript, Monaco Editor, Tailwind CSS
- **Backend:** FastAPI, Python, Dapr
- **Infrastructure:** Kafka, PostgreSQL, Kubernetes, Docker
- **AI:** Claude / OpenAI (configurable)

## Built With Skills

This app was built using skills from the [skills-library](../skills-library):
- `fastapi-dapr-agent` — Scaffolded all 6 backend services
- `kafka-k8s-setup` — Deployed Kafka infrastructure
- `postgres-k8s-setup` — Deployed PostgreSQL infrastructure
- `nextjs-k8s-deploy` — Frontend deployment
- `agents-md-gen` — Generated AGENTS.md
