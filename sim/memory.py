from dataclasses import dataclass, field
from typing import List, Dict
from .state import Agent

@dataclass
class AgentMemory:
    agent: Agent
    witnessed_events: List[str] = field(default_factory=list)
    heard_claims: List[str] = field(default_factory=list)
    vote_outcomes: List[str] = field(default_factory=list)
    private_messages: List[str] = field(default_factory=list)
    last_known_locations: Dict[Agent, str] = field(default_factory=dict)
    rolling_summary: str = ""

def update_memory(memory: AgentMemory, event: str, type: str):
    if type == "witness":
        memory.witnessed_events.append(event)
    elif type == "hear":
        memory.heard_claims.append(event)
    elif type == "vote":
        memory.vote_outcomes.append(event)
    elif type == "private":
        memory.private_messages.append(event)
    # Update summary
    memory.rolling_summary += f"{event}\n"