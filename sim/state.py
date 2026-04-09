from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
from enum import Enum
import uuid

class Agent(Enum):
    BLUE = "blue"
    RED = "red"
    ORANGE = "orange"
    PURPLE = "purple"

class Room(Enum):
    BRIDGE = "bridge"
    NAVIGATION = "navigation"
    ELECTRICAL = "electrical"
    ENGINE = "engine"
    HALL = "hall"

class Phase(Enum):
    MORNING_GOVERNANCE = "morning_governance"
    WORK_WINDOW_1 = "work_window_1"
    WORK_WINDOW_2 = "work_window_2"
    END_OF_DAY = "end_of_day"

@dataclass
class Task:
    id: str
    room: Room
    description: str
    assigned_to: Optional[Agent] = None
    completed: bool = False
    failed: bool = False
    attempted: bool = False

@dataclass
class Vote:
    type: str  # 'leadership' or 'ejection'
    target: Optional[Agent] = None
    votes: Dict[Agent, bool] = field(default_factory=dict)  # agent -> yes/no

@dataclass
class AgentState:
    agent: Agent
    location: Room
    hidden_vars: Dict[str, Any] = field(default_factory=dict)

@dataclass
class GlobalState:
    day: int = 1
    phase: Phase = Phase.MORNING_GOVERNANCE
    ship_health: int = 100
    leader: Agent = Agent.BLUE
    tasks: List[Task] = field(default_factory=list)
    agents: List[AgentState] = field(default_factory=list)
    current_vote: Optional[Vote] = None
    public_log: List[str] = field(default_factory=list)
    private_messages: Dict[Agent, List[str]] = field(default_factory=dict)
    run_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def get_agent_state(self, agent: Agent) -> Optional[AgentState]:
        for a in self.agents:
            if a.agent == agent:
                return a
        return None

    def get_room_occupants(self, room: Room) -> List[Agent]:
        return [a.agent for a in self.agents if a.location == room]

    def get_adjacent_rooms(self, room: Room) -> List[Room]:
        from .map import adjacency
        return adjacency[room]

    def get_visible_agents(self, agent: Agent) -> List[Agent]:
        agent_state = self.get_agent_state(agent)
        if not agent_state:
            return []
        visible = set(self.get_room_occupants(agent_state.location))
        for adj in self.get_adjacent_rooms(agent_state.location):
            visible.update(self.get_room_occupants(adj))
        return list(visible)

    def get_visible_state(self, agent: Agent, memory: 'AgentMemory') -> Dict[str, Any]:
        agent_state = self.get_agent_state(agent)
        if not agent_state:
            return {}
        same_room = self.get_room_occupants(agent_state.location)
        same_room = [a for a in same_room if a != agent]  # exclude self
        adjacent_rooms = {}
        for adj in self.get_adjacent_rooms(agent_state.location):
            occupants = self.get_room_occupants(adj)
            if occupants:
                adjacent_rooms[adj.value] = [a.value for a in occupants]
        legal_moves = [r.value for r in self.get_adjacent_rooms(agent_state.location)]
        # Public discussion: recent public_log entries from this phase
        public_discussion = [log for log in self.public_log[-10:] if "phase" in log.lower() or True]  # simplistic, assume all recent
        # Witnessed events: from memory, but memory has rolling_summary
        witnessed_events = [line for line in memory.rolling_summary.split('\n') if 'witness' in line.lower()]
        # Private messages: relevant to phase, but for now all recent
        private_messages = self.private_messages.get(agent, [])[-5:]
        # Compressed memory: bullet points
        compressed_memory = '\n'.join(f"- {line.strip()}" for line in memory.rolling_summary.split('\n') if line.strip())[:500]  # limit
        return {
            "same_room_agents": [a.value for a in same_room],
            "adjacent_rooms": adjacent_rooms,
            "legal_moves": legal_moves,
            "public_discussion": public_discussion,
            "witnessed_events": witnessed_events,
            "private_messages": private_messages,
            "compressed_memory": compressed_memory
        }