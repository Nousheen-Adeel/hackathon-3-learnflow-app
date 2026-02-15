---
sidebar_position: 2
---

# Architecture

## System Overview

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

## Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Frontend | Next.js, React, TypeScript, Monaco Editor | Interactive web UI |
| Backend | FastAPI, Python, Dapr | Agent microservices |
| Messaging | Apache Kafka (via Dapr pub/sub) | Event-driven communication |
| State | PostgreSQL (via Dapr state store) | Persistent state management |
| Orchestration | Kubernetes (Minikube) | Container orchestration |
| Packaging | Docker, Helm | Containerization and deployment |

## Agent Services

Each agent is a FastAPI microservice with a Dapr sidecar for state management and pub/sub messaging.

| Service | Port | Responsibility |
|---------|------|---------------|
| `triage-agent` | 8001 | Routes user requests to the right specialized agent |
| `concepts-agent` | 8002 | Explains programming concepts with examples |
| `code-review-agent` | 8003 | Analyzes code for security, style, and best practices |
| `debug-agent` | 8004 | Diagnoses errors and suggests fixes |
| `exercise-agent` | 8005 | Generates coding exercises with hints |
| `progress-agent` | 8006 | Tracks learning progress and skill levels |

## Communication Patterns

### Request/Response (Synchronous)
The frontend calls the API route, which proxies to agent services directly via HTTP.

### Pub/Sub (Asynchronous)
Agents can publish events to Kafka topics via Dapr for background processing. For example, when a user completes an exercise, the exercise-agent publishes an event that the progress-agent consumes to update skill levels.

### State Management
Each agent uses Dapr state store (backed by PostgreSQL) to persist session state, learning progress, and exercise history.
