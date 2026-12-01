"""Академічна довідка студента (вимога Р-28)."""

from student_portal.grades import Grade
from student_portal.people import Funding, Student

# кредити ЄКТС; інші дисципліни - 3 кредити
CREDITS = {"Python": 5, "Бази даних": 4, "Алгоритми": 5, "Веброзробка": 4}
DEFAULT_CREDITS = 3
TABLE_WIDTH = 50
SEPARATOR = "-" * TABLE_WIDTH

ECTS_THRESHOLDS = (
    (90, "A"),
    (82, "B"),
    (75, "C"),
    (67, "D"),
    (60, "E"),
    (35, "FX"),
    (0, "F"),
)
NATIONAL_THRESHOLDS = (
    (90, "відмінно"),
    (74, "добре"),
    (60, "задовільно"),
    (0, "незадовільно"),
)


def _lookup_scale(score: int, thresholds: tuple[tuple[int, str], ...]) -> str:
    for minimum, label in thresholds:
        if score >= minimum:
            return label
    return thresholds[-1][1]


def _format_header(student: Student, group_name: str = "") -> list[str]:
    student_line = (
        f"Студент: {student.last_name} {student.first_name} (id {student.id})"
    )
    if group_name != "":
        student_line += f", група {group_name}"
    funding_label = (
        "державне замовлення" if student.funding == Funding.BUDGET else "контракт"
    )
    return [
        "АКАДЕМІЧНА ДОВІДКА",
        student_line,
        f"Форма навчання: {funding_label}",
    ]


def _select_final_grades(grades: list[Grade]) -> list[Grade]:
    courses = sorted({grade.course for grade in grades})
    selected: list[Grade] = []
    for course in courses:
        # зараховується остання оцінка з дисципліни
        last: Grade | None = None
        for grade in grades:
            if grade.course == course and (
                last is None or grade.graded_on >= last.graded_on
            ):
                last = grade
        if last is not None:
            selected.append(last)
    return selected


def _format_course_row(
    course: str, credits: int, score: int, ects: str, national: str
) -> str:
    return f"{course:<22}{credits:>8}{score:>6}{ects:>6}  {national}"


def _format_summary(
    total_points: int, total_credits: int, debts: list[str]
) -> list[str]:
    avg = int(total_points / total_credits * 10 + 0.5) / 10
    avg_text = str(avg).replace(".", ",")
    debts_line = f"Борги: {', '.join(debts)}" if debts else "Боргів немає"
    return [
        f"Усього кредитів: {total_credits}",
        f"Середній бал (зважений за кредитами): {avg_text}",
        debts_line,
    ]


def transcript(student: Student, group_name: str = "") -> str:
    """Формує текст академічної довідки студента."""
    lines = _format_header(student, group_name)
    if not student.grades:
        lines.append("Оцінок немає")
        return "\n".join(lines) + "\n"

    table_header = f"{'Дисципліна':<22}{'Кредити':>8}{'Бали':>6}{'ECTS':>6}  Оцінка"
    lines.extend([SEPARATOR, table_header])

    total_points = 0
    total_credits = 0
    debts: list[str] = []
    for grade in _select_final_grades(student.grades):
        course = grade.course
        credits = CREDITS.get(course, DEFAULT_CREDITS)
        score = grade.score
        ects = _lookup_scale(score, ECTS_THRESHOLDS)
        national = _lookup_scale(score, NATIONAL_THRESHOLDS)
        if national == "незадовільно":
            debts.append(course)
        total_points += score * credits
        total_credits += credits
        lines.append(_format_course_row(course, credits, score, ects, national))

    lines.append(SEPARATOR)
    lines.extend(_format_summary(total_points, total_credits, debts))
    return "\n".join(lines) + "\n"
