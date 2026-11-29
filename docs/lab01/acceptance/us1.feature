Feature: Grading and ECTS grade calculation (US-1)
  As a teacher
  I want to assign a score for a discipline to a student
  So that the system automatically determines their ECTS grade

  Scenario Outline: ECTS grade is derived from the total score
    Given the teacher is logged in
    And student "Ivan Petrenko" is enrolled in the teacher's course "Software Testing"
    When the teacher enters <score> points for the student
    Then the student's dashboard shows grade "<grade>"

    Examples:
      | score | grade |
      | 100   | A     |
      | 90    | A     |
      | 89    | B     |
      | 82    | B     |
      | 81    | C     |
      | 75    | C     |
      | 74    | D     |
      | 67    | D     |
      | 66    | E     |
      | 60    | E     |
      | 59    | Fx    |
      | 1     | Fx    |
      | 0     | Fx    |

  Scenario: Score outside the allowed range is rejected
    Given the teacher is logged in
    And student "Ivan Petrenko" has an existing score of 85 points
    When the teacher enters 101 points for the student
    Then the system rejects the request with a message about the allowed range 0 to 100
    And the student's grade remains unchanged

  Scenario: Negative score is rejected
    Given the teacher is logged in
    And student "Ivan Petrenko" is enrolled in the teacher's course "Software Testing"
    When the teacher enters -1 points for the student
    Then the system rejects the request with a message about the allowed range 0 to 100
    And no grade is saved for the student

  Scenario: Non-integer score is rejected
    Given the teacher is logged in
    And student "Ivan Petrenko" is enrolled in the teacher's course "Software Testing"
    When the teacher enters "89.5" points for the student
    Then the system rejects the request with a validation error requiring an integer score
