import pytest

from app.domain.model.value_objects.user_segment import UserSegment


def test_user_segment_from_value_normalizes_and_rejects_unknown_values():
    worker = UserSegment.from_value("  TRABAJADOR  ")
    intern = UserSegment.from_value("Practicante")

    assert worker is UserSegment.WORKER
    assert intern is UserSegment.INTERN
    assert worker.value == "trabajador"
    assert intern.value == "practicante"

    with pytest.raises(ValueError):
        UserSegment.from_value("externo")
