
import re
from typing import ClassVar


class KeywordRoutingStrategy:
    """Infer agent capabilities from task descriptions."""

    KEYWORD_CAPABILITIES: ClassVar[dict[str, tuple[str, ...]]] = {
        "planning": (
            "plan",
            "planning",
            "roadmap",
            "schedule",
            "prioritize",
            "break down",
        ),
        "research": (
            "research",
            "investigate",
            "explore",
            "gather information",
            "analyze topic",
            "find information",
        ),
        "coding": (
            "code",
            "coding",
            "program",
            "programming",
            "implement",
            "debug",
            "develop",
            "software",
            "python",
            "javascript",
        ),
        "automation": (
            "automate",
            "automation",
            "workflow",
            "automate process",
            "repetitive task",
        ),
        "verification": (
            "verify",
            "verification",
            "validate",
            "review",
            "quality assurance",
            "check correctness",
        ),
    }

    CAPABILITY_MAP: ClassVar[dict[str, tuple[str, ...]]] = {
        "planning": ("task_planning",),
        "research": ("information_gathering",),
        "coding": ("code_generation",),
        "automation": ("workflow_automation",),
        "verification": ("result_validation",),
    }

    def infer_capabilities(self, description: str) -> set[str]:
        """Identify likely capabilities required by a task."""

        normalized = description.lower()
        inferred: set[str] = set()

        for category, keywords in self.KEYWORD_CAPABILITIES.items():
            for keyword in keywords:
                pattern = rf"\b{re.escape(keyword)}\b"

                if re.search(pattern, normalized):
                    inferred.update(self.CAPABILITY_MAP[category])
                    break

        return inferred
