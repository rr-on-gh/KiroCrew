"""The crons component carries the scripts script jobs run, not only crons.json (#45634)."""

from kiro_crew.snapshot_components import COMPONENTS


def test_crons_component_carries_script_tree():
    assert "crons" in COMPONENTS["crons"].trees
