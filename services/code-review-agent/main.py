"""code-review-agent - FastAPI + Dapr Agent Service."""

from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from models import TaskRequest, TaskResponse, HealthResponse
from agent import Agent
from config import settings

agent = Agent()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup/shutdown lifecycle."""
    print(f"Starting {settings.SERVICE_NAME}...")
    yield
    print(f"Shutting down {settings.SERVICE_NAME}...")


app = FastAPI(
    title="code-review-agent",
    version="0.1.0",
    lifespan=lifespan,
)


@app.get("/health", response_model=HealthResponse)
async def health():
    return HealthResponse(status="healthy", service=settings.SERVICE_NAME)


@app.post("/process", response_model=TaskResponse)
async def process_task(request: TaskRequest):
    """Process a task through the agent."""
    try:
        result = await agent.process(request)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Dapr subscription endpoint
@app.get("/dapr/subscribe")
async def subscribe():
    return [{
        "pubsubname": "kafka-pubsub",
        "topic": "code_review_agent_tasks",
        "route": "/handle-event",
    }]


@app.post("/handle-event")
async def handle_event(event: dict):
    """Handle incoming Dapr pub/sub events."""
    data = event.get("data", {})
    request = TaskRequest(**data)
    result = await agent.process(request)
    return {"status": "ok", "result": result.dict()}
