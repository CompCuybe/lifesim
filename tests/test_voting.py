import unittest
from sim.voting import call_vote, cast_vote, resolve_vote
from sim.state import Vote, Agent

class TestVoting(unittest.TestCase):
    def test_resolve_vote(self):
        vote = Vote("leadership", Agent.BLUE)
        active = list(Agent)
        cast_vote(vote, Agent.RED, True)
        cast_vote(vote, Agent.ORANGE, True)
        cast_vote(vote, Agent.PURPLE, False)
        passed, yes, no = resolve_vote(vote, active)
        self.assertFalse(passed)  # 2 yes out of 4 is not majority
        self.assertEqual(yes, 2)
        self.assertEqual(no, 1)

if __name__ == '__main__':
    unittest.main()