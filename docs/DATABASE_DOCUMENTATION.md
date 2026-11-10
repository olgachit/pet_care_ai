# PetCare AI — Database Documentation

**Database:** SQLite  
**Implementation:** Python (`sqlite3`)  
**Database file:** `data/petcare.db`  
**Scope:** Sprint 1 database implementation and Sprint 2 database extensions

---

## 1. Introduction

The PetCare AI database provides persistent storage for user accounts, pet profiles, recommendation preferences, conversations, chat messages, and AI tool execution records.

The database was initially introduced to preserve conversations, messages and tool execution records beyond individual Streamlit interactions. It has since been extended to support future registered-user functionality, including saved pet profiles and recommendation preferences.

The database has six main responsibilities:

1. Store user account information, including email addresses, optional usernames, and securely hashed passwords.
2. Store pet profiles associated with registered users.
3. Store recommendation preferences to support personalised pet recommendations.
4. Store conversation information for guest and registered-user sessions.
5. Persist user and assistant messages.
6. Record AI tool execution attempts, including their arguments, results, status, and errors.

SQLite was selected because it is lightweight, requires no separate database server, and integrates directly with Python.

The current database schema supports registered users and their associated data. However, the authentication and account-management workflows are separate application features and are not yet implemented.

---

## 2. Database architecture

The database implementation is separated into three Python modules.

```text
data/
└── petcare.db

src/
└── database/
    ├── __init__.py
    ├── connection.py
    ├── database_service.py
    └── schema.py
```

| File | Responsibility |
|---|---|
| `petcare.db` | Stores the persistent application data. |
| `connection.py` | Creates and configures SQLite database connections, including foreign key enforcement. |
| `database_service.py` | Provides functions for inserting and retrieving database records. |
| `schema.py` | Defines database tables, initializes the schema, and applies database migrations. |

### 2.1 Database architecture flow

```mermaid
flowchart TD
    A[Streamlit Application] --> B[Database Service]
    C[Groq Agent] --> B
    B --> D[Database Connection]
    D --> E[(SQLite Database)]

    E --> F[Users]
    E --> G[Pets]
    E --> H[Recommendation Profiles]
    E --> I[Conversations]
    E --> J[Messages]
    E --> K[Tool Execution Logs]
```

The Streamlit application uses the database service to manage conversations and messages, and to support future user and pet profile operations.

The Groq agent uses the database service to record tool execution attempts.

Both components access the SQLite database through the share connection module. The connection module also enables SQLite foreign key enforcement for each database connection.

The schema module creates the database tables and applies migrations when the database structure needs to be extended. For example, the conversations table was migrated to include an optional `user_id` column to support registered-user ownership while retaining guest conversations.

---

## 3. Entity Relationship Diagram

The database contains six entities:

- `users`
- `pets`
- `recommendation_profiles`
- `conversations`
- `messages`
- `tool_execution_logs`

### 3.1 ER diagram

```mermaid
erDiagram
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

    PETS {
        INTEGER id PK
        INTEGER user_id FK
        TEXT name
        TEXT species
        TEXT breed
        DATE date_of_birth
        BOOLEAN age_estimated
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

**Users → Pets (One-to-Many)**

One registered user can have multiple pet profiles.

Each pet belongs to exactly one user through `user_id`. A pet profile cannot exist without an associated user.

**Users → Recommendation Profiles (One-to-One, Optional)**

A registered user can have zero or one recommendation profile.

Each recommendation profile belongs to exactly one user. The unique constraint on `user_id` prevents a user from having multiple recommendation profiles.

**Users → Conversations (One-to-Many, Optional Ownership)**

A registered user can own multiple conversations.

The `user_id` column in the conversations table in nullable. This allows conversations to exist without a registered owner, supporting guest sessions.

A guest conversation has `user_id` = NULL, while a registered user's conversation is associated with their account. 

**Conversations → Messages (One-to-Many)**

One conversation can contain multiple messages.

Each message belongs to exactly one conversation through `conversation_id`.

For example:

```text
Conversation 1
    ├── User message
    ├── Assistant message
    ├── User message
    └── Assistant message
```

**Conversations → Tool Execution Logs (One-to-Many)**

One conversation can have multiple tool execution records.

Each tool execution log belongs to one conversation through `conversation_id`.

For example:

```text
Conversation 1
    ├── search_breeds_tool  → success
    ├── get_breed_info_tool → success
    └── unknown_tool        → unknown_tool
```

A tool execution does not need to produce a successful result to be recorded. Failed attempts are also stored.

> These relationships allow PetCare AI to maintain conversation history, associate saved data with registered users, and inspect AI tool execution activity.

---

## 4. Database table documentation

This section describes the six tables used in the PetCare AI database, including their columns, constraints, and relationships.

### 4.1 Users

The `users` table stores registered user account information. It provides the foundation for associating pet profiles, recommendation preferences, and conversations with individual accounts.

| Column | Data type | Constraint | Description |
|---|---|---|---|
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique user identifier. |
| `email` | TEXT | NOT NULLL, UNIQUE, COLLATE NOCASE | User's email address. Comparisons are case-insensitive. |
| `username` | TEXT | UNIQUE, COLLATE NOCASE | Optional username. Comparisons are case-insensitive. |
| `password_hash` | TEXT | NOT NULL | Stores the bcrypt password hash, never the plaintext password. |
| `created_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Account creation time. |
| `updated_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Last account update time. |

**Important design decisions:**

- Email is required and must be unique.
- Username is optional but must be unique when provided.
- Both email and username use case-insensitive uniqueness.
- Passwords must be hashed before storage.
- `updated_at` is maintained by the application when account information changes.

### 4.2 Pets

The `pets` table stores pet profiles belonging to registered users.

| Column | Data type | Constraint | Description |
|---|---|---|---|
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique pet identifier. |
| `user_id` | INTEGER | NOT NULL, FOREIGN KEY | Identifies the owner of the pet. |
| `name` | TEXT | NOT NULL | Pet's name. |
| `species` | TEXT | NOT NULL, CHECK | Pet species. Allowed values: dog or cat. |
| `breed` | TEXT | Nullable | Pet's breed, if known. |
| `date_of_birth` | DATE | Nullable | Pet's date of birth, if known. |
| `age_estimated` | BOOLEAN | DEFAULT FALSE | Indicates whether the pet's age is estimated. |
| `created_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Pet profile creation time. |
| `updated_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Last pet profile update time. |

**Important design decisions:**

- Each pet must belong to a registered user.
- One user can have multiple pets.
- Breed and date of birth are optional because the owner might not know these details.
- `age_estimated` distinguishes estimated age information from a known date of birth.
- Deleting a user also deletes their associated pet profiles.

### 4.3 Recommendation Profiles

The `recommendation_profiles` table stores a user's preferences for personalised pet recommendations.

| Column | Data type | Constraint | Description |
|---|---|---|---|
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique recommendation profile identifier. |
| `user_id` | INTEGER | NOT NULL, UNIQUE, FOREIGN KEY | Identifies the user who owns the profile. |
| `preferred_species` | TEXT | NOT NULL, CHECK | Preferred species: dog, cat, or both. |
| `home_type` | TEXT | NOT NULL, CHECK | Living environment: apartment or house. |
| `daily_care_time` | TEXT | NOT NULL, CHECK | Available daily care time: under_30, 30_60, or over_60.|
| `has_children` | BOOLEAN | NOT NULL, CHECK | Indicates whether children live in the household. |
| `has_other_pets` | BOOLEAN | NOT NULL, CHECK | Indicates whether other pets are present. |
| `experience_level` | TEXT | NOT NULL, CHECK | Pet ownership experience: first_time, some_experience, or experienced. |
| `created_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Profile creation time. |
| `updated_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Last profile update time. |

**Important design decisions:**

- Each user can have at most one recommendation profile.
- A recommendation profile is optional; users do not need to complete it immediately.
- The CHECK constraints restrict preference values to predefined options.
- Preference information can be updated without creating another profile.
- Additional details, such as yard size, can be collected conversationally without necessarily being stored in this table.

### 4.4 Conversations

The `conversations` table stores individual chat sessions between users and the PetCare AI assistant.

| Column | Data type | Constraint | Description |
|---|---|---|---|
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique conversation identifier. |
| `session_id` | TEXT | NOT NULL | Identifies the application session associated with the conversation. |
| `user_id` | INTEGER | FOREIGN KEY, NULLABLE | Identifies the registered owner, if applicable.|
| `title` | TEXT | Nullable | Conversation title. |
| `created_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Conversation creation time. |
| `updated_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Last activity update time. |

**Important design decisions:**

- `session_id` identifies the active application session.
- `user_id` is nullable to support both guest and registered-user conversations.
- Guest conversations have `user_id = NULL`.
- Registered-user conversations are associated with the account through `user_id`.
- Existing conversations can be associated with a user after successful authentication.
- `updated_at` is maintained by the application when conversation activity changes.

The `user_id` column was added through a database migration rather than modifying the original table directly. This allowed the existing conversation data to be retained.

### 4.5 Messages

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
- Messages are stored separately from conversations to maintain a clear **one-to-many** relationship.
- Deleting a conversation also deletes its associated messages.

### 4.6 Tool execution logs

The `tool_execution_logs` table records AI tool execution attempts. It supports debugging, monitoring, and evaluation of the assistant's tool-calling behaviour.

| Column | Data type | Constraint | Description |
|---|---|---|---|
| `id` | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique execution log identifier. |
| `conversation_id` | INTEGER | NOT NULL, FOREIGN KEY | References `conversations.id`. |
| `tool_name` | TEXT | NOT NULL | Name of the executed tool. |
| `arguments` | TEXT | Nullable | Tool input arguments, stored as serialized text. |
| `result` | TEXT | Nullable | Tool execution result, stored as serialized text. |
| `status` | TEXT | NOT NULL | Execution status. |
| `error_message` | TEXT | Nullable | Error details when execution fails. |
| `execution_time_ms` | INTEGER | Nullable | Tool execution duration in milliseconds. |
| `created_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Tool execution timestamp. |

**Important design decisions:**

- Each execution log belongs to one conversation.
- Both successful and failed tool executions can be recorded.
- Arguments and results are stored as serialized text, allowing structured data to be preserved.
- Error messages and execution duration help identify and investigate tool failures.
- Deleting a conversation also deletes its associated tool execution logs.

---

## 5. Primary keys, foreign keys and indexes

This section explains how the database maintains relationships between tables and protects data integrity.

### 5.1 Primary keys

Every table has an `id` column defined as its primary key.

The primary key:

- Uniquely identifies each record.
- Prevents duplicate identifiers.
- Allows records to be referenced by other tables.
- Uses `INTEGER PRIMARY KEY AUTOINCREMENT` to generate identifiers automatically.

For example, each user has a unique `users.id`, and the `user_id` columns in related tables reference that identifier.

### 5.2 Foreign keys

Foreign keys establish relationships between tables and ensure that referenced records exist.

PetCare AI uses the following foreign key relationships:

|Child table| Foreign key| Referenced table| Referenced column |
|-----------|------------|-----------------|-------------------|
| pets | user_id | users | id |
| recommendation_profiles | user_id | users | id |
| conversations | user_id | users | id | 
| messages | conversation_id | conversations | id | 
| tool_execution_logs | conversation_id | conversations | id | 

These relationships prevent records from referencing non-existent users or conversations.

The `conversations.user_id` foreign key is nullable because guest conversations do not have a registered account associated with them.

### 5.3 Cascading deletes

The database uses `ON DELETE CASCADE` for its foreign key relationships.

This means that when a parent record is deleted, its associated child records are automatically deleted.

The cascading relationships are:

| Parent table | Child table | Behaviour | 
|--------------|-------------|-----------|
| users | pets | Deleting a user deletes their pet profiles. | 
| users | recommendation_profiles | Deleting a user deletes their recommendation profile. | 
| users | conversations | Deleting a user deletes their associated conversations. | 
| conversations | messages | Deleting a conversation deletes its messages. | 
| conversations | tool_execution_logs | Deleting a conversation deletes its tool execution logs. | 

For example, deleting a registered user removes their associated pets, recommendation profile, conversations, messages, and tool execution logs.

Guest conversations are not affected by deleting a registered user because they have no associated `user_id`.

### 5.4 Foreign key enforcement

SQLite does not enable foreign key enforcement automatically for every connection. Therefore, the connection module explicitly enables it:

```python
connection.execute("PRAGMA foreign_keys = ON")
```

This setting is applied whenever `get_connection()` creates a new database connection.

Without this setting, SQLite might allow records that violate the defined foreign key relationships.

### 5.5 Database indexes

Indexes improve query performance by helping SQLite locate records without scanning the entire table.

PetCare AI currently creates two indexes on the conversations table.

**Index 1: User conversation retrieval**
```sql
CREATE INDEX IF NOT EXISTS idx_conversations_user_updated
ON conversations(user_id, updated_at DESC);
```

This index supports retrieving a registered user's conversations, ordered by the most recently updated conversation.

**Index 2: Guest session conversation retrieval**
```
```sql
CREATE INDEX IF NOT EXISTS idx_conversations_session_updated
ON conversations(session_id, updated_at DESC);
```

This index supports retrieving conversations associated with a particular application session, ordered by their latest activity.

The `updated_at` DESC ordering places the most recently updated conversations first, which is useful for displaying recent conversations in the application.

Both indexes use `CREATE INDEX IF NOT EXISTS`, so running database initialization multiple times does not create duplicate indexes.

These are non-unique indexes. They improve retrieval performance but do not enforce uniqueness.

SQLite also automatically creates internal indexes for certain constraints, such as UNIQUE constraints on email addresses and usernames.

---

## 6. Database connection management

Database connections are managed through the `src/database/connection.py` module.

### 6.1 Database location

The project root is determined dynamically:
```python
PROJECT_ROOT = Path(__file__).resolve().parents[2]
```

The database directory is then defined relative to the project root:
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

### 6.3 Foreign key enforcement

Foreign key enforcement is explicitly enabled for every new database connection:
```python
connection.execute("PRAGMA foreign_keys = ON")
```

This is necessary because SQLite does not automatically enforce foreign key constraints for every connection.

Enabling foreign keys ensures that:

- Child records cannot reference non-existent parent records.
- ON DELETE CASCADE behaviour is enforced.
- Database relationships behave consistently across application components.

Because `get_connection()` is used throughout the database implementation, every connection created through this module receives the same foreign key configuration.

### 6.4 Connection cleanup

Database connections are closed using try/finally blocks.

Example:
```python
connection = get_connection()

try:
    # Database operations
    pass
finally:
    connection.close()
```

This ensures that connections are closed even if an error occurs during a database operation.

The same approach is used in the schema initialization and migration functions.

---

## 7. Database schema initialization and migration

The database schema is managed in:

[src/database/schema.py](/src/database/schema.py)

The module contains two main functions:

1. create_tables()
2. migrate_conversations()

### 7.1 Creating database tables

The `create_tables()` function creates the database tables using `CREATE TABLE IF NOT EXISTS`.

The function creates the following tables:

- conversations
- messages
- tool_execution_logs
- users
- pets
- recommendation_profiles

The use of:
```sql
CREATE TABLE IF NOT EXISTS
```
means that running the initialization function repeatedly does not recreate or delete existing tables.

After the table creation statements have completed, the changes are saved using:
```python
connection.commit()
```

The connection is then closed in the finally block.

### 7.2 Conversations table migration

The conversations table originally existed without a `user_id` column.

To preserve existing conversation records while extending the database for registered users, the `migrate_conversations()` function checks the current table structure:
```python
columns = connection.execute("""
    PRAGMA table_info(conversations)
""").fetchall()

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

This approach preserves the existing conversation records while allowing registered users to be associated with conversations.

If the column already exists, the migration is skipped.

### 7.3 Idempotent migration behaviour

The migration can safely run multiple times.

It checks whether the `user_id` column exists before attempting to add it:
```python
if "user_id" not in column_names:
```

This prevents SQLite from attempting to add the same column repeatedly.

The migration therefore produces one of two outcomes:

- **Migration successful**: `user_id` was missing and was added.
- **Migration skipped**: `user_id` already existed.

### 7.4 Conversation indexes

After the migration check, two indexes are created:
```sql
CREATE INDEX IF NOT EXISTS idx_conversations_user_updated
ON conversations(user_id, updated_at DESC)

CREATE INDEX IF NOT EXISTS idx_conversations_session_updated
ON conversations(session_id, updated_at DESC)
```

The indexes are created after the `user_id` migration because the first index depends on the `user_id` column existing.

`CREATE INDEX IF NOT EXISTS` allows the initialization process to run repeatedly without producing duplicate-index errors.

### 7.5 Schema initialization sequence

When `schema.py` is executed directly, the following sequence runs:
```python
if __name__ == "__main__":
    create_tables()
    migrate_conversations()
```

The initialization process therefore follows this order:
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

This order ensures that the users table exists before the conversations migration references it and that `user_id` exists before the user-conversation index is created.

### 7.6 Development migration note

The current migration approach is appropriate for the project's current development stage and small number of schema changes.

As the application grows and additional schema changes are introduced, a more structured migration system could be considered. For the current PetCare AI implementation, the explicit migration function provides a clear and understandable way to preserve existing data while extending the database schema.

---

## 8. JSON Serialization

SQLite does not have a dedicated JSON column type in the current database schema. Instead, tool execution arguments and results are stored as JSON-formatted strings in `TEXT` columns.

The `database_service.py` module handles serialization and deserialization using Python's built-in `json` module:

- **Serialization:** `json.dumps()` converts Python dictionaries and lists into JSON strings before they are stored in the database.
- **Deserialization:** `json.loads()` converts the retrieved JSON strings back into Python objects.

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

This approach allows tool execution arguments and results to be stored in a flexible format while preserving their structured data when retrieved.

If an argument or result is `None`, the corresponding database column stores `NULL` instead of a JSON string.

## 9. Current limitations

The current Sprint 1 database implementation has a deliberately limited scope.

1. **Basic migration approach:** Database schema changes are currently handled through explicit migration functions. A dedicated migration management system has not been introduced.
2. **SQLite scalability:** SQLite is suitable for the current development stage and project requirements. However, a larger deployment with many concurrent users may require a server-based database system.
3. **No dedicated tool-result table:** Tool arguments and results are stored as JSON text in the execution log table.

## 10. Future Improvements

The following improvements may be considered as the project evolves:

1. **Database migration management:** Introduce a dedicated migration tool if the database schema becomes more complex and requires multiple versioned migrations.
2. **Data retention and cleanup:** Define a policy for managing older tool execution logs and removing unnecessary records over time.
3. **Additional testing:** Extend database tests to cover timestamp updates, migration scenarios, and future authentication-related database operations.
4. **Database scalability:** Consider migrating to a server-based database, such as PostgreSQL, if the application requires greater concurrency or supports a larger number of users.

These improvements are not required for the current development stage but may help maintain the database as the application grows.

## 11. Summary

The PetCare AI database uses SQLite to manage application data through six tables: `users`, `pets`, `recommendation_profiles`, `conversations`, `messages`, and `tool_execution_logs`.

The database supports user accounts, pet information, recommendation preferences, conversation history, and tool execution records. Foreign-key relationships and cascading deletion help maintain data integrity, while indexes improve conversation retrieval.

Database connections, schema initialization, and migrations are handled through dedicated modules. The database schema has also been verified through automated tests, documented separately in [DATABASE_TESTING Document](/docs/DATABASE_TESTING.md).

The current implementation provides a foundation for the application's ongoing development, with authentication workflows and further database improvements remaining as future work.
