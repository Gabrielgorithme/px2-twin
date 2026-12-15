"""Play mode's live dynamics, Python reference models (TOY_PLAN section 0). Not registered in the sim DAG (no
SimModule, not in the engine). lever_model.py (TOY-LEVER-REF) lives here; trigger_model.py (TOY-TRIG-REF) is the
stable import path of code that lives in px2_twin/toy (outside the build fingerprint, so that editing a toy model
does not re-key every build cache)."""
