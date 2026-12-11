# llm-state-guard

State transition checks, rollback on invalid updates, and `pytest` tests for LLM-driven flows.

## Files
- `world_state.py` — state update and rollback logic
- `test_world_state.py` — unit tests (`pytest`)
- `run_eval.py` — scenario evaluation runner
- `citadel_demo.json` — sample scenario data
- `requirements.txt` — dependencies

## Run tests
```bash
python -m pip install -r requirements.txt
python -m pytest -v
```
