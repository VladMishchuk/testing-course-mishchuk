Feature: Viewing own grades in student dashboard (US-3)
  As a student
  I want to view my grades
  So that I know my current academic performance

  Scenario: Student views their own grades and ECTS equivalents
    Given student "Ivan Petrenko" (id 101) is logged in
    And the student has 92 points in "Software Testing" and 78 points in "Databases"
    When the student opens their personal dashboard
    Then the dashboard displays 92 points (grade "A") for "Software Testing"
    And the dashboard displays 78 points (grade "C") for "Databases"

  Scenario: Student with no grades yet sees an empty state message
    Given student "Olena Kovalenko" (id 102) is logged in
    And no grades have been assigned to "Olena Kovalenko" yet
    When the student opens their personal dashboard
    Then the dashboard displays a message that no grades have been recorded yet

  Scenario: Student cannot view another student's grades
    Given student "Ivan Petrenko" (id 101) is logged in
    And student "Olena Kovalenko" (id 102) has grades recorded in the system
    When "Ivan Petrenko" requests grades for student id 102 via GET /api/students/102/grades
    Then the system denies access with status 403 Forbidden
    And no grades of student 102 are disclosed

  Scenario: Unauthenticated user cannot view student grades
    Given the user is not logged in
    When the user requests GET /api/students/101/grades
    Then the system rejects the request with status 401 Unauthorized
