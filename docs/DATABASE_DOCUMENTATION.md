# PetCare AI — Database Documentation

**Database:** SQLite  
**Implementation:** Python (`sqlite3`)  
**Database file:** `data/petcare.db`  
**Scope:** Current database implementation and Sprint 2 extensions

---

## 1. Introduction

The PetCare AI database provides persistent storage for user accounts, authentication sessions, pet profiles, recommendation preferences, conversations, chat messages, and AI tool execution records.

The database was initially introduced to preserve conversations, messages, and tool execution records beyond individual Streamlit interactions. It has since been extended to support registered users, persistent login sessions, saved pet profiles, and recommendation preferences.

The database has seven main responsibilities:

1. Store user account information, including email addresses, optional usernames, and securely hashed passwords.
2. Store persistent authentication session records.
3. Store pet profiles associated with registered users.
4. Store recommendation preferences for personalised pet recommendations.
5. Store conversation information for guest and registered-user sessions.
6. Persist user and assistant messages.
7. Record AI tool execution attempts, including arguments, results, status, and errors.

SQLite was selected because it is lightweight, requires no separate database server, and integrates directly with Python.

The database supports both guest and registered-user conversations. Registered users can also have associated pet profiles and recommendation preferences.

---

## 2. Database architecture

The database implementation is organised into connection management, schema management, and service modules.

### 2.1 Database project structure

```text
data/
└── petcare.db

src/
├── auth/
|   ├── login_service.py
│   ├── password_utils.py
│   ├── registration_service.py
│   └── session_service.py
│
├── database/
│   ├── connection.py
│   ├── database_service.py
│   ├── pets_service.py
│   ├── recommendation_service.py
│   ├── schema.py
│   └── user_service.py
```

| File | Responsibility |
|---|---|
| `petcare.db` | Stores persistent application data. |
| `connection.py` | Creates SQLite connections, enables foreign-key enforcement, and manages connection cleanup. |
| `schema.py` | Defines database tables, initializes the schema, and applies migrations. |
| `database_service.py` | Manages conversations, messages, and tool execution records. |
| `user_service.py` | Creates users and retrieves users by email or username. |
| `pets_service.py` | Saves, retrieves, updates, and deletes pet profiles. |
| `recommendation_service.py` | Saves, updates, and retrieves recommendation profiles. |
| `auth/` | Contains application-level registration, password, authentication, and session-management functionality. |

### 2.2 Database architecture flow

```mermaid
flowchart TD
    A[Streamlit Application] --> B[Application Services]
    B --> C[Database Services]
    C --> D[Database Connection]
    D --> E[(SQLite Database)]

    B --> F[Authentication Services]
    F --> C

    E --> G[Users]
    E --> H[Authentication Sessions]
    E --> I[Pets]
    E --> J[Recommendation Profiles]
    E --> K[Conversations]
    E --> L[Messages]
    E --> M[Tool Execution Logs]

    N[Groq Agent] --> C
```

The Streamlit application uses the database services to manage user accounts, pet profiles, recommendation preferences, conversations, and messages.

Authentication services handle application-level registration, credential verification, and persistent session operations using the database layer.

The Groq agent uses the conversation database service to record tool execution attempts.

All database operations use the shared connection module. The connection module enables SQLite foreign-key enforcement for every new connection.

The schema module creates the database tables and applies migrations when the database structure needs to be extended.

---

## 3. Entity Relationship Diagram

The database contains seven entities:

- `users`
- `auth_sessions`
- `pets`
- `recommendation_profiles`
- `conversations`
- `messages`
- `tool_execution_logs`

### 3.1 ER diagram

```mermaid
erDiagram
    USERS ||--o{ AUTH_SESSIONS : has
    USERS ||--o{ PETS : owns
    USERS ||--o| RECOMMENDATION_PROFILES : has
    USERS o|--o{ CONVERSATIONS : owns
    CONVERSATIONS ||--o{ MESSAGES : contains
    CONVERSATIONS ||--o{ TOOL_EXECUTION_LOGS : records

    USERS {
        INTEGER id PK
        TEXT email UK
        TEXT username UK
        TEXT password_hash
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }

    AUTH_SESSIONS {
        INTEGER id PK
        INTEGER user_id FK
        TEXT token_hash UK
        TIMESTAMP expires_at
        TIMESTAMP created_at
    }

    PETS {
        INTEGER id PK
        INTEGER user_id FK
        TEXT name
        TEXT species
        TEXT sex
        TEXT breed
        DATE date_of_birth
        BOOLEAN age_estimated
        REAL weight_kg
        TEXT notes
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }

    RECOMMENDATION_PROFILES {
        INTEGER id PK
        INTEGER user_id FK, UK
        TEXT preferred_species
        TEXT home_type
        TEXT daily_care_time
        BOOLEAN has_children
        BOOLEAN has_other_pets
        TEXT experience_level
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }

    CONVERSATIONS {
        INTEGER id PK
        INTEGER user_id FK
        TEXT session_id
        TEXT title
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }

    MESSAGES {
        INTEGER id PK
        INTEGER conversation_id FK
        TEXT role
        TEXT content
        TIMESTAMP created_at
    }

    TOOL_EXECUTION_LOGS {
        INTEGER id PK
        INTEGER conversation_id FK
        TEXT tool_name
        TEXT arguments
        TEXT result
        TEXT status
        TEXT error_message
        INTEGER execution_time_ms
        TIMESTAMP created_at
    }
```

### 3.2 Entity relationships

**Users → Authentication Sessions (One-to-Many)**

A registered user can have multiple authentication session records.

Each authentication session belongs to exactly one user through `user_id`. The session record stores a token hash and its expiration timestamp.

**Users → Pets (One-to-Many)**

One registered user can have multiple pet profiles.

Each pet belongs to exactly one user through `user_id`. A pet profile cannot exist without an associated user.

**Users → Recommendation Profiles (One-to-One, Optional)**

A registered user can have zero or one recommendation profile.

Each recommendation profile belongs to exactly one user. The unique constraint on `user_id` prevents a user from having multiple recommendation profiles.

**Users → Conversations (One-to-Many, Optional Ownership)**

A registered user can own multiple conversations.

The `user_id` column in the conversations table is nullable. This allows conversations to exist without a registered owner, supporting guest sessions.

A guest conversation has `user_id = NULL`, while a registered user's conversation is associated with their account.

**Conversations → Messages (One-to-Many)**

One conversation can contain multiple messages.

Each message belongs to exactly one conversation through `conversation_id`.

**Conversations → Tool Execution Logs (One-to-Many)**

One conversation can have multiple tool execution records.

Each tool execution log belongs to one conversation through `conversation_id`.

Both successful and failed tool executions can be recorded.

These relationships allow PetCare AI to maintain conversation history, associate saved data with registered users, and inspect AI tool execution activity.

---

## 4. Database table documentation

This section describes the seven tables used in the PetCare AI database, including their columns, constraints, and relationships.

### 4.1 Users

The `users` table stores registered user account information. It provides the foundation for associating authentication sessions, pet profiles, recommendation preferences, and conversations with individual accounts.

| Column | Data type | Constraint | Description |
|---|---|---|---|
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique user identifier. |
| `email` | TEXT | NOT NULL, UNIQUE, COLLATE NOCASE | User's email address. Comparisons are case-insensitive. |
| `username` | TEXT | UNIQUE, COLLATE NOCASE | Optional username. Comparisons are case-insensitive. |
| `password_hash` | TEXT | NOT NULL | Stores the bcrypt password hash, never the plaintext password. |
| `created_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Account creation time. |
| `updated_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Account update timestamp. |

**Important design decisions:**

- Email is required and must be unique.
- Username is optional but must be unique when provided.
- Email and username use case-insensitive uniqueness.
- Passwords are hashed before storage.
- Password management and registration validation are handled by the authentication layer.

### 4.2 Authentication Sessions

The `auth_sessions` table stores persistent authentication session records for registered users.

| Column | Data type | Constraint | Description |
|---|---|---|---|
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique authentication session identifier. |
| `user_id` | INTEGER | NOT NULL, FOREIGN KEY | Identifies the user associated with the session. |
| `token_hash` | TEXT | NOT NULL, UNIQUE | Stores the hashed session token. |
| `expires_at` | TIMESTAMP | NOT NULL | Session expiration timestamp. |
| `created_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Session creation time. |

**Important design decisions:**

- Each session belongs to one registered user.
- A user can have multiple session records.
- Only the token hash is stored in the database, not the original session token.
- The unique constraint prevents duplicate token hashes.
- Session expiration is checked during session validation.
- Revoking a session deletes its corresponding database record.
- Deleting a user also deletes their associated authentication sessions.

The authentication document describes the complete registration, login, and session-management workflows.

### 4.3 Pets

The `pets` table stores pet profiles belonging to registered users.

| Column | Data type | Constraint | Description |
|---|---|---|---|
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique pet identifier. |
| `user_id` | INTEGER | NOT NULL, FOREIGN KEY | Identifies the owner of the pet. |
| `name` | TEXT | NOT NULL | Pet's name. |
| `species` | TEXT | NOT NULL, CHECK | Pet species. Allowed values: `dog` or `cat`. |
| `sex` | TEXT | DEFAULT `'not_set'` | Pet's sex. |
| `breed` | TEXT | Nullable | Pet's breed, if known. |
| `date_of_birth` | DATE | Nullable | Pet's date of birth, if known. |
| `age_estimated` | BOOLEAN | DEFAULT FALSE | Indicates whether the pet's age is estimated. |
| `weight_kg` | REAL | Nullable | Pet's weight in kilograms. |
| `notes` | TEXT | Nullable | Additional information about the pet. |
| `created_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Pet profile creation time. |
| `updated_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Pet profile update timestamp. |

**Important design decisions:**

- Each pet must belong to a registered user.
- One user can have multiple pets.
- Species is restricted to dogs and cats through a CHECK constraint.
- Breed, date of birth, weight, and notes can be left empty.
- `age_estimated` distinguishes estimated age information from a known date of birth.
- Deleting a user also deletes their associated pet profiles.

### 4.4 Recommendation Profiles

The `recommendation_profiles` table stores a user's preferences for personalised pet recommendations.

| Column | Data type | Constraint | Description |
|---|---|---|---|
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique recommendation profile identifier. |
| `user_id` | INTEGER | NOT NULL, UNIQUE, FOREIGN KEY | Identifies the user who owns the profile. |
| `preferred_species` | TEXT | NOT NULL, CHECK | Preferred species: `dog`, `cat`, or `both`. |
| `home_type` | TEXT | NOT NULL, CHECK | Living environment: `apartment`, `small_house`, or `large_house`. |
| `daily_care_time` | TEXT | NOT NULL, CHECK | Available daily care time: `under_30`, `30_60`, or `over_60`. |
| `has_children` | BOOLEAN | NOT NULL, CHECK | Indicates whether children live in the household. |
| `has_other_pets` | BOOLEAN | NOT NULL, CHECK | Indicates whether other pets are present. |
| `experience_level` | TEXT | NOT NULL, CHECK | Pet ownership experience: `first_time`, `some_experience`, or `experienced`. |
| `created_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Profile creation time. |
| `updated_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Last profile update time. |

**Important design decisions:**

- Each user can have at most one recommendation profile.
- A recommendation profile is optional.
- CHECK constraints restrict preference values to predefined options.
- The profile can be updated without creating another record.
- The `recommendation_service.py` module uses SQLite's `ON CONFLICT(user_id) DO UPDATE` to insert or update a profile.

### 4.5 Conversations

The `conversations` table stores individual chat sessions between users and the PetCare AI assistant.

| Column | Data type | Constraint | Description |
|---|---|---|---|
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique conversation identifier. |
| `session_id` | TEXT | NOT NULL | Identifies the application session associated with the conversation. |
| `user_id` | INTEGER | FOREIGN KEY, NULLABLE | Identifies the registered owner, if applicable. |
| `title` | TEXT | Nullable | Conversation title. |
| `created_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Conversation creation time. |
| `updated_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Last activity update time. |

**Important design decisions:**

- `session_id` identifies the application session associated with a conversation.
- `user_id` is nullable to support both guest and registered-user conversations.
- Guest conversations have `user_id = NULL`.
- Registered-user conversations are associated with an account through `user_id`.
- Guest conversations can be transferred to a registered user.
- Conversation ownership is checked when retrieving, renaming, or deleting registered-user conversations.
- `updated_at` is updated when messages or tool execution records are saved.

The `user_id` column was added through a database migration to preserve existing conversation records while extending the database for registered users.

### 4.6 Messages

The `messages` table stores individual messages belonging to conversations.

| Column | Data type | Constraint | Description |
|---|---|---|---|
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique message identifier. |
| `conversation_id` | INTEGER | NOT NULL, FOREIGN KEY | References `conversations.id`. |
| `role` | TEXT | NOT NULL | Identifies the message sender, such as the user or assistant. |
| `content` | TEXT | NOT NULL | Stores the message content. |
| `created_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Message creation time. |

**Important design decisions:**

- Each message belongs to exactly one conversation.
- A conversation can contain multiple messages.
- Messages are stored separately from conversations to maintain a clear one-to-many relationship.
- Messages are retrieved in chronological order.
- Deleting a conversation also deletes its associated messages.

### 4.7 Tool Execution Logs

The `tool_execution_logs` table records AI tool execution attempts. It supports debugging, monitoring, and evaluation of the assistant's tool-calling behaviour.

| Column | Data type | Constraint | Description |
|---|---|---|---|
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique execution log identifier. |
| `conversation_id` | INTEGER | NOT NULL, FOREIGN KEY | References `conversations.id`. |
| `tool_name` | TEXT | NOT NULL | Name of the executed tool. |
| `arguments` | TEXT | Nullable | Tool input arguments, stored as serialized JSON text. |
| `result` | TEXT | Nullable | Tool execution result, stored as serialized JSON text. |
| `status` | TEXT | NOT NULL | Execution status. |
| `error_message` | TEXT | Nullable | Error details when execution fails. |
| `execution_time_ms` | INTEGER | Nullable | Tool execution duration in milliseconds. |
| `created_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Tool execution timestamp. |

**Important design decisions:**

- Each execution log belongs to one conversation.
- Both successful and failed tool executions can be recorded.
- Arguments and results are stored as serialized text.
- Error messages and execution duration help investigate tool failures.
- Deleting a conversation also deletes its associated tool execution logs.

---

## 5. Primary keys, foreign keys, and indexes

This section explains how the database maintains relationships between tables and protects data integrity.

### 5.1 Primary keys

Every table has an `id` column defined as its primary key.

The primary key:

- Uniquely identifies each record.
- Prevents duplicate identifiers.
- Allows records to be referenced by other tables.
- Uses `INTEGER PRIMARY KEY AUTOINCREMENT` to generate identifiers automatically.

For example, each user has a unique `users.id`, and related tables use `user_id` to reference that identifier.

### 5.2 Foreign keys

Foreign keys establish relationships between tables and ensure that referenced records exist.

PetCare AI uses the following foreign key relationships:

| Child table | Foreign key | Referenced table | Referenced column |
|---|---|---|---|
| `auth_sessions` | `user_id` | `users` | `id` |
| `pets` | `user_id` | `users` | `id` |
| `recommendation_profiles` | `user_id` | `users` | `id` |
| `conversations` | `user_id` | `users` | `id` |
| `messages` | `conversation_id` | `conversations` | `id` |
| `tool_execution_logs` | `conversation_id` | `conversations` | `id` |

The `conversations.user_id` foreign key is nullable because guest conversations do not have a registered account associated with them.

### 5.3 Cascading deletes

The database uses `ON DELETE CASCADE` for its foreign key relationships.

This means that when a parent record is deleted, its associated child records are automatically deleted.

| Parent table | Child table | Behaviour |
|---|---|---|
| `users` | `auth_sessions` | Deletes the user's authentication sessions. |
| `users` | `pets` | Deletes the user's pet profiles. |
| `users` | `recommendation_profiles` | Deletes the user's recommendation profile. |
| `users` | `conversations` | Deletes the user's associated conversations. |
| `conversations` | `messages` | Deletes the conversation's messages. |
| `conversations` | `tool_execution_logs` | Deletes the conversation's tool execution logs. |

For example, deleting a registered user removes their authentication sessions, pets, recommendation profile, conversations, messages, and tool execution logs.

Guest conversations are not affected by deleting a registered user because they have no associated `user_id`.

### 5.4 Foreign key enforcement

SQLite does not enable foreign-key enforcement automatically for every connection. Therefore, the connection module explicitly enables it:

```python
connection.execute("PRAGMA foreign_keys = ON")
```

This setting is applied whenever `get_connection()` creates a new database connection.

Without this setting, SQLite might allow records that violate the defined foreign-key relationships.

### 5.5 Database indexes

Indexes improve query performance by helping SQLite locate records without scanning the entire table.

PetCare AI currently creates two explicit indexes on the conversations table.

**Index 1: User conversation retrieval**

```sql
CREATE INDEX IF NOT EXISTS idx_conversations_user_updated
ON conversations(user_id, updated_at DESC);
```

This index supports retrieving a registered user's conversations, ordered by the most recently updated conversation.

**Index 2: Guest session conversation retrieval**

```sql
CREATE INDEX IF NOT EXISTS idx_conversations_session_updated
ON conversations(session_id, updated_at DESC);
```

This index supports retrieving conversations associated with a particular application session, ordered by their latest activity.

Both indexes use `CREATE INDEX IF NOT EXISTS`, so running database initialization repeatedly does not create duplicate indexes.

They are non-unique indexes. They improve retrieval performance but do not enforce uniqueness.

SQLite also automatically creates internal indexes for certain constraints, such as UNIQUE constraints on email addresses, usernames, and session token hashes.

---

## 6. Database connection management

Database connections are managed through the `src/database/connection.py` module.

### 6.1 Database location

The project root is determined dynamically:

```python
PROJECT_ROOT = Path(__file__).resolve().parents[2]
```

The database directory is defined relative to the project root:

```python
DATABASE_DIR = PROJECT_ROOT / "data"
DATABASE_DIR.mkdir(parents=True, exist_ok=True)

DATABASE_PATH = DATABASE_DIR / "petcare.db"
```

This approach ensures that the database location is based on the project structure rather than a hard-coded absolute path.

The resulting database location is:

```text
data/petcare.db
```

The data directory is created automatically if it does not already exist.

### 6.2 Creating database connections

All SQLite connections are created through the `get_connection()` function:

```python
def get_connection():
    """Create and return a SQLite database connection."""
    connection = sqlite3.connect(DATABASE_PATH)

    # Enable foreign-key enforcement
    connection.execute("PRAGMA foreign_keys = ON")

    return connection
```

Using a shared connection function provides a single consistent method for accessing the database.

### 6.3 Managed connections

The `managed_connection()` context manager provides connection cleanup:

```python
@contextmanager
def managed_connection():
    """Provide a database connection and ensure it is closed."""
    connection = get_connection()

    try:
        yield connection
    finally:
        connection.close()
```

Database services use this context manager to ensure that connections are closed even if an error occurs during an operation.

Database changes are committed explicitly by the relevant service or schema function using `connection.commit()`.

---

## 7. Database schema initialization and migration

The database schema is managed in:

`src/database/schema.py`

The module contains two main functions:

1. `create_tables()`
2. `migrate_conversations()`

### 7.1 Creating database tables

The `create_tables()` function creates the seven database tables using `CREATE TABLE IF NOT EXISTS`.

The function creates:

- `conversations`
- `messages`
- `tool_execution_logs`
- `users`
- `auth_sessions`
- `pets`
- `recommendation_profiles`

The use of:

```sql
CREATE TABLE IF NOT EXISTS
```

means that running the initialization function repeatedly does not recreate or delete existing tables.

After the table creation statements have completed, the changes are saved using:

```python
connection.commit()
```

### 7.2 Conversations table migration

The conversations table originally existed without a `user_id` column.

To preserve existing conversation records while extending the database for registered users, the `migrate_conversations()` function checks the current table structure:

```python
columns = connection.execute(
    "PRAGMA table_info(conversations)"
).fetchall()

column_names = [column[1] for column in columns]
```

The migration then checks whether `user_id` already exists.

If the column is missing, it is added using:

```sql
ALTER TABLE conversations
ADD COLUMN user_id INTEGER
REFERENCES users(id)
ON DELETE CASCADE
```

This approach preserves existing conversation records while allowing registered users to be associated with conversations.

If the column already exists, the migration is skipped.

### 7.3 Idempotent migration behaviour

The migration checks whether the `user_id` column exists before attempting to add it:

```python
if "user_id" not in column_names:
```

This prevents SQLite from attempting to add the same column repeatedly.

The migration therefore produces one of two outcomes:

- **Migration successful:** `user_id` was missing and was added.
- **Migration skipped:** `user_id` already existed.

### 7.4 Conversation indexes

After the migration check, two indexes are created:

```sql
CREATE INDEX IF NOT EXISTS idx_conversations_user_updated
ON conversations(user_id, updated_at DESC);

CREATE INDEX IF NOT EXISTS idx_conversations_session_updated
ON conversations(session_id, updated_at DESC);
```

The indexes are created after the `user_id` migration because the first index depends on the `user_id` column existing.

### 7.5 Schema initialization sequence

When `schema.py` is executed directly, the following sequence runs:

```python
if __name__ == "__main__":
    create_tables()
    migrate_conversations()
```

The initialization process follows this order:

```text
1. Create database tables if they do not exist
                 ↓
2. Check conversations table structure
                 ↓
3. Add user_id if required
                 ↓
4. Create or verify conversation indexes
                 ↓
5. Commit database changes
```

The `auth_sessions` table is included in `create_tables()`, so it is created if it does not already exist.

### 7.6 Development migration approach

The current migration approach is appropriate for the project's current development stage and relatively small number of schema changes.

As the application grows and additional schema changes are introduced, a more structured migration system could be considered.

---

## 8. Database services

Database operations are separated into service modules to keep database access organised and reusable.

### 8.1 User service

The `user_service.py` module provides functions for:

- Creating a user account record.
- Retrieving a user by email.
- Retrieving a user by username.

The service stores the supplied password hash rather than handling password hashing itself. Password hashing and registration validation belong to the authentication layer.

### 8.2 Pets service

The `pets_service.py` module provides functions for:

- Saving a pet profile.
- Retrieving all pets belonging to a user.
- Updating a pet profile.
- Deleting a pet profile.

Update and delete operations check both `pet_id` and `user_id`. This ensures that a user can only modify or delete a pet associated with their account.

### 8.3 Recommendation service

The `recommendation_service.py` module provides functions for:

- Saving a recommendation profile.
- Updating an existing recommendation profile.
- Retrieving a user's recommendation profile.

The service uses the unique `user_id` constraint and SQLite's `ON CONFLICT` clause to update an existing profile instead of creating duplicate profiles.

### 8.4 Conversation and tool execution service

The `database_service.py` module manages conversation-related records.

Its responsibilities include:

- Creating conversations.
- Saving and retrieving messages.
- Saving and retrieving tool execution logs.
- Retrieving a registered user's conversations.
- Retrieving a conversation belonging to a specific user.
- Renaming and deleting registered-user conversations.
- Deleting guest conversations belonging to a specific application session.
- Transferring guest conversations to a registered user.

This separation allows the application and Groq agent to use database operations without directly implementing SQL queries throughout the application.

---

## 9. JSON serialization

SQLite does not have a dedicated JSON column type in the current database schema. Instead, tool execution arguments and results are stored as JSON-formatted strings in `TEXT` columns.

The `database_service.py` module handles serialization and deserialization using Python's built-in `json` module.

- **Serialization:** `json.dumps()` converts Python dictionaries and lists into JSON strings before they are stored.
- **Deserialization:** `json.loads()` converts retrieved JSON strings back into Python objects.

The process is:

```text
Python dictionary/list
        |
        v
    json.dumps()
        |
        v
    JSON string
        |
        v
  SQLite TEXT column
        |
        v
    json.loads()
        |
        v
Python dictionary/list
```

If an argument or result is `None`, the corresponding database column stores `NULL` instead of a JSON string.

This approach allows tool execution arguments and results to be stored in a flexible format while preserving their structured data when retrieved.

---

## 10. Current limitations

The current database implementation has a deliberately limited scope.

1. **Basic migration approach:** Database schema changes are handled through explicit migration functions. A dedicated migration management system has not been introduced.
2. **SQLite scalability:** SQLite is suitable for the current project requirements. A larger deployment with many concurrent users may require a server-based database system.
3. **No dedicated tool-result table:** Tool arguments and results are stored as JSON text in the execution log table.
4. **Session cleanup:** Expired authentication sessions are rejected during validation, but the current session service does not automatically delete expired session records.
5. **Limited indexing:** Only two explicit conversation indexes are currently created. Additional indexes may be useful if query volume increases.

---

## 11. Future improvements

The following improvements may be considered as the project evolves:

1. **Database migration management:** Introduce a dedicated migration tool if the schema becomes more complex and requires multiple versioned migrations.
2. **Data retention and cleanup:** Define a policy for removing expired authentication sessions and managing older tool execution logs.
3. **Additional testing:** Extend database tests to cover timestamp updates, migration scenarios, and authentication-related database operations.
4. **Database scalability:** Consider migrating to a server-based database, such as PostgreSQL, if the application requires greater concurrency or supports a larger number of users.
5. **Index optimisation:** Add indexes for frequently used queries if performance testing identifies a need.

These improvements are not required for the current development stage but may help maintain the database as the application grows.

---

## 12. Summary

The PetCare AI database uses SQLite to manage application data through seven tables: `users`, `auth_sessions`, `pets`, `recommendation_profiles`, `conversations`, `messages`, and `tool_execution_logs`.

The database supports registered-user data, persistent authentication session records, pet profiles, recommendation preferences, conversation history, and tool execution records.

Foreign-key relationships and cascading deletes help maintain data integrity, while indexes support conversation retrieval.

Database connections, schema initialization, migrations, and data operations are handled through dedicated modules and services.

Authentication workflows are implemented separately from the database layer and documented in [AUTHENTICATION_DOCUMENTATION.md](AUTHENTICATION_DOCUMENTATION.md).

The database implementation is also covered by automated tests, documented separately in [DATABASE_TESTING.md](DATABASE_TESTING.md).
