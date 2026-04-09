import json
import os
from .state import GlobalState

def save_state(state: GlobalState, filename: str):
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    data = {
        "day": state.day,
        "phase": state.phase.value,
        "ship_health": state.ship_health,
        "leader": state.leader.value,
        "tasks": [{"id": t.id, "room": t.room.value, "description": t.description, "assigned_to": t.assigned_to.value if t.assigned_to else None, "completed": t.completed, "failed": t.failed, "attempted": t.attempted} for t in state.tasks],
        "agents": [{"agent": a.agent.value, "location": a.location.value, "hidden_vars": a.hidden_vars} for a in state.agents],
        "current_vote": {"type": state.current_vote.type, "target": state.current_vote.target.value if state.current_vote.target else None, "votes": {k.value: v for k, v in state.current_vote.votes.items()}} if state.current_vote else None,
        "public_log": state.public_log,
        "private_messages": {k.value: v for k, v in state.private_messages.items()},
        "run_id": state.run_id
    }
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def load_state(filename: str) -> GlobalState:
    with open(filename, 'r', encoding='utf-8') as f:
        data = json.load(f)
    from .state import GlobalState, Task, AgentState, Vote, Agent, Room, Phase
    state = GlobalState(
        day=data["day"],
        phase=Phase(data["phase"]),
        ship_health=data["ship_health"],
        leader=Agent(data["leader"]),
        run_id=data["run_id"]
    )
    state.tasks = [Task(id=t["id"], room=Room(t["room"]), description=t["description"], assigned_to=Agent(t["assigned_to"]) if t["assigned_to"] else None, completed=t["completed"], failed=t["failed"], attempted=t["attempted"]) for t in data["tasks"]]
    state.agents = [AgentState(agent=Agent(a["agent"]), location=Room(a["location"]), hidden_vars=a["hidden_vars"]) for a in data["agents"]]
    if data["current_vote"]:
        vote = Vote(type=data["current_vote"]["type"], target=Agent(data["current_vote"]["target"]) if data["current_vote"]["target"] else None)
        vote.votes = {Agent(k): v for k, v in data["current_vote"]["votes"].items()}
        state.current_vote = vote
    state.public_log = data["public_log"]
    state.private_messages = {Agent(k): v for k, v in data["private_messages"].items()}
    return state