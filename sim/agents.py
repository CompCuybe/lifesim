from dataclasses import dataclass
from typing import Optional, List
from .state import Agent, Room, Task, Phase
from enum import Enum
import requests
import json
from .prompts import build_agent_prompt
from .memory import AgentMemory

def map_trait_to_label(value: float) -> str:
    if value <= 0.3:
        return "low"
    elif value <= 0.7:
        return "moderate"
    else:
        return "high"

def extract_task_id(work_target: str) -> str:
    """Extract task ID from work_target which might be 'task_1' or 'task_1 in room'."""
    if not work_target:
        return None
    # Split on " in " and take the first part
    if " in " in str(work_target):
        return work_target.split(" in ")[0].strip()
    return str(work_target).strip()

class ActionType(Enum):
    PROPOSE_ASSIGNMENTS = "propose_assignments"
    DISCUSS = "discuss"
    CALL_VOTE = "call_vote"
    VOTE = "vote"
    FORMALIZE_ASSIGNMENTS = "formalize_assignments"
    MOVE = "move"
    PERFORM_TASK = "perform_task"
    WITNESS_TASK = "witness_task"
    ASSIST = "assist"
    IDLE = "idle"
    SEND_PRIVATE_MESSAGE = "send_private_message"

@dataclass
class Action:
    type: ActionType
    agent: Agent
    details: dict = None

def call_ollama(prompt: str, model: str = "qwen2.5:7b-instruct") -> str:
    try:
        response = requests.post("http://localhost:11434/api/generate", json={
            "model": model,
            "prompt": prompt,
            "stream": False
        })
        if response.status_code == 200:
            return response.json()["response"]
        else:
            raise Exception(f"Ollama error: {response.status_code}")
    except Exception as e:
        print(f"Error calling Ollama: {e}")
        return None

def get_llm_action(agent: Agent, phase: Phase, state, memory: AgentMemory) -> Action:
    from .prompts import build_agent_prompt
    prompt = build_agent_prompt(agent, state, memory)
    response = call_ollama(prompt)
    print(f"Raw LLM output for {agent.value} in {phase.value}: {response}")  # Log raw output
    if response:
        try:
            # Try to extract JSON
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
                data = json.loads(json_str)
                if not isinstance(data, dict):
                    raise ValueError("Not a dict")
                # Parse based on phase
                if phase == Phase.MORNING_GOVERNANCE:
                    posture = data.get("governance_posture", "accept")
                    vote_target = data.get("vote_target")
                    public_message = (data.get("public_message") or "")[:30]
                    reason = (data.get("reason_brief") or "")[:25]
                    if posture == "call_leader_vote":
                        return Action(ActionType.CALL_VOTE, agent, {"type": "leadership", "target": vote_target})
                    elif posture == "call_ejection_vote":
                        return Action(ActionType.CALL_VOTE, agent, {"type": "ejection", "target": vote_target})
                    elif posture == "raise_concern":
                        return Action(ActionType.DISCUSS, agent, {"message": public_message})
                    else:
                        return Action(ActionType.DISCUSS, agent, {"message": public_message})
                elif phase in [Phase.WORK_WINDOW_1, Phase.WORK_WINDOW_2]:
                    movement = data.get("movement", "stay")
                    work_action = data.get("work_action", "idle")
                    work_target = data.get("work_target")
                    public_message = (data.get("public_message") or "")[:25]
                    reason = (data.get("reason_brief") or "")[:20]
                    
                    # Prioritize movement over work action in this turn
                    # Agent can move OR perform, not both in one turn
                    if movement and movement != "stay" and movement.startswith("move:"):
                        room = movement.split(":", 1)[1]
                        return Action(ActionType.MOVE, agent, {"to": room})
                    # If no movement (stay), then process work action
                    elif work_action == "perform":
                        task_id = extract_task_id(work_target)
                        return Action(ActionType.PERFORM_TASK, agent, {"task_id": task_id})
                    elif work_action == "witness":
                        task_id = extract_task_id(work_target)
                        return Action(ActionType.WITNESS_TASK, agent, {"task_id": task_id})
                    elif work_action == "assist":
                        return Action(ActionType.ASSIST, agent, {"target": work_target})
                    else:
                        return Action(ActionType.IDLE, agent)
                elif phase == Phase.END_OF_DAY:
                    private_action = data.get("private_action", "no_message")
                    if private_action == "send_message":
                        to = data.get("private_message_to")
                        msg = (data.get("private_message") or "")[:35]
                        return Action(ActionType.SEND_PRIVATE_MESSAGE, agent, {"to": to, "message": msg})
                    else:
                        return Action(ActionType.IDLE, agent)
            else:
                raise ValueError("No JSON found")
        except (json.JSONDecodeError, KeyError, ValueError, IndexError) as e:
            print(f"Invalid LLM response for {agent.value}: {response[:100]}, error: {e}")
    # Fallback per phase
    return get_fallback_action(agent, phase, state, memory)

def get_fallback_action(agent: Agent, phase: Phase, state, memory: AgentMemory) -> Action:
    if phase == Phase.MORNING_GOVERNANCE:
        return Action(ActionType.DISCUSS, agent, {"message": "Accept assignments."})
    elif phase in [Phase.WORK_WINDOW_1, Phase.WORK_WINDOW_2]:
        return Action(ActionType.IDLE, agent)
    elif phase == Phase.END_OF_DAY:
        return Action(ActionType.IDLE, agent)
    return Action(ActionType.IDLE, agent)

def get_stub_action(agent: Agent, phase: Phase, state, memory) -> Action:
    # Original stub logic
    if phase == Phase.MORNING_GOVERNANCE:
        if agent == state.leader:
            assignments = {}
            for i, task in enumerate(state.tasks):
                assignments[task.id] = list(Agent)[i % 4]
            return Action(ActionType.PROPOSE_ASSIGNMENTS, agent, {"assignments": assignments})
        else:
            return Action(ActionType.DISCUSS, agent, {"message": f"Agent {agent.value} agrees."})
    elif phase == Phase.MOVEMENT_COMMUNICATION:
        assigned_tasks = [t for t in state.tasks if t.assigned_to == agent and not t.completed]
        if assigned_tasks:
            task = assigned_tasks[0]
            agent_state = state.get_agent_state(agent)
            if agent_state.location != task.room:
                return Action(ActionType.MOVE, agent, {"to": task.room})
            else:
                # Already in room, send message to visible agent
                visible = state.get_visible_agents(agent)
                if visible:
                    target = visible[0]
                    return Action(ActionType.SEND_PRIVATE_MESSAGE, agent, {"to": target, "message": "Ready for task."})
                else:
                    return Action(ActionType.IDLE, agent)
        else:
            return Action(ActionType.IDLE, agent)
    elif phase in [Phase.WORK_WINDOW_1, Phase.WORK_WINDOW_2]:
        assigned_tasks = [t for t in state.tasks if t.assigned_to == agent and not t.completed]
        if assigned_tasks:
            task = assigned_tasks[0]
            agent_state = state.get_agent_state(agent)
            if agent_state.location == task.room:
                return Action(ActionType.PERFORM_TASK, agent, {"task_id": task.id})
            else:
                # Move to task room
                return Action(ActionType.MOVE, agent, {"to": task.room})
        else:
            # No assigned task, move randomly
            adj = state.get_adjacent_rooms(state.get_agent_state(agent).location)
            new_room = adj[0] if adj else state.get_agent_state(agent).location
            return Action(ActionType.MOVE, agent, {"to": new_room})
    elif phase == Phase.END_OF_DAY:
        target = list(Agent)
        target.remove(agent)
        target = target[0]
        return Action(ActionType.SEND_PRIVATE_MESSAGE, agent, {"to": target, "message": "Good day."})
    return Action(ActionType.IDLE, agent)

# Use LLM for all actions
def get_action(agent: Agent, phase: Phase, state, memory: AgentMemory) -> Action:
    return get_llm_action(agent, phase, state, memory)