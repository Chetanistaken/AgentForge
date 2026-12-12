
import asyncio
import os
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from agentforge.agents.models import AgentRequest
from agentforge.agents.specialists import (
    AutomationAgent,
    CodingAgent,
    PlanningAgent,
    ResearchAgent,
    VerificationAgent,
)
from agentforge.llm.config import LLMConfig
from agentforge.llm.factory import LLMFactory


app = FastAPI(
    title="AgentForge Studio",
    description="Visual workspace for AI agents",
    version="0.2.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


AGENT_REGISTRY = {
    "research": ResearchAgent,
    "planning": PlanningAgent,
    "coding": CodingAgent,
    "automation": AutomationAgent,
    "verification": VerificationAgent,
}


class TaskInput(BaseModel):
    description: str
    agent: str = "research"


@app.get("/")
async def home():
    return {
        "name": "AgentForge Studio",
        "status": "running",
        "version": "0.2.0",
    }


@app.get("/api/agents")
async def list_agents():
    return {
        "agents": [
            {
                "name": name,
                "description": agent_class.description,
                "capabilities": list(agent_class.capabilities),
                "status": "available",
            }
            for name, agent_class in AGENT_REGISTRY.items()
        ]
    }


@app.post("/api/tasks")
async def run_task(task: TaskInput):
    if not task.description.strip():
        raise HTTPException(
            status_code=400,
            detail="Task description cannot be empty.",
        )

    agent_name = task.agent.strip().lower()

    if agent_name not in AGENT_REGISTRY:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown agent: {agent_name}",
        )

    if not os.getenv("AGENTFORGE_LLM_API_KEY"):
        raise HTTPException(
            status_code=503,
            detail="LLM API key is not configured.",
        )

    try:
        config = LLMConfig.from_environment()
        config.validate()

        provider = LLMFactory.create(config)
        agent_class = AGENT_REGISTRY[agent_name]
        agent = agent_class(provider=provider)

        request = AgentRequest(
            task_id=f"studio-{uuid4().hex[:12]}",
            description=task.description,
        )

        response = await asyncio.wait_for(
            agent.execute(request),
            timeout=120,
        )

        return {
            "success": response.success,
            "agent": response.agent_name,
            "result": response.content,
            "metadata": response.metadata,
        }

    except asyncio.TimeoutError:
        raise HTTPException(
            status_code=504,
            detail="Agent execution timed out.",
        ) from None

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=str(exc),
        ) from exc

