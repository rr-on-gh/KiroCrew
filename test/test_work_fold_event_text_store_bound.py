"""The work fold keeps an event line up to the store's 500 characters, not 200."""

from kiro_crew.crew_log import projection_work


def test_event_text_limit_is_not_cut_at_text_limit() -> None:
    assert projection_work.WORK_EVENT_TEXT_LIMIT > projection_work.TEXT_LIMIT
    src = open(projection_work.__file__, encoding="utf-8").read()
    assert '_as_str(data.get("event"))' not in src
