# Authentication Documentation

## 1. Introduction

PetCare AI provides user registration and authentication so users can create accounts, sign in, and access their personal pet profiles and conversation history.

The authentication system uses:
- Email and password registration.
- Password hashing with bcrypt.
- User authentication during login.
- SQLite database storage for user accounts and authentication sessions.
- Secure random session tokens, stored as SHA-256 hashes.
- Session expiration and revocation.

This document describes the current authentication implementation.

## 2. Authentication Architecture

The authentication functionality is organised into three main areas:

| Component | Responsibility |
|---|---|
| Registration | Validates user details and creates new accounts |
| Login | Checks user credentials and authenticates users |
| Password utilities | Hashes passwords and verifies them |
| Session service | Creates, validates, and revokes authentication sessions |
| User service | Stores and retrieves user account information |
| Database connection | Provides SQLite database connections |

The authentication modules use the database services to access user and session records.

## 3. User Registration

The registration process validates the submitted information before creating a new account.

### 3.1 Registration validation

The `validate_registration()` function checks:

- Email address is provided and follows the expected email format.
- Username is optional. An empty username is stored as `NULL`.
- Password is at least 8 characters long.
- Password contains at least one number or one special character.
- Password confirmation matches the original password.
- The user confirms that they are at least 18 years old.

The email validation uses a basic regular expression.

### 3.2 Account creation

The `register_user()` function performs the following steps:

1. Removes unnecessary whitespace from the email and username.
2. Converts an empty username into `None`.
3. Validates the registration information.
4. Checks whether the email or username already exists.
5. Hashes the password using bcrypt.
6. Calls `create_user()` to save the new account.
7. Returns the newly created user ID.

The database also enforces unique constraints on email and username. If a duplicate is encountered during insertion, the database integrity error is handled and converted into a user-friendly validation error.

### 3.3 Registration flow

```mermaid
flowchart TD
    A[User submits registration form] --> B[Validate registration details]
    B --> C{Validation successful?}
    C -->|No| D[Return validation error]
    C -->|Yes| E[Check existing email and username]
    E --> F{Account already exists?}
    F -->|Yes| G[Return duplicate account error]
    F -->|No| H[Hash password using bcrypt]
    H --> I[Create user in SQLite]
    I --> J[Return user ID]
```

## 4. Password Security

PetCare AI does not store users' original passwords.

Instead, passwords are hashed using the `bcrypt` library.

### 4.1 Password hashing

The `hash_password()` function:
1. Generates a random salt using `bcrypt.gensalt()`.
2. Hashes the password using `bcrypt.hashpw()`.
3. Returns the resulting password hash as a string.

The hash is stored in the `password_hash` column of the `users` table.

### 4.2 Password verification

During login, the `verify_password()` function uses `bcrypt.checkpw()` to compare the submitted password with the stored hash.

The original password is never retrieved from the database because only the hash is stored.

## 5. User Login

The `authenticate_user()` function handles login authentication.

The process is:

1. Removes unnecessary whitespace from the submitted email.
2. Checks whether the email is empty.
3. Retrieves the user account using `get_user_by_email()`.
4. Verifies the submitted password against the stored password hash.
5. Returns the user's ID if authentication succeeds.
6. Returns `None` if the email or password is invalid.

### 5.1 Login flow

```mermaid
flowchart TD
    A[User submits email and password] --> B[Retrieve user by email]
    B --> C{User exists?}
    C -->|No| D[Authentication fails]
    C -->|Yes| E[Verify password with bcrypt]
    E --> F{Password valid?}
    F -->|No| D
    F -->|Yes| G[Return user ID]
    G --> H[Authentication successful]
```

## 6. Authentication Sessions

After successful authentication, the session service can create a persistent authentication session.

The session information is stored in the `auth_sessions` table.

### 6.1 Session creation

The `create_auth_session()` function:

1. Generates a random token using `secrets.token_urlsafe(32)`.
2. Calculates the session expiration time.
3. Hashes the token using SHA-256.
4. Stores the token hash, user ID, and expiration time in the database.
5. Returns the original token and expiration time.

The raw token is returned to the application, while only its hash is stored in SQLite.

This means the database does not contain the original session token.

### 6.2 Session lifetime

The configured session lifetime is:

- **30 days** from the time the session is created.

The expiration time is calculated using UTC.

### 6.3 Session validation

The `get_auth_session_user()` function validates a session token.

It:
1. Receives the original session token.
2. Hashes the token using SHA-256.
3. Searches for a matching token hash in the database.
4. Checks that the session has not expired.
5. Returns the associated user ID if the session is valid.
6. Returns `None` if the token is missing, invalid, or expired.

### 6.4 Session revocation

The `revoke_auth_session()` function removes a session record from the database using its token hash.

After revocation, the same token can no longer be used to retrieve an authenticated user through the session validation function.

### 6.5 Session lifecycle

```mermaid
flowchart TD
    A[Successful login] --> B[Generate random session token]
    B --> C[Hash token using SHA-256]
    C --> D[Store hash and expiration in SQLite]
    D --> E[Return original token]
    E --> F[Session validation]
    F --> G[Hash received token]
    G --> H{Matching unexpired session?}
    H -->|Yes| I[Return user ID]
    H -->|No| J[Reject session]
    I --> K[Session remains valid until expiry or revocation]
    K --> L[Revoke session when requested]
```

## 7. Database Structure

Authentication uses two database tables.

### 7.1 Users table

The `users` table stores account information.

| Column | Description |
|---|---|
| `id` | Unique user ID |
| `email` | User email address; required and unique |
| `username` | Optional username; unique when provided |
| `password_hash` | Bcrypt password hash |
| `created_at` | Account creation timestamp |
| `updated_at` | Account update timestamp |

Both email and username use SQLite's `NOCASE` collation for case-insensitive uniqueness.

### 7.2 Authentication sessions table

The `auth_sessions` table stores authentication session records.

| Column | Description |
|---|---|
| `id` | Unique session record ID |
| `user_id` | References the associated user |
| `token_hash` | SHA-256 hash of the session token; unique |
| `expires_at` | Session expiration timestamp |
| `created_at` | Session creation timestamp |

The `user_id` column references `users.id` with `ON DELETE CASCADE`.

Therefore, deleting a user also deletes their associated authentication sessions.

## 8. Authentication and User Data Protection

Authentication establishes which user is accessing the application. Database services also apply user ownership checks when accessing personal records.

For example:
- Pet records are retrieved using the associated user ID.
- Pet updates and deletions check both the pet ID and user ID.
- Conversation retrieval, renaming, and deletion are scoped to the associated user.
- Guest conversations can be transferred to a registered user through the conversation service.

These checks help prevent users from accessing or modifying another user's records through the database service operations.

## 9. Current Implementation Limitations

The following points are important when describing the current implementation:

- Expired sessions are rejected during validation but are not automatically deleted from the database.
- Session creation, validation, and revocation are implemented in the session service.
- The session service defines the authentication cookie name `petcare_auth_session`, but browser-cookie creation, retrieval, and deletion are not covered by the session service code documented here.
- The password validation rules are basic and do not represent a complete password-strength assessment.
- The email validation uses a regular expression and does not verify whether an email address actually exists.

## 10. Future Improvements

Possible improvements include:

- Automatically cleaning up expired authentication sessions.
- Adding password reset functionality.
- Adding email verification.
- Improving password-strength validation.
- Reviewing browser-cookie security settings, including secure and HTTP-only attributes, where cookie integration is used.
- Adding more comprehensive authentication and session tests.

## 11. Summary

PetCare AI implements account registration, password hashing, login authentication, and persistent session management.

Passwords are protected using bcrypt, while session tokens are generated securely and stored as SHA-256 hashes. SQLite stores the user accounts and authentication sessions, and database services apply user ownership checks when accessing personal data.

For database schema, connection management, and table relationships, see [Database Documentation](DATABASE_DOCUMENTATION.md).