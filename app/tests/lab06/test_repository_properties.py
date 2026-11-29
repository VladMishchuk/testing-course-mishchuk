"""Властивості StudentRepository на справжній базі даних PostgreSQL 18."""

from datetime import date

import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

from student_portal.grades import Grade
from student_portal.people import Funding, Student
from student_portal.status import Status

pytestmark = pytest.mark.integration

PG_TEXT = st.text(
    alphabet=st.characters(blacklist_categories=("Cs",), blacklist_characters="\x00"),
    min_size=1,
    max_size=40,
)
PG_GRADES = st.lists(
    st.builds(
        Grade,
        course=PG_TEXT,
        score=st.integers(min_value=0, max_value=100),
        graded_on=st.dates(min_value=date(2000, 1, 1), max_value=date(2035, 12, 31)),
    ),
    max_size=5,
).map(lambda gs: sorted(gs, key=lambda g: g.graded_on))

STUDENTS = st.builds(
    Student,
    id=st.integers(min_value=1, max_value=2_000_000_000),
    first_name=PG_TEXT,
    last_name=PG_TEXT,
    grades=PG_GRADES,
    email=st.none() | PG_TEXT,
    funding=st.sampled_from(Funding),
    status=st.sampled_from(Status),
)

per_example = settings(
    suppress_health_check=[HealthCheck.function_scoped_fixture],
    deadline=None,
)


@per_example
@given(student=STUDENTS)
def test_student_survives_round_trip(repository, student):
    """Зворотне перетворення: get повертає студента, рівного збереженому."""
    with repository.connection.transaction(force_rollback=True):
        repository.add(student)
        assert repository.get(student.id) == student
