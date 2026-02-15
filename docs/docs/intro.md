---
sidebar_position: 1
slug: /intro
---

# LearnFlow

LearnFlow is an **AI-powered learning platform** built with cloud-native microservices. Each learning domain is handled by a specialized AI agent communicating via Dapr pub/sub over Kafka.

## What Makes LearnFlow Special

LearnFlow was built using the **Agentic Development paradigm** — the entire application was constructed by AI agents using reusable Skills, not manual coding.

### Key Features

- **Concept Explanations** — Ask about any programming concept and get structured explanations with examples
- **Code Review** — Paste code and get feedback on style, security, and best practices
- **Debug Assistance** — Share error messages and get diagnosis with suggested fixes
- **Coding Exercises** — Get generated exercises matched to your skill level
- **Progress Tracking** — Track topics covered, exercises completed, and skill growth

## Quick Start

### Docker Compose (Development)

```bash
cd learnflow-app
docker compose up --build -d
```

Access the app at **http://localhost:3000**

### Kubernetes (Minikube)

```bash
minikube start --cpus=4 --memory=8192 --driver=docker
bash k8s/deploy-all.sh
minikube service learnflow-frontend -n learnflow
```
