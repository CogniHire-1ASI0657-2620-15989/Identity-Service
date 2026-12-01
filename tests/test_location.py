import pytest

from app.domain.model.value_objects.location import Location


def test_location_strips_values_and_rejects_blank_fields():
    location = Location(city="  Lima ", country="  Per? ")

    assert location.city == "Lima"
    assert location.country == "Per?"
    assert str(location) == "Lima, Per?"

    with pytest.raises(ValueError):
        Location(city="   ", country="Per?")

    with pytest.raises(ValueError):
        Location(city="Lima", country="   ")
