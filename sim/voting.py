from .state import Vote, Agent, GlobalState

def call_vote(state: GlobalState, vote_type: str, target: Agent = None) -> Vote:
    vote = Vote(type=vote_type, target=target)
    state.current_vote = vote
    return vote

def cast_vote(vote: Vote, agent: Agent, yes: bool):
    vote.votes[agent] = yes

def resolve_vote(vote: Vote, active_agents: list[Agent]) -> tuple[bool, int, int]:
    yes_votes = sum(1 for v in vote.votes.values() if v)
    no_votes = len(vote.votes) - yes_votes
    total_active = len(active_agents)
    # Simple majority
    if yes_votes > total_active / 2:
        return True, yes_votes, no_votes
    return False, yes_votes, no_votes