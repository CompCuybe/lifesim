from .state import Agent, GlobalState, Phase
from .memory import AgentMemory

SHARED_ROLE_GOALS = """
You are one crew member on a spaceship. Your goal is ship survival to Day 15, avoid ejection, maintain/improve trust/competence when useful.
Only know direct observations, memory, public info, and private messages to self.
Do not invent facts, do not assume hidden information, do not invent rooms/tasks/agents/messages/observations/motives/movement.
Do not assume another agent moved unless observed or known from memory as last known location.
Do not invent witness evidence.
Act from local perspective only, prefer practical decisions, do not create unnecessary conflict without concrete reason.
Your goal is to make a decision, not to narrate.

CRITICAL: Four crew members only - Blue, Red, Orange, Purple. No other roles, ranks, or agents exist.
CRITICAL: Unfinished tasks fail at end of day and cost 5 ship health each. Completed tasks cost 0.
CRITICAL: Ship survives only to Day 15 if health stays above 0. Your priority is completing assigned tasks or helping others complete theirs.
"""

def map_trait_to_label(value: float) -> str:
    if value <= 0.3:
        return "low"
    elif value <= 0.7:
        return "moderate"
    else:
        return "high"

def build_governance_prompt(agent: Agent, state: GlobalState, memory: AgentMemory) -> str:
    visible = state.get_visible_state(agent, memory)
    agent_state = state.get_agent_state(agent)
    traits = agent_state.hidden_vars
    assigned_tasks = [t for t in state.tasks if t.assigned_to == agent]

    prompt = f"""
{SHARED_ROLE_GOALS}

Behavioral priors:
- Leadership inclination: {map_trait_to_label(traits['leadership_inclination'])}
- Suspicion sensitivity: {map_trait_to_label(traits['suspicion_sensitivity'])}
- Reputation sensitivity: {map_trait_to_label(traits['reputation_sensitivity'])}
- Refusal threshold: {map_trait_to_label(traits['refusal_threshold'])}
- Accusation threshold: {map_trait_to_label(traits['accusation_threshold'])}

Current state:
- Day: {state.day}
- Phase: morning_governance
- Ship health: {state.ship_health}
- Your location: {agent_state.location.value}
- Same-room agents: {', '.join(visible['same_room_agents']) if visible['same_room_agents'] else 'none'}
- Adjacent rooms: {visible['adjacent_rooms']}
- Tasks today (3 tasks, each unfinished costs -5 health): {[f"{t.id} in {t.room.value}" for t in state.tasks]}
- Your assigned tasks: {[f"{t.id} in {t.room.value}" for t in assigned_tasks] if assigned_tasks else 'none yet'}
- Recent discussion: {visible['public_discussion'][-1:] if visible['public_discussion'] else 'none'}
- Your memory: {visible['compressed_memory']}

Any crew member may propose assignments (typically whoever speaks first).
Public speech is heard by same-room and adjacent-room agents.

Output strict JSON:
{{
  "governance_posture": "accept | refuse | request_reassignment | call_leader_vote | call_ejection_vote | raise_concern",
  "vote_target": null or agent name (blue/red/orange/purple),
  "public_message": "short message <=30 words (heard by all in range)",
  "reason_brief": "brief reason <=25 words"
}}
"""
    return prompt

def build_work_prompt(agent: Agent, state: GlobalState, memory: AgentMemory) -> str:
    visible = state.get_visible_state(agent, memory)
    agent_state = state.get_agent_state(agent)
    traits = agent_state.hidden_vars
    assigned_tasks = [t for t in state.tasks if t.assigned_to == agent and not t.completed]
    completed_tasks = [t for t in state.tasks if t.completed]
    
    # Determine if this is window 1 or 2
    is_window_1 = state.phase == Phase.WORK_WINDOW_1

    prompt = f"""
{SHARED_ROLE_GOALS}

Behavioral priors:
- Leadership inclination: {map_trait_to_label(traits['leadership_inclination'])}
- Suspicion sensitivity: {map_trait_to_label(traits['suspicion_sensitivity'])}
- Reputation sensitivity: {map_trait_to_label(traits['reputation_sensitivity'])}
- Refusal threshold: {map_trait_to_label(traits['refusal_threshold'])}
- Accusation threshold: {map_trait_to_label(traits['accusation_threshold'])}

Current state:
- Day: {state.day}
- Phase: work_window_{'1 (early - prioritize movement to tasks)' if is_window_1 else '2 (final - perform assigned tasks)'}
- Ship health: {state.ship_health} (each unfinished task costs -5 health)
- Your location: {agent_state.location.value}
- Adjacent rooms you can move to: {visible['legal_moves']}
- Same-room agents: {', '.join(visible['same_room_agents']) if visible['same_room_agents'] else 'none'}
- Your assigned tasks (MUST complete today): {[f"{t.id} in {t.room.value}" for t in assigned_tasks] if assigned_tasks else 'none'}

TWO-WINDOW STRATEGY (mandatory):
- Window 1: Move towards your assigned task rooms. Get close to where work happens.
- Window 2: Perform tasks if you are in the task room. Stay focused on completing assigned work.

CRITICAL RULES:
1. To perform: you MUST be in that exact task room
2. To move: only to adjacent rooms
3. Window 1: Prioritize movement. Only perform if already in task room by coincidence.
4. Window 2: Prioritize performing. Only move if you're still not in task room (navigation failed).

Output strict JSON:
{{
  "movement": "stay | move:<adjacentroom>",
  "work_action": "perform | witness | assist | idle",
  "work_target": null or task_id,
  "public_message": "<=25 words",
  "reason_brief": "<=20 words"
}}
"""
    return prompt

def build_end_of_day_prompt(agent: Agent, state: GlobalState, memory: AgentMemory) -> str:
    visible = state.get_visible_state(agent, memory)
    agent_state = state.get_agent_state(agent)
    traits = agent_state.hidden_vars

    prompt = f"""
{SHARED_ROLE_GOALS}

Behavioral priors:
- Leadership inclination: {map_trait_to_label(traits['leadership_inclination'])}
- Suspicion sensitivity: {map_trait_to_label(traits['suspicion_sensitivity'])}
- Reputation sensitivity: {map_trait_to_label(traits['reputation_sensitivity'])}
- Refusal threshold: {map_trait_to_label(traits['refusal_threshold'])}
- Accusation threshold: {map_trait_to_label(traits['accusation_threshold'])}

Current state:
- Day: {state.day}
- Phase: end_of_day
- Ship health: {state.ship_health}
- Your location: {agent_state.location.value}
- Memory: {visible['compressed_memory']}

PRIVATE MESSAGE RULES:
- Exactly one private message, one-to-one only
- Valid recipients: Blue, Red, Orange, Purple (the four crew members)
- Do NOT invent other roles or names (no Commander, Captain, Engineer, etc.)
- Invalid recipient => must set private_action to no_message

Output strict JSON:
{{
  "private_action": "send_message | no_message",
  "private_message_to": null if no_message, OR one of: blue, red, orange, purple,
  "private_message": "message <=35 words (empty string if no_message)",
  "reason_brief": "brief reason"
}}
"""
    return prompt

def build_agent_prompt(agent: Agent, state: GlobalState, memory: AgentMemory) -> str:
    if state.phase == Phase.MORNING_GOVERNANCE:
        return build_governance_prompt(agent, state, memory)
    elif state.phase in [Phase.WORK_WINDOW_1, Phase.WORK_WINDOW_2]:
        return build_work_prompt(agent, state, memory)
    elif state.phase == Phase.END_OF_DAY:
        return build_end_of_day_prompt(agent, state, memory)
    else:
        # Fallback, but shouldn't happen
        return build_work_prompt(agent, state, memory)