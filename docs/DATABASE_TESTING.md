# Database Testing Documentation

## 1. Introduction

This document describes the automated testing of the PetCare AI database.

The tests verify that database operations work correctly and that the database schema enforces the expected relationships, constraints, and data integrity rules.

Testing covers:

- Database operations, including conversation creation, message storage, and tool execution logging.
- Database schema, including table creation, primary keys, foreign keys, and constraints.
- Cascading deletion and referential integrity.
- Overall database integrity.

The tests use Python's built-in `unittest` framework and isolated temporary databases to avoid modifying the application's actual database during testing.

## 2. Test Environment

The database tests use Python's built-in `unittest` framework.

To ensure that tests do not modify the application's actual database, temporary databases are created using Python's `tempfile.TemporaryDirectory`.

The test setup performs the following steps:

1. Creates a temporary directory for the test database.
2. Replaces the application's `DATABASE_PATH` with the temporary database path using `unittest.mock.patch`.
3. Initializes the database tables using `create_tables()`.
4. Runs `migrate_conversations()` to apply the conversation schema migration.
5. Executes the individual test cases against the temporary database.

After testing, the temporary directory is automatically cleaned up, including the database file.

This approach provides test isolation and allows the tests to run without affecting existing application data.

## 3. Database Operation Tests

The `tests/test_database.py` file verifies the basic database operations used by PetCare AI.

The tests cover the following functionality:

| Test operation | Description |
|---|---|
| Conversation creation | Verifies that a new conversation can be created and its ID returned. |
| User message storage | Verifies that user messages are saved and associated with the correct conversation. |
| Assistant message storage | Verifies that assistant messages are saved correctly. |
| Tool execution logging | Verifies that successful tool execution details can be stored and retrieved. |

These tests ensure that conversations, messages, and tool execution records can be persisted and retrieved through the database service functions.

## 4. Database Schema Tests

The `tests/test_schema.py` file verifies that the database schema is created correctly and enforces the expected constraints.

The following tests are included:

| Test | Purpose |
|---|---|
| `test_all_tables_exist` | Verifies that all six application tables are created. |
| `test_foreign_key_relationships` | Checks the foreign-key relationships between tables. |
| `test_user_delete_cascades` | Verifies that deleting a user also deletes their associated pets, recommendation profile, and conversations. |
| `test_duplicate_email_is_rejected` | Ensures that duplicate email addresses are not allowed. |
| `test_duplicate_username_is_rejected` | Ensures that duplicate usernames are not allowed. |
| `test_invalid_pet_species_is_rejected` | Verifies that pets can only have the allowed species values: `dog` or `cat`. |
| `test_user_can_have_only_one_recommendation_profile` | Ensures that each user can have at most one recommendation profile. |
| `test_invalid_recommendation_values_are_rejected` | Checks that invalid recommendation preference values are rejected. |
| `test_foreign_key_integrity` | Verifies that foreign-key constraints prevent invalid references. |
| `test_database_integrity` | Checks the overall structural integrity of the database. |

These tests help ensure that the database enforces its relationships and constraints rather than relying only on application-level validation.

**Result:** All 10 schema tests passed during verification.

## 5. Running the Tests

Run the following commands from the project root directory.

### Run database operation tests

```bash
python -m unittest tests.test_database -v
```

### Run database schema tests

```bash
python -m unittest tests.test_schema -v
```

The `-v` option enables verbose output, displaying individual test names and their results.

### Test Results

The database test suite consists of 14 tests:

- 4 database operation tests in test_database.py.
- 10 database schema tests in test_schema.py.

All 14 database tests passed during verification.

The complete PetCare AI project test suite also passed, with 30 tests in total. However, the additional tests cover other application components and are not included in this database testing document.
The complete PetCare AI project test suite also passed, with 30 tests in total. However, the additional tests cover other application components and are not included in this database testing document.