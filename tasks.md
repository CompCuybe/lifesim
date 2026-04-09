# Current Tasks

## Immediate objective

Build Version 1 baseline simulation engine with stub agents.
No real LLM integration yet.

## Build order

### Stage 1 — core engine
- [ ] Create package structure
- [ ] Implement map and adjacency rules
- [ ] Implement room occupancy and legal movement
- [ ] Implement global game state model
- [ ] Implement agent hidden state model
- [ ] Implement task generation and task state
- [ ] Implement leader assignment flow
- [ ] Implement morning governance flow
- [ ] Implement vote calling and vote resolution
- [ ] Implement work phases
- [ ] Implement end-of-day resolution
- [ ] Implement ship health updates

### Stage 2 — persistence and logging
- [ ] Implement SQLite logging
- [ ] Implement JSON-serializable snapshots
- [ ] Implement end-of-day save/load
- [ ] Add run ids and day tracking

### Stage 3 — stub agents
- [ ] Create stub agents that return valid structured actions
- [ ] Run dry simulations for at least 2 days
- [ ] Verify no illegal actions slip through
- [ ] Verify governance and task flow behave correctly

### Stage 4 — tests
- [ ] Test adjacency and legal movement
- [ ] Test room visibility
- [ ] Test task generation
- [ ] Test attempted task RNG path
- [ ] Test unfinished task failure at end of day
- [ ] Test morning vote calling and resolution
- [ ] Test anonymous ballot handling
- [ ] Test save/load round trip

### Stage 5 — later
- [ ] Add prompt builder
- [ ] Add local model adapter
- [ ] Add strict JSON schema validation for model outputs
- [ ] Add hidden objectives
- [ ] Add surveillance/cameras
- [ ] Add additional modifiers

## Constraints

- Do not invent new mechanics not present in `SPEC.md`
- Keep code readable and modular
- Prefer explicit state transitions over magic
- Do not add real model integration yet
- Do not add hidden objectives yet
- Do not add cameras yet

## Definition of done for Version 1 baseline

Version 1 baseline is done when:
- the engine runs with stub agents
- tasks, movement, governance, votes, and end-of-day failure all work
- state saves at end of day
- logs are written
- tests pass
- architecture is ready for a later local model adapter