"""Тестування на основі властивостей для Р-21 (retake_date) та Р-17 (scholarship)."""

from datetime import date, timedelta
from statistics import fmean

import pytest
from hypothesis import assume, example, given
from hypothesis import strategies as st

from student_portal.grades import Grade
from student_portal.people import Funding, Student
from student_portal.retake import NoRetakeDateError, retake_date
from student_portal.scholarship import Scholarship, scholarship

BOUNDED_DATES = st.dates(min_value=date(2020, 1, 1), max_value=date(2030, 12, 31))
BOUNDED_HOLIDAYS = st.frozensets(
    st.dates(min_value=date(2020, 1, 1), max_value=date(2031, 12, 31)),
    max_size=20,
)
SCORES = st.integers(min_value=0, max_value=100)
SCHOLARSHIP_ORDER = {
    Scholarship.NONE: 0,
    Scholarship.REGULAR: 1,
    Scholarship.INCREASED: 2,
}


@st.composite
def high_average_with_fx(draw: st.DrawFn) -> list[int]:
    """Стратегія за класом еквівалентності ТВ-DT-07: середній бал >= 90 та є Fx."""
    fx = draw(st.integers(min_value=0, max_value=59))
    high_grades = draw(
        st.lists(st.integers(min_value=90, max_value=100), min_size=1, max_size=10)
    )
    scores = [fx, *high_grades]
    assume(fmean(scores) >= 90)
    return scores


# --- Р-21: retake_date ---


@given(exam_date=BOUNDED_DATES, semester_end=BOUNDED_DATES, holidays=BOUNDED_HOLIDAYS)
def test_retake_date_matches_reference_enumeration(
    exam_date: date,
    semester_end: date,
    holidays: frozenset[date],
) -> None:
    """Еталон: перший робочий день не раніше +7 днів і не пізніше semester_end."""
    expected: date | None = None
    day = exam_date + timedelta(days=7)
    while day <= semester_end:
        if day.weekday() < 5 and day not in holidays:
            expected = day
            break
        day += timedelta(days=1)

    if expected is None:
        with pytest.raises(NoRetakeDateError):
            retake_date(exam_date, semester_end, holidays)
    else:
        assert retake_date(exam_date, semester_end, holidays) == expected


@given(
    exam_date=BOUNDED_DATES,
    offset_days=st.integers(min_value=7, max_value=40),
    extra_days=st.integers(min_value=1, max_value=30),
    holidays=BOUNDED_HOLIDAYS,
)
def test_retake_date_metamorphic_extend_and_shift(
    exam_date: date,
    offset_days: int,
    extra_days: int,
    holidays: frozenset[date],
) -> None:
    """Метаморфічна: подовження семестру, пізніше свято і зсув на +7 днів."""
    semester_end = exam_date + timedelta(days=offset_days)
    try:
        result = retake_date(exam_date, semester_end, holidays)
    except NoRetakeDateError:
        assume(False)
        return

    extended_end = semester_end + timedelta(days=extra_days)
    assert retake_date(exam_date, extended_end, holidays) == result

    later_holiday = result + timedelta(days=1)
    assert retake_date(exam_date, semester_end, holidays | {later_holiday}) == result

    shifted_holidays = {h + timedelta(days=7) for h in holidays}
    shifted_result = retake_date(
        exam_date + timedelta(days=7),
        semester_end + timedelta(days=7),
        shifted_holidays,
    )
    assert shifted_result == result + timedelta(days=7)


# --- Р-17: scholarship ---


@given(scores=st.lists(SCORES, min_size=0, max_size=10))
def test_scholarship_contract_student_never_gets_scholarship(scores: list[int]) -> None:
    """Інваріант: контрактник ніколи не отримує академічну стипендію."""
    grades = [Grade(f"Course{i}", s) for i, s in enumerate(scores, start=1)]
    student = Student(1, "Ірина", "Шевчук", grades, funding=Funding.CONTRACT)

    assert scholarship(student) is Scholarship.NONE


@given(
    scores=st.lists(SCORES, min_size=1, max_size=10),
    new_score=SCORES,
)
def test_scholarship_monotonic_when_worst_grade_improves(
    scores: list[int],
    new_score: int,
) -> None:
    """Монотонність: заміна найгіршої оцінки на вищу не знижує стипендію."""
    worst_idx = scores.index(min(scores))
    assume(new_score >= scores[worst_idx])

    before_grades = [Grade(f"Course{i}", s) for i, s in enumerate(scores, start=1)]
    improved_scores = [*scores[:worst_idx], new_score, *scores[worst_idx + 1 :]]
    after_grades = [
        Grade(f"Course{i}", s) for i, s in enumerate(improved_scores, start=1)
    ]

    before_student = Student(
        1, "Олена", "Коваль", before_grades, funding=Funding.BUDGET
    )
    after_student = Student(1, "Олена", "Коваль", after_grades, funding=Funding.BUDGET)
    before = scholarship(before_student)
    after = scholarship(after_student)

    assert SCHOLARSHIP_ORDER[after] >= SCHOLARSHIP_ORDER[before]


@pytest.mark.xfail(strict=True, reason="відомий дефект #6")
@given(scores=high_average_with_fx())
@example([55, 100, 100, 100, 100])
def test_scholarship_with_fx_never_granted(scores: list[int]) -> None:
    """Інваріант: студент з хоча б однією оцінкою Fx не отримує стипендії."""
    grades = [Grade(f"Course{i}", s) for i, s in enumerate(scores, start=1)]
    student = Student(1, "Олена", "Коваль", grades, funding=Funding.BUDGET)

    assert scholarship(student) is Scholarship.NONE
