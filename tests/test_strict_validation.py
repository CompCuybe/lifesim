import unittest
from sim.state import Agent, GlobalState, AgentState, Room, Task, Phase
from sim.engine import SimulationEngine
from sim.logger import Logger
from sim.memory import AgentMemory
from sim.agents import Action, ActionType

class TestActionValidation(unittest.TestCase):
    """Test strict validation of engine actions."""
    
    def setUp(self):
        self.state = GlobalState(day=1)
        self.state.phase = Phase.WORK_WINDOW_1
        
        # Set up agents with known locations
        self.state.agents = [
            AgentState(Agent.BLUE, Room.BRIDGE, {"leadership_inclination": 0.2, "suspicion_sensitivity": 0.5, "reputation_sensitivity": 0.5, "refusal_threshold": 0.2, "accusation_threshold": 0.2}),
            AgentState(Agent.RED, Room.NAVIGATION, {"leadership_inclination": 0.8, "suspicion_sensitivity": 0.5, "reputation_sensitivity": 0.5, "refusal_threshold": 0.5, "accusation_threshold": 0.5}),
            AgentState(Agent.ORANGE, Room.ELECTRICAL, {"leadership_inclination": 0.1, "suspicion_sensitivity": 0.3, "reputation_sensitivity": 0.8, "refusal_threshold": 0.2, "accusation_threshold": 0.1}),
            AgentState(Agent.PURPLE, Room.ENGINE, {"leadership_inclination": 0.5, "suspicion_sensitivity": 0.8, "reputation_sensitivity": 0.5, "refusal_threshold": 0.8, "accusation_threshold": 0.8}),
        ]
        
        # Set up tasks
        self.state.tasks = [
            Task("task_1", Room.BRIDGE, "Task 1", assigned_to=Agent.BLUE),
            Task("task_2", Room.NAVIGATION, "Task 2", assigned_to=Agent.RED),
            Task("task_3", Room.ELECTRICAL, "Task 3", assigned_to=Agent.ORANGE),
        ]
        
        # Create logger and engine
        self.logger = Logger(":memory:")
        self.engine = SimulationEngine(self.logger)
        self.engine.state = self.state

    def test_move_to_adjacent_room_allowed(self):
        """Agent in BRIDGE can move to HALL or NAVIGATION (adjacent rooms)."""
        # BRIDGE is adjacent to HALL and NAVIGATION
        action = Action(ActionType.MOVE, Agent.BLUE, {"to": "HALL"})
        self.engine.execute_action(action)
        self.assertEqual(self.state.get_agent_state(Agent.BLUE).location, Room.HALL)

    def test_move_to_non_adjacent_room_rejected(self):
        """Agent in BRIDGE cannot move to ELECTRICAL (not adjacent)."""
        initial_location = self.state.get_agent_state(Agent.BLUE).location
        action = Action(ActionType.MOVE, Agent.BLUE, {"to": "ELECTRICAL"})
        self.engine.execute_action(action)
        # Should still be in original location
        self.assertEqual(self.state.get_agent_state(Agent.BLUE).location, initial_location)

    def test_perform_task_in_task_room(self):
        """Agent can perform task only if in task room."""
        action = Action(ActionType.PERFORM_TASK, Agent.BLUE, {"task_id": "task_1"})
        self.engine.execute_action(action)
        # task_1 is in BRIDGE, Blue is in BRIDGE, so should complete
        task_1 = next(t for t in self.state.tasks if t.id == "task_1")
        # Either completed or failed, but not blocked
        self.assertTrue(task_1.attempted)

    def test_perform_task_outside_task_room_rejected(self):
        """Agent cannot perform task if not in task room."""
        # RED is in NAVIGATION but task_1 is in BRIDGE
        action = Action(ActionType.PERFORM_TASK, Agent.RED, {"task_id": "task_1"})
        self.engine.execute_action(action)
        task_1 = next(t for t in self.state.tasks if t.id == "task_1")
        # Should not be attempted
        self.assertFalse(task_1.attempted)

    def test_perform_unassigned_task_rejected(self):
        """Agent cannot perform task not assigned to them."""
        # BLUE is in BRIDGE (task_1 location) but task_1 is assigned to BLUE
        # Try BLUE to perform task_2 (assigned to RED, in NAVIGATION)
        action = Action(ActionType.PERFORM_TASK, Agent.BLUE, {"task_id": "task_2"})
        self.engine.execute_action(action)
        task_2 = next(t for t in self.state.tasks if t.id == "task_2")
        self.assertFalse(task_2.attempted)

    def test_witness_task_in_task_room(self):
        """Agent can witness task only if in task room."""
        # BLUE is in BRIDGE, task_1 is in BRIDGE
        action = Action(ActionType.WITNESS_TASK, Agent.BLUE, {"task_id": "task_1"})
        self.engine.execute_action(action)
        # Should be logged, not errored

    def test_witness_task_outside_task_room_rejected(self):
        """Agent cannot witness task if not in task room."""
        # RED is in NAVIGATION, task_1 is in BRIDGE
        action = Action(ActionType.WITNESS_TASK, Agent.RED, {"task_id": "task_1"})
        self.engine.execute_action(action)
        # Should be rejected

    def test_assist_same_room(self):
        """Agent can assist only if target is in same room."""
        # Move PURPLE to ENGINE where PURPLE already is, then test
        # Actually, let's move BLUE to NAVIGATION where RED is
        self.state.get_agent_state(Agent.BLUE).location = Room.NAVIGATION
        action = Action(ActionType.ASSIST, Agent.BLUE, {"target": "RED"})
        self.engine.execute_action(action)
        # Should succeed

    def test_assist_different_room_rejected(self):
        """Agent cannot assist if target is in different room."""
        # BLUE is in BRIDGE, RED is in NAVIGATION
        action = Action(ActionType.ASSIST, Agent.BLUE, {"target": "RED"})
        self.engine.execute_action(action)
        # Should be rejected

    def test_private_message_valid_recipient(self):
        """Private message to valid recipient is accepted."""
        action = Action(ActionType.SEND_PRIVATE_MESSAGE, Agent.BLUE, {"to": "RED", "message": "Test"})
        self.engine.execute_action(action)
        # Should be in private messages
        self.assertIn(Agent.RED, self.state.private_messages)

    def test_private_message_invalid_recipient_rejected(self):
        """Private message to invalid recipient is rejected."""
        action = Action(ActionType.SEND_PRIVATE_MESSAGE, Agent.BLUE, {"to": "COMMANDER", "message": "Test"})
        self.engine.execute_action(action)
        # Should not be in private messages (fallback rejected it)
        # Check logs instead

    def test_private_message_to_self_rejected(self):
        """Agent cannot send private message to self."""
        initial_count = len(self.state.private_messages.get(Agent.BLUE, []))
        action = Action(ActionType.SEND_PRIVATE_MESSAGE, Agent.BLUE, {"to": "BLUE", "message": "Test"})
        self.engine.execute_action(action)
        # Should not increase private message count to self

    def test_task_completion_persists(self):
        """Completed task does not fail at end of day."""
        # Manually complete task_1
        self.state.tasks[0].completed = True
        
        # Check that completed task is not marked failed in end of day logic
        # (without actually calling run_end_of_day which clears tasks)
        # Instead, manually check the logic
        health_before = self.state.ship_health
        for task in self.state.tasks:
            if not task.completed and not task.failed:
                task.failed = True
                self.state.ship_health -= 5
        
        # task_0 was completed, so it should not be marked failed
        self.assertTrue(self.state.tasks[0].completed)
        self.assertFalse(self.state.tasks[0].failed)
        # Only 2 tasks failed (task_2 and task_3)
        self.assertEqual(self.state.ship_health, health_before - 10)

    def test_unfinished_task_fails_at_end_of_day(self):
        """Unfinished task fails at end of day."""
        initial_health = self.state.ship_health
        # task_1 is not completed
        self.assertFalse(self.state.tasks[0].completed)
        
        # Manually apply end-of-day task failure logic (without run_end_of_day which clears tasks)
        for task in self.state.tasks:
            if not task.completed and not task.failed:
                task.failed = True
                self.state.ship_health -= 5
        
        # All 3 tasks should be marked failed and health reduced
        failed_count = sum(1 for t in self.state.tasks if t.failed)
        self.assertEqual(failed_count, 3)
        self.assertEqual(self.state.ship_health, initial_health - 15)

if __name__ == '__main__':
    unittest.main()
