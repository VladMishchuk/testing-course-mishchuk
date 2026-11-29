Feature: Student account creation by administrator (US-2)
  As an administrator
  I want to add a new student
  So that the student can log in to the system and view their grades

  Scenario: Administrator successfully creates a new student
    Given the administrator is logged in
    When the administrator creates a student with full name "Olena Kovalenko", email "kovalenko.olena@vnu.edu.ua", group "KNIT-63M", and enrollment year 2025
    Then the system creates the student record with status 201
    And the student "Olena Kovalenko" can log in using corporate email "kovalenko.olena@vnu.edu.ua"

  Scenario: Creating a student with a duplicate email is rejected
    Given the administrator is logged in
    And a student with email "petrenko.ivan@vnu.edu.ua" already exists
    When the administrator attempts to create a student with email "Petrenko.Ivan@vnu.edu.ua"
    Then the system rejects the request with status 409 Conflict
    And no duplicate student record is created

  Scenario: Creating a student with a non-corporate email is rejected
    Given the administrator is logged in
    When the administrator attempts to create a student with email "student@gmail.com"
    Then the system rejects the request with a validation error about corporate email domain
    And no student record is created

  Scenario: Teacher cannot create a new student record
    Given the teacher is logged in
    When the teacher attempts to send a request to create a new student
    Then the system denies access with status 403 Forbidden
