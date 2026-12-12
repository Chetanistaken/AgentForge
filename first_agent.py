
import asyncio

from agentforge.agents.models import AgentRequest
from agentforge.agents.specialists import ResearchAgent
from agentforge.llm.config import LLMConfig
from agentforge.llm.factory import LLMFactory


async def main():
    config = LLMConfig.from_environment()
    config.validate()

    provider = LLMFactory.create(config)
    agent = ResearchAgent(provider=provider)

    request = AgentRequest(
        task_id="expense-tracker-001",
        description=(
            "Act as a senior software architect. "
            "Design a complete Python expense tracker application. "
            "Include the following:\n"
            "1. Project architecture\n"
            "2. Folder structure\n"
            "3. Required Python libraries\n"
            "4. Database design using SQLite\n"
            "5. Main application features\n"
            "6. Development roadmap with 5 milestones\n"
            "7. Testing strategy\n"
            "Make the blueprint practical for a first-year "
            "Computer Engineering student."
        ),
    )

    print("\nAgentForge Research Agent is working...\n")

    response = await agent.execute(request)

    print("\n--- EXPENSE TRACKER PROJECT BLUEPRINT ---\n")
    print(response.content)


if __name__ == "__main__":
    asyncio.run(main())
