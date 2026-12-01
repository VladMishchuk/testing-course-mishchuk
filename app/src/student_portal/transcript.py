"""Академічна довідка студента (вимога Р-28).

Перенесено з системи деканату попередньої версії (2019) майже без змін.
"""

from student_portal.people import Funding

# кредити ЄКТС; інші дисципліни - 3 кредити
CREDITS = {"Python": 5, "Бази даних": 4, "Алгоритми": 5, "Веброзробка": 4}
W = 50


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


def _lookup_scale(score, thresholds):
    for minimum, label in thresholds:
        if score >= minimum:
            return label
    return thresholds[-1][1]


def _format_header(student, group_name=""):
    lines = ["АКАДЕМІЧНА ДОВІДКА"]
    student_line = (
        f"Студент: {student.last_name} {student.first_name} (id {student.id})"
    )
    if group_name != "":
        student_line += f", група {group_name}"
    lines.append(student_line)
    funding_label = (
        "державне замовлення" if student.funding == Funding.BUDGET else "контракт"
    )
    lines.append(f"Форма навчання: {funding_label}")
    return "\n".join(lines) + "\n"


def _select_final_grades(grades):
    courses = sorted({g.course for g in grades})
    selected = []
    for course in courses:
        # зараховується остання оцінка з дисципліни
        last = None
        for grade in grades:
            if grade.course == course and (
                last is None or grade.graded_on >= last.graded_on
            ):
                last = grade
        selected.append(last)
    return selected


def transcript(student, group_name=""):  # noqa: C901 - технічний борг, див. Р-28
    s = _format_header(student, group_name)
    if len(student.grades) == 0:
        s = s + "Оцінок немає\n"
        return s
    s = s + "-" * W + "\n"
    s = s + "Дисципліна".ljust(22) + "Кредити".rjust(8) + "Бали".rjust(6)
    s = s + "ECTS".rjust(6) + "  Оцінка\n"
    total = 0
    cr = 0
    debts = []
    for last in _select_final_grades(student.grades):
        c = last.course
        k = CREDITS.get(c, 3)
        p = last.score
        e = _lookup_scale(p, ECTS_THRESHOLDS)
        n = _lookup_scale(p, NATIONAL_THRESHOLDS)
        if n == "незадовільно":
            debts.append(c)
        total = total + p * k
        cr = cr + k
        s = s + c.ljust(22) + str(k).rjust(8) + str(p).rjust(6) + e.rjust(6)
        s = s + "  " + n + "\n"
    s = s + "-" * W + "\n"
    s = s + "Усього кредитів: " + str(cr) + "\n"
    avg = int(total / cr * 10 + 0.5) / 10
    s = s + "Середній бал (зважений за кредитами): " + str(avg).replace(".", ",")
    s = s + "\n"
    if len(debts) > 0:
        s = s + "Борги: " + ", ".join(debts) + "\n"
    else:
        s = s + "Боргів немає\n"
    return s
