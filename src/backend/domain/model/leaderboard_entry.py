from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class LeaderboardEntry:
    user_id: UUID
    login: str
    win_ratio: float
