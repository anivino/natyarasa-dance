---
stage: test
bolt: 002-school-operations-service
created: 2026-04-26T18:06:18Z
---

## Test Report: 002-school-operations-service

### Summary

- **Unit Tests**: Existing auth unit tests passed as part of the backend suite. New school operations coverage is route/service integration focused.
- **Integration Tests**: 19/19 backend tests passed.
- **Security Tests**: Protected school operations route rejects unauthenticated access; existing auth security tests passed.
- **Performance Tests**: No dedicated load/performance test was run for this bolt; active counts use database count queries and indexed status columns by design.
- **Coverage**: Numeric coverage was not measured because the project does not currently run pytest with coverage reporting.

### Commands Run

1 - `python -m ruff check backend/app backend/tests backend/alembic/versions/20260426_1756_create_school_operations_tables.py`
   - Result: passed.

2 - `python -m pytest backend/tests`
   - Result: 19 passed in 7.63s.

3 - SQLAlchemy metadata smoke test against in-memory SQLite.
   - Result: passed; all mapped tables were created successfully.

### Test Coverage Added

1 - **Protected access**
   - Verifies `/api/admin/school/summary` returns `AUTH_REQUIRED` without an admin session.

2 - **Program management**
   - Verifies program create, update, list, archive, active-only filtering, and historical listing.

3 - **Dance option management**
   - Verifies normalized duplicate dance option names are rejected.

4 - **Student, class, assignment, and summary behavior**
   - Verifies class/program/dance option setup, student creation with assignment, active summary counts, class archive, and rejection of new assignments to archived classes.

5 - **Admin-created registration records**
   - Verifies registration creates a student, assignment, registration record, and retrievable registration history.

### Acceptance Criteria Validation

1 - **001-manage-classes**
   - Status: Covered.
   - Evidence: Class creation is exercised through student assignment setup; class archive is tested and active summary counts reflect archive behavior.

2 - **002-manage-students**
   - Status: Covered.
   - Evidence: Student creation with contact details and assignments is tested; active student count returns from summary API.

3 - **003-manage-programs**
   - Status: Covered.
   - Evidence: Program create, edit, active list, archive, and historical list are tested.

4 - **004-manage-dance-options**
   - Status: Covered.
   - Evidence: Dance option creation is tested; duplicate normalized names are rejected; dance option linkage to class is tested.

5 - **005-admin-created-registration-records**
   - Status: Covered.
   - Evidence: Registration endpoint creates student data, requested assignment, and a registration record retrievable for the student.

### Issues Found

1 - Initial pytest collection failed because the new test file had the same basename as the auth route test file in non-package test folders.
   - Resolution: Renamed the new file to `test_school_operations_routes.py`.

2 - Initial SQLAlchemy metadata smoke test failed because the `program_dance_options` table used ORM `mapped_column` objects instead of Core `Column` objects.
   - Resolution: Updated the association table definition to use `Column`.

### Recommendations

1 - Add coverage reporting to the backend test command before enforcing numeric coverage targets.
2 - Add pagination and search tests when admin lists grow beyond MVP list behavior.
3 - Add dedicated performance checks when realistic school data volume is available.
