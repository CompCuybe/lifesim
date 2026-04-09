import unittest
from sim.agents import get_llm_action, get_fallback_action, map_trait_to_label
from sim.state import Agent, Phase, GlobalState, AgentState, Room
from sim.memory import AgentMemory

class TestAgents(unittest.TestCase):
    def setUp(self):
        self.state = GlobalState()
        self.state.phase = Phase.MORNING_GOVERNANCE
        self.memory = AgentMemory(Agent.BLUE)

    def test_map_trait_to_label(self):
        self.assertEqual(map_trait_to_label(0.2), "low")
        self.assertEqual(map_trait_to_label(0.5), "moderate")
        self.assertEqual(map_trait_to_label(0.8), "high")

    def test_fallback_actions(self):
        # Governance fallback
        action = get_fallback_action(Agent.BLUE, Phase.MORNING_GOVERNANCE, self.state, self.memory)
        self.assertEqual(action.type.value, "discuss")
        # Work fallback
        action = get_fallback_action(Agent.BLUE, Phase.WORK_WINDOW_1, self.state, self.memory)
        self.assertEqual(action.type.value, "idle")
        # End of day fallback
        action = get_fallback_action(Agent.BLUE, Phase.END_OF_DAY, self.state, self.memory)
        self.assertEqual(action.type.value, "idle")

    # Note: get_llm_action requires Ollama, so not tested here; assume fallbacks work

if __name__ == '__main__':
    unittest.main()