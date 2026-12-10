import re
from dataclasses import dataclass
from typing import ClassVar

from agentforge.memory.models import MemoryEntry


@dataclass(frozen=True)
class MemoryMatch:
    entry: MemoryEntry
    score: float


class KeywordMemoryRetriever:
    """Ranks memories using basic token overlap."""

    STOP_WORDS: ClassVar[set[str]] = {
        "a", "an", "the", "is", "are", "was", "were",
        "and", "or", "but", "to", "of", "in", "on",
        "for", "with", "this", "that", "it", "i", "you",
    }

    @classmethod
    def _tokens(cls, text: str) -> set[str]:
        words = set(re.findall(r"\b[a-zA-Z0-9_]+\b", text.lower()))
        return words - cls.STOP_WORDS

    def retrieve(
        self,
        query: str,
        memories: list[MemoryEntry],
        limit: int = 5,
    ) -> list[MemoryMatch]:
        if not query.strip() or limit <= 0:
            return []

        query_tokens = self._tokens(query)

        if not query_tokens:
            return []

        matches: list[MemoryMatch] = []

        for entry in memories:
            memory_tokens = self._tokens(entry.content)

            if not memory_tokens:
                continue

            overlap = query_tokens & memory_tokens

            if not overlap:
                continue

            score = len(overlap) / len(query_tokens)
            matches.append(MemoryMatch(entry=entry, score=score))

        matches.sort(key=lambda match: match.score, reverse=True)

        return matches[:limit]
