import pytest

from app.domain.model.aggregates.user import User
from app.domain.model.value_objects.email_address import EmailAddress
from app.domain.model.value_objects.person_name import PersonName
from app.domain.model.value_objects.user_segment import UserSegment


def build_user():
    return User(
        user_id=1,
        name=PersonName("Ana Garcia"),
        email=EmailAddress("ana@example.com"),
        password_hash="hash",
        segment=UserSegment.WORKER,
    )


def test_user_education_lifecycle_and_validation():
    user = build_user()

    user.add_education(
        {
            "degree": "Ingenier?a de Sistemas",
            "institution": "UPC",
            "start_year": 2020,
            "end_year": 2024,
        }
    )
    education_id = user.education[0]["id"]
    assert user.education[0]["degree"] == "Ingenier?a de Sistemas"

    user.update_education(
        education_id,
        {"degree": "Ingenier?a de Software", "institution": "UPC"},
    )
    assert user.education[0]["degree"] == "Ingenier?a de Software"
    assert user.education[0]["id"] == education_id

    user.remove_education(education_id)
    assert user.education == []

    with pytest.raises(ValueError):
        user.add_education({"start_year": 2020, "end_year": 2024})

    with pytest.raises(ValueError):
        user.add_education(
            {"degree": "Sistemas", "start_year": 2024, "end_year": 2020}
        )

    with pytest.raises(ValueError):
        user.remove_education("missing-id")
