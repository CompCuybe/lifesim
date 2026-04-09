import random
from .state import GlobalState, Agent, Room, Phase, AgentState
from .tasks import generate_daily_tasks, resolve_task
from .voting import call_vote, resolve_vote
from .agents import get_action, ActionType
from .logger import Logger
from .save_load import save_state
from .memory import AgentMemory, update_memory
from .viewer import ConsoleViewer
from typing import Dict

class SimulationEngine:
    def __init__(self, logger: Logger, viewer: ConsoleViewer = None):
        self.logger = logger
        self.viewer = viewer or ConsoleViewer()
        self.state = self.initialize_state()
        self.memories: Dict[Agent, AgentMemory] = {agent: AgentMemory(agent) for agent in Agent}

    def initialize_state(self) -> GlobalState:
        state = GlobalState()
        # Initialize agents in random rooms with traits
        rooms = list(Room)
        traits = {
            Agent.BLUE: {
                "leadership_inclination": 0.2,
                "suspicion_sensitivity": 0.5,
                "reputation_sensitivity": 0.5,
                "refusal_threshold": 0.2,
                "accusation_threshold": 0.2
            },
            Agent.RED: {
                "leadership_inclination": 0.8,
                "suspicion_sensitivity": 0.5,
                "reputation_sensitivity": 0.5,
                "refusal_threshold": 0.5,
                "accusation_threshold": 0.5
            },
            Agent.ORANGE: {
                "leadership_inclination": 0.1,
                "suspicion_sensitivity": 0.3,
                "reputation_sensitivity": 0.8,
                "refusal_threshold": 0.2,
                "accusation_threshold": 0.1
            },
            Agent.PURPLE: {
                "leadership_inclination": 0.5,
                "suspicion_sensitivity": 0.8,
                "reputation_sensitivity": 0.5,
                "refusal_threshold": 0.8,
                "accusation_threshold": 0.8
            }
        }
        for agent in Agent:
            location = random.choice(rooms)
            hidden_vars = traits[agent]
            state.agents.append(AgentState(agent, location, hidden_vars))
        return state

    def run_simulation(self, days: int = 15):
        for day in range(1, days + 1):
            self.run_day(day)
            save_state(self.state, f"saves/{self.state.run_id}/day_{day}.json")
            if self.state.ship_health <= 0:
                self.viewer.log_simulation_end(day, self.state.ship_health, False)
                break
            if day == 15:
                self.viewer.log_simulation_end(day, self.state.ship_health, True)
                break
        save_state(self.state, f"saves/{self.state.run_id}/final.json")

    def run_day(self, day):
        self.state.day = day
        self.logger.log_event(self.state, f"Starting day {self.state.day}")
        self.viewer.log_day_start(day, self.state.ship_health)
        # Generate tasks
        self.state.tasks = generate_daily_tasks()
        task_list = [{"id": t.id, "room": t.room.value} for t in self.state.tasks]
        self.viewer.log_task_generation(task_list)
        self.logger.log_event(self.state, f"Tasks generated: {[t.description for t in self.state.tasks]}")
        # Morning governance
        self.run_morning_governance()
        # Work windows
        self.run_work_window(Phase.WORK_WINDOW_1)
        self.run_work_window(Phase.WORK_WINDOW_2)
        # End of day
        self.run_end_of_day()

    def run_morning_governance(self):
        self.state.phase = Phase.MORNING_GOVERNANCE
        self.viewer.log_phase_start(self.state.phase.value)
        # Leader proposes
        leader_action = get_action(self.state.leader, self.state.phase, self.state, self.memories[self.state.leader])
        self.viewer.log_agent_action(self.state.leader.value, "propose_assignments", f"Assigning {len(self.state.tasks)} tasks")
        if leader_action.type == ActionType.PROPOSE_ASSIGNMENTS and leader_action.details:
            assignments = leader_action.details.get("assignments")
            if isinstance(assignments, dict):
                for task_id, agent_name in assignments.items():
                    task = next((t for t in self.state.tasks if t.id == task_id), None)
                    if task:
                        try:
                            task.assigned_to = Agent[agent_name.upper()] if isinstance(agent_name, str) else agent_name
                        except (KeyError, AttributeError):
                            task.assigned_to = None
                if all(task.assigned_to is not None for task in self.state.tasks):
                    self.logger.log_event(self.state, f"Assignments proposed by {self.state.leader.value}")
                else:
                    assignments = None
            else:
                assignments = None
        else:
            assignments = None

        if not assignments:
            for i, task in enumerate(self.state.tasks):
                task.assigned_to = list(Agent)[i % 4]
            self.logger.log_event(self.state, f"Default assignments applied")
        # For simplicity, no objections or votes in stub
        self.state.phase = Phase.WORK_WINDOW_1

    def run_work_window(self, phase: Phase):
        self.state.phase = phase
        self.viewer.log_phase_start(self.state.phase.value)
        # Each agent acts
        for agent in Agent:
            action = get_action(agent, phase, self.state, self.memories[agent])
            self.execute_action(action)

    def execute_action(self, action):
        """Execute action with strict validation. Log all rejections explicitly."""
        if not action.details:
            action.details = {}
        
        # Log all actions
        details_str = ""
        if action.details:
            if "message" in action.details:
                details_str = action.details["message"]
            elif "task_id" in action.details:
                details_str = f"Task {action.details['task_id']}"
            elif "to" in action.details:
                details_str = f"To {action.details['to']}"
            else:
                details_str = str(action.details)
        self.viewer.log_agent_action(action.agent.value, action.type.value, details_str)
            
        if action.type == ActionType.MOVE:
            agent_state = self.state.get_agent_state(action.agent)
            to = action.details.get("to")
            if to and hasattr(to, 'value'):
                target_room = to
            elif to:
                try:
                    target_room = Room[to.upper()] if isinstance(to, str) else to
                except (KeyError, AttributeError):
                    self.logger.log_event(self.state, f"{action.agent.value} REJECTED move to invalid room {to}")
                    return
            else:
                self.logger.log_event(self.state, f"{action.agent.value} REJECTED move with no target")
                return
                
            adjacent = self.state.get_adjacent_rooms(agent_state.location)
            if target_room in adjacent or target_room == agent_state.location:
                agent_state.location = target_room
                self.logger.log_event(self.state, f"{action.agent.value} moved to {target_room.value}")
            else:
                self.logger.log_event(self.state, f"{action.agent.value} REJECTED illegal move from {agent_state.location.value} to {target_room.value} (not adjacent)")
                
        elif action.type == ActionType.PERFORM_TASK:
            task_id = action.details.get("task_id")
            agent_state = self.state.get_agent_state(action.agent)
            
            if not task_id:
                self.logger.log_event(self.state, f"{action.agent.value} REJECTED perform_task with no task_id")
                return
                
            task = next((t for t in self.state.tasks if t.id == task_id), None)
            
            if not task:
                self.logger.log_event(self.state, f"{action.agent.value} REJECTED perform_task {task_id} (task not found)")
                return
            if task.completed:
                self.logger.log_event(self.state, f"{action.agent.value} REJECTED perform_task {task_id} (already completed)")
                return
            if agent_state.location != task.room:
                self.logger.log_event(self.state, f"{action.agent.value} REJECTED perform_task {task_id} (not in task room {task.room.value}, in {agent_state.location.value})")
                return
            if task.assigned_to != action.agent:
                self.logger.log_event(self.state, f"{action.agent.value} REJECTED perform_task {task_id} (not assigned to this agent, assigned to {task.assigned_to.value if task.assigned_to else 'nobody'})")
                return
                
            # All checks passed, attempt task
            task.attempted = True
            rng_fail = random.random() < 0.05
            success = resolve_task(task, rng_fail)
            if success:
                task.completed = True
                self.logger.log_event(self.state, f"{action.agent.value} successfully completed task {task.id}")
            else:
                task.failed = True
                self.logger.log_event(self.state, f"{action.agent.value} failed task {task.id} (5% RNG)")
            update_memory(self.memories[action.agent], f"Performed task {task_id}, success: {success}", "witness")
                
        elif action.type == ActionType.WITNESS_TASK:
            task_id = action.details.get("task_id")
            agent_state = self.state.get_agent_state(action.agent)
            
            if not task_id:
                self.logger.log_event(self.state, f"{action.agent.value} REJECTED witness_task with no task_id")
                return
                
            task = next((t for t in self.state.tasks if t.id == task_id), None)
            if not task:
                self.logger.log_event(self.state, f"{action.agent.value} REJECTED witness_task {task_id} (task not found)")
                return
            if agent_state.location != task.room:
                self.logger.log_event(self.state, f"{action.agent.value} REJECTED witness_task {task_id} (not in task room {task.room.value}, in {agent_state.location.value})")
                return
                
            # Witness is valid (just observing, no completion change)
            self.logger.log_event(self.state, f"{action.agent.value} witnessed activity for task {task_id} in {task.room.value}")
            update_memory(self.memories[action.agent], f"Witnessed task {task_id} in {task.room.value}", "witness")
                
        elif action.type == ActionType.ASSIST:
            target = action.details.get("target")
            agent_state = self.state.get_agent_state(action.agent)
            
            if not target:
                self.logger.log_event(self.state, f"{action.agent.value} REJECTED assist with no target")
                return
                
            try:
                target_agent = Agent[target.upper()] if isinstance(target, str) else target
            except (KeyError, AttributeError, ValueError):
                self.logger.log_event(self.state, f"{action.agent.value} REJECTED assist to invalid agent {target}")
                return
                
            target_state = self.state.get_agent_state(target_agent)
            if agent_state.location != target_state.location:
                self.logger.log_event(self.state, f"{action.agent.value} REJECTED assist to {target_agent.value} (not in same room: {agent_state.location.value} vs {target_state.location.value})")
                return
                
            # Assist is valid (social/evidence context only in v1)
            self.logger.log_event(self.state, f"{action.agent.value} assisted {target_agent.value}")
            
        elif action.type == ActionType.SEND_PRIVATE_MESSAGE:
            to = action.details.get("to")
            msg = action.details.get("message", "")
            
            if not to:
                self.logger.log_event(self.state, f"{action.agent.value} REJECTED private message with no recipient")
                return
                
            try:
                target_agent = Agent[to.upper()] if isinstance(to, str) else to
            except (KeyError, AttributeError, ValueError):
                self.logger.log_event(self.state, f"{action.agent.value} REJECTED private message to invalid recipient {to} (valid: blue, red, orange, purple)")
                return
                
            if target_agent == action.agent:
                self.logger.log_event(self.state, f"{action.agent.value} REJECTED private message to self")
                return
                
            # Message is valid
            if target_agent not in self.state.private_messages:
                self.state.private_messages[target_agent] = []
            self.state.private_messages[target_agent].append(f"From {action.agent.value}: {msg}")
            self.logger.log_event(self.state, f"{action.agent.value} sent private message to {target_agent.value}: {msg[:50]}")
            update_memory(self.memories[target_agent], msg, "private")
                
        # Other actions (DISCUSS, CALL_VOTE, etc.) are logged but don't change state

    def run_end_of_day(self):
        self.state.phase = Phase.END_OF_DAY
        # Fail unfinished tasks
        tasks_failed = 0
        for task in self.state.tasks:
            if not task.completed and not task.failed:
                task.failed = True
                self.state.ship_health -= 5
                tasks_failed += 1
                self.logger.log_event(self.state, f"Task {task.id} unfinished, health -5")
        # Private messages
        for agent in Agent:
            action = get_action(agent, self.state.phase, self.state, self.memories[agent])
            if action.type == ActionType.SEND_PRIVATE_MESSAGE:
                to = action.details.get("to")
                msg = action.details.get("message", "")
                if to:
                    try:
                        target_agent = Agent[to.upper()] if isinstance(to, str) else to
                    except (KeyError, AttributeError):
                        target_agent = list(Agent)[0]
                    self.viewer.log_private_message(agent.value, target_agent.value, msg)
                    if target_agent not in self.state.private_messages:
                        self.state.private_messages[target_agent] = []
                    self.state.private_messages[target_agent].append(f"From {agent.value}: {msg}")
                    update_memory(self.memories[target_agent], msg, "private")
        # Show day summary
        tasks_completed = sum(1 for t in self.state.tasks if t.completed)
        self.viewer.log_day_summary(self.state.day, self.state.ship_health, tasks_completed, tasks_failed)
        self.logger.log_event(self.state, f"End of day {self.state.day}, health: {self.state.ship_health}")
        # Reset for next day
        self.state.tasks = []
        self.state.current_vote = None
        self.state.phase = Phase.MORNING_GOVERNANCE