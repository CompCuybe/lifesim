import unittest
from sim.prompts import build_governance_prompt, build_work_prompt, build_end_of_day_prompt, SHARED_ROLE_GOALS
from sim.state import Agent, GlobalState, AgentState, Room, Task, Phase
from sim.memory import AgentMemory

class TestPrompts(unittest.TestCase):
    def setUp(self):
        self.state = GlobalState()
        self.state.phase = Phase.MORNING_GOVERNANCE
        self.state.tasks = [Task("1", Room.BRIDGE, "test task")]
        self.state.agents = [AgentState(Agent.BLUE, Room.BRIDGE, {
            "leadership_inclination": 0.2,
            "suspicion_sensitivity": 0.5,
            "reputation_sensitivity": 0.5,
            "refusal_threshold": 0.2,
            "accusation_threshold": 0.2
        })]
        self.memory = AgentMemory(Agent.BLUE)

    def test_shared_role_goals(self):
        self.assertIn("ship survival", SHARED_ROLE_GOALS)
        self.assertIn("do not invent", SHARED_ROLE_GOALS)

    def test_governance_prompt(self):
        prompt = build_governance_prompt(Agent.BLUE, self.state, self.memory)
        self.assertIn("governance_posture", prompt)
        self.assertIn("Leadership inclination: low", prompt)
        self.assertIn("Output strict JSON", prompt)

    def test_work_prompt(self):
        self.state.phase = Phase.WORK_WINDOW_1
        prompt = build_work_prompt(Agent.BLUE, self.state, self.memory)
        self.assertIn("movement", prompt)
        self.assertIn("work_action", prompt)
        self.assertIn("Adjacent rooms", prompt)

    def test_end_of_day_prompt(self):
        self.state.phase = Phase.END_OF_DAY
        prompt = build_end_of_day_prompt(Agent.BLUE, self.state, self.memory)
        self.assertIn("private_action", prompt)
        self.assertIn("send_message", prompt)

if __name__ == '__main__':
    unittest.main()