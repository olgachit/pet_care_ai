# PetCare AI — Database Documentation

**Database:** SQLite  
**Implementation:** Python (`sqlite3`)  
**Database file:** `data/petcare.db`  
**Scope:** Sprint 1 database implementation

---

## 1. Introduction

The PetCare AI database provides persistent storage for conversations, chat messages, and AI tool execution records.

The database was introduced to ensure that important application activities are not lost when a Streamlit session ends. It also provides a way to inspect and evaluate AI agent behaviour, including successful tool executions and execution failures.

The database has three main responsibilities:

1. Store conversation information.
2. Persist user and assistant messages.
3. Record AI tool execution attempts, including their arguments, results, status, and errors.

SQLite was selected because it is lightweight, requires no separate database server, and integrates directly with Python.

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
| `connection.py` | Creates and configures SQLite database connections. |
| `database_service.py` | Provides functions for inserting and retrieving database records. |
| `schema.py` | Defines and creates the database tables. |

### 2.1 Database architecture flow

```mermaid
flowchart TD
    A[Streamlit Application] --> B[Database Service]
    C[Groq Agent] --> B
    B --> D[Database Connection]
    D --> E[(SQLite Database)]
    E --> F[Conversations]
    E --> G[Messages]
    E --> H[Tool Execution Logs]
```

The Streamlit application uses the database service to create conversations and save messages.

The Groq agent uses the database service to record tool execution attempts.

Both components use the same connection module to access the SQLite database.

## 3. Entity Relationship Diagram

The database contains three entities:

- `conversations`
- `messages`
- `tool_execution_logs`

### 3.1 ER diagram

```mermaid
erDiagram
    CONVERSATIONS ||--o{ MESSAGES : contains
    CONVERSATIONS ||--o{ TOOL_EXECUTION_LOGS : records

    CONVERSATIONS {
        INTEGER id PK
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

## 4. Table documentation

### 4.1 Conversations table

The `conversations` table stores information about individual chat sessions.

| Column | Data type | Constraint | Description |
|---|---|---|---|
| `id` | INTEGER | Primary Key, Auto Increment | Unique conversation identifier. |
| `session_id` | TEXT | NOT NULL | Identifies the application session. |
| `title` | TEXT | Optional | Conversation title. |
| `created_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Conversation creation time. |
| `updated_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Last activity update time. |

**Purpose:**

The table provides a parent record for messages and tool execution logs.

The `session_id` connects a conversation to the application's session context, while the database-generated `id` is used by other tables as a foreign key.

### 4.2 Messages table

The `messages` table stores the conversation history.

| Column | Data type | Constraint | Description |
|---|---|---|---|
| `id` | INTEGER | Primary Key, Auto Increment | Unique message identifier. |
| `conversation_id` | INTEGER | Foreign Key, NOT NULL | References `conversations.id`. |
| `role` | TEXT | NOT NULL | Identifies the message sender. |
| `content` | TEXT | NOT NULL | Stores the message content. |
| `created_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Message creation time. |

**Message roles:**

- `user` — a message submitted by the user.
- `assistant` — a response generated by the AI assistant.

**Purpose:**

Messages are associated with conversations using `conversation_id`.

This makes it possible to retrieve the complete message history belonging to a particular conversation.

### 4.3 Tool execution logs table

The `tool_execution_logs` table records tool execution attempts made by the AI agent.

| Column | Data type | Constraint | Description |
|---|---|---|---|
| `id` | INTEGER | Primary Key, Auto Increment | Unique execution log identifier. |
| `conversation_id` | INTEGER | Foreign Key, NOT NULL | References `conversations.id`. |
| `tool_name` | TEXT | NOT NULL | Name of the requested tool. |
| `arguments` | TEXT | Optional | JSON-serialized tool arguments. |
| `result` | TEXT | Optional | JSON-serialized execution result. |
| `status` | TEXT | NOT NULL | Execution outcome. |
| `error_message` | TEXT | Optional | Details of an execution error. |
| `execution_time_ms` | INTEGER | Optional | Execution duration in milliseconds. |
| `created_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Execution record creation time. |

**Purpose:**

This table supports monitoring and evaluation of AI tool usage.

It records successful executions as well as failed attempts, allowing developers to understand what happened during an agent interaction.

## 5. Primary keys and foreign keys

### 5.1 Primary keys

Each table has its own primary key:

- `conversations.id`
- `messages.id`
- `tool_execution_logs.id`

The primary keys uniquely identify individual records.

SQLite automatically generates these identifiers using `AUTOINCREMENT`.

### 5.2 Foreign keys

Two foreign-key relationships are implemented:

```text
messages.conversation_id
    → conversations.id

tool_execution_logs.conversation_id
    → conversations.id
```

These relationships ensure that messages and tool execution logs reference existing conversations.

### 5.3 Referential integrity

Foreign-key enforcement is enabled in `connection.py`:

```python
connection.execute("PRAGMA foreign_keys = ON")
```

This is important because SQLite does not enforce foreign keys by default unless they are enabled for each connection.

### 5.4 Cascading deletion

Both foreign keys use:

```sql
ON DELETE CASCADE
```

This means that deleting a conversation also deletes its associated messages and tool execution logs.

```mermaid
flowchart TD
    A[Delete Conversation] --> B[SQLite checks foreign keys]
    B --> C[Delete associated messages]
    B --> D[Delete associated tool logs]
    C --> E[Conversation data removed]
    D --> E
```

This prevents orphaned records from remaining after a conversation is deleted.

## 6. Database connection implementation

File: `src/database/connection.py`

The connection module is responsible for locating the database file and creating database connections.

### Main responsibilities

1. Locate the project root.
2. Create the `data` directory if it does not exist.
3. Define the SQLite database path.
4. Open a database connection.
5. Enable foreign-key enforcement.

### Implementation

```python
import sqlite3
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATABASE_DIR = PROJECT_ROOT / "data"
DATABASE_DIR.mkdir(parents=True, exist_ok=True)

DATABASE_PATH = DATABASE_DIR / "petcare.db"


def get_connection():
    """Create and return a SQLite database connection."""
    connection = sqlite3.connect(DATABASE_PATH)

    connection.execute("PRAGMA foreign_keys = ON")

    return connection
```

### Database path resolution

`Path(__file__).resolve().parents[2]` locates the project root relative to the current Python file.

The database is stored at:

```text
project_root/data/petcare.db
```

Using a project-relative path avoids relying on the terminal's current working directory.

## 7. Database schema implementation

File: `src/database/schema.py`

The schema module defines the structure of the database.

Its main function is:

```python
create_tables()
```

This function creates the three database tables if they do not already exist.

The SQL statements use:

```sql
CREATE TABLE IF NOT EXISTS
```

This prevents the application from attempting to recreate existing tables whenever schema initialization runs.

The function commits the database changes and closes the connection in a `finally` block.

### Schema creation flow

```mermaid
flowchart TD
    A[Application initializes database] --> B[create_tables]
    B --> C[get_connection]
    C --> D[Create conversations table]
    D --> E[Create messages table]
    E --> F[Create tool_execution_logs table]
    F --> G[Commit changes]
    G --> H[Close connection]
```

## 8. Database service implementation

File: `src/database/database_service.py`

The database service contains the functions used by other application components.

It separates database operations from the Streamlit interface and AI agent logic.

### 8.1 create_conversation()

**Purpose:** Creates a new conversation record.

```python
create_conversation(session_id, title=None)
```

Parameters:

| Parameter | Description |
|---|---|
| `session_id` | Application session identifier. |
| `title` | Optional conversation title. |

Returns the newly generated conversation ID.

The ID is later used when saving messages and tool execution logs.

### 8.2 save_message()

**Purpose:** Saves a user or assistant message.

```python
save_message(conversation_id, role, content)
```

Parameters:

| Parameter | Description |
|---|---|
| `conversation_id` | Parent conversation ID. |
| `role` | `user` or `assistant`. |
| `content` | Message text. |

The function inserts the message into the `messages` table and updates the parent conversation's `updated_at` timestamp.

It returns the newly generated message ID.

### 8.3 get_messages()

**Purpose:** Retrieves messages belonging to a conversation.

```python
get_messages(conversation_id)
```

The function selects messages associated with the specified conversation and orders them by creation time and ID.

This supports displaying the conversation history in the correct order.

### 8.4 save_tool_execution()

**Purpose:** Saves a tool execution attempt.

```python
save_tool_execution(
    conversation_id,
    tool_name,
    arguments=None,
    result=None,
    status="success",
    error_message=None,
    execution_time_ms=None
)
```

Parameters:

| Parameter | Description |
|---|---|
| `conversation_id` | Conversation associated with the tool call. |
| `tool_name` | Name of the executed or requested tool. |
| `arguments` | Tool input arguments. |
| `result` | Tool output, if available. |
| `status` | Execution status. |
| `error_message` | Error information, if applicable. |
| `execution_time_ms` | Execution duration in milliseconds. |

The function serializes arguments and results into JSON strings before storing them in SQLite.

It also updates the conversation's `updated_at` timestamp.

### 8.5 get_tool_execution_logs()

**Purpose:** Retrieves tool execution records for a conversation.

```python
get_tool_execution_logs(conversation_id)
```

The function retrieves the records and converts the stored JSON strings back into Python dictionaries using `json.loads()`.

This makes the returned arguments and results easier to inspect and use in Python.

## 9. JSON serialization

SQLite does not have a dedicated JSON column type in this implementation.

Therefore, tool arguments and results are stored as JSON-formatted strings in TEXT columns.

### Example Python data

```python
arguments = {
    "species": "dog",
    "name": "Labrador Retriever"
}

result = {
    "breed": "Labrador Retriever",
    "temperament": "Friendly"
}
```

### Storage representation

```json
{
    "species": "dog",
    "name": "Labrador Retriever"
}
```

### Serialization flow

```mermaid
flowchart TD
    A[Python dictionary] --> B[json.dumps]
    B --> C[JSON string]
    C --> D[(SQLite TEXT column)]
    D --> E[Retrieve JSON string]
    E --> F[json.loads]
    F --> G[Python dictionary]
```

This approach allows structured tool inputs and outputs to be persisted without introducing additional database tables.

## 10. Tool execution logging and error handling

Tool execution logging is integrated into the Groq agent.

The agent attempts to execute requested tools and records their outcomes.

### 10.1 Successful tool execution

When a tool executes successfully:

1. The agent identifies the requested tool.
2. It validates the arguments through the registered tool.
3. The tool executes.
4. The execution result is captured.
5. Execution time is calculated.
6. The result and status are saved in the database.

```mermaid
flowchart TD
    A[Agent receives tool request] --> B[Check tool registry]
    B --> C[Validate arguments]
    C --> D[Execute tool]
    D --> E[Capture result]
    E --> F[Calculate execution time]
    F --> G[Save execution log]
    G --> H[Return result to agent]
```

### 10.2 Failed tool execution

The system also records unsuccessful attempts.

Examples include:

- An unknown tool name.
- Invalid or missing arguments.
- An exception during tool execution.

```mermaid
flowchart TD
    A[Agent receives tool request] --> B{Tool registered?}
    B -- No --> C[unknown_tool]
    B -- Yes --> D{Arguments valid?}
    D -- No --> E[Validation or execution error]
    D -- Yes --> F[Execute tool]
    F --> G{Execution successful?}
    G -- No --> E
    G -- Yes --> H[success]
    C --> I[Save execution log]
    E --> I
    H --> I
```

### 10.3 Execution statuses

The current agent implementation uses the following statuses:

| Status | Meaning |
|---|---|
| `success` | Tool execution completed successfully. |
| `unknown_tool` | Requested tool is not present in the approved registry. |
| `invalid_arguments` | The supplied arguments are not in the expected dictionary format. |
| `tool_error` | Tool execution raised an exception, including argument-validation errors. |

An unsuccessful tool attempt is not discarded. Its status and error message are recorded when a conversation ID is available.

### 10.4 Execution time

Execution time is measured using Python's `time.perf_counter()`.

The elapsed time is converted to milliseconds and stored in `execution_time_ms`.

This provides useful information for comparing tool performance and identifying slow operations.

### 10.5 Database logging failure

The agent's logging integration is designed so that a database logging error does not unnecessarily stop the agent's normal execution flow.

This is important because application responses should not depend entirely on whether an optional logging operation succeeds.

## 11. Streamlit integration

The Streamlit interface uses the database service to maintain conversation history.

### Conversation initialization

When a new Streamlit session starts:

1. A unique session identifier is generated using `uuid`.
2. A new conversation is created.
3. The returned conversation ID is stored in `st.session_state`.
4. The initial assistant greeting is saved.

### Message persistence

When a user submits a message:

1. The message is added to the Streamlit chat history.
2. The user message is saved to SQLite.
3. The conversation context is passed to the Groq agent.
4. The assistant response is generated.
5. The assistant response is saved to SQLite.
6. The updated chat history is displayed.

### Streamlit and database flow

```mermaid
sequenceDiagram
    actor User
    participant UI as Streamlit UI
    participant DB as Database Service
    participant SQL as SQLite
    participant Agent as Groq Agent

    User->>UI: Submit message
    UI->>DB: create_conversation (if needed)
    DB->>SQL: Insert conversation
    SQL-->>DB: conversation_id
    DB-->>UI: conversation_id

    UI->>DB: save_message (user)
    DB->>SQL: Insert user message
    UI->>Agent: Send conversation context
    Agent->>DB: save_tool_execution (if tool requested)
    DB->>SQL: Insert tool execution log
    Agent-->>UI: Assistant response
    UI->>DB: save_message (assistant)
    DB->>SQL: Insert assistant message
    UI-->>User: Display response
```

The conversation ID is the key identifier connecting the UI, agent, messages, and tool execution logs.

## 12. Database testing

Automated database tests were implemented using Python's `unittest` framework.

The tests verify that the database service and agent logging integration behave as expected.

### 12.1 Test structure

```text
tests/
├── test_database.py
├── test_failed_tool.py
└── test_tool_failure.py
```

### 12.2 Automated test scenarios

| Test | Expected behaviour |
|---|---|
| `test_create_conversation` | A conversation is created and its data can be retrieved. |
| `test_save_user_message` | A user message is persisted correctly. |
| `test_save_assistant_message` | An assistant message is persisted correctly. |
| `test_save_successful_tool_execution` | Tool name, arguments, result, status, and execution time are stored correctly. |
| `test_unknown_tool_is_rejected_and_logged` | An unregistered tool is rejected and the attempt is recorded. |
| `test_missing_arguments_are_rejected_and_logged` | Missing required arguments produce a tool error that is recorded. |

### 12.3 Test database isolation

The automated tests use temporary SQLite databases.

Python's `tempfile.TemporaryDirectory` creates a temporary directory for each test.

`unittest.mock.patch` temporarily redirects the database path to the test database.

After each test:

1. The original database path is restored.
2. The temporary directory is cleaned up.
3. The real application database remains unchanged.

```mermaid
flowchart TD
    A[Test starts] --> B[Create temporary directory]
    B --> C[Redirect DATABASE_PATH]
    C --> D[Create database tables]
    D --> E[Execute test]
    E --> F[Verify results]
    F --> G[Restore original DATABASE_PATH]
    G --> H[Delete temporary database]
    H --> I[Test ends]
```

### 12.4 Test execution command

Run the complete test suite from the project root:

```bash
python -m unittest discover -s tests -v
```

### 12.5 Test results

The latest complete test run reported:

```text
Ran 6 tests in 0.166s

OK
```

All six automated tests passed.

This confirms that the implemented conversation, message, and tool execution database operations work under the tested scenarios.

## 13. Data integrity and design considerations

The current database design includes several measures to support data consistency.

| Design decision | Benefit |
|---|---|
| Primary keys | Uniquely identify database records. |
| Foreign keys | Connect messages and logs to valid conversations. |
| `ON DELETE CASCADE` | Prevent associated records from remaining after parent deletion. |
| Foreign-key enforcement | Ensures SQLite checks foreign-key relationships. |
| JSON serialization | Preserves structured tool arguments and results. |
| Automatic timestamps | Records creation and activity times. |
| Temporary test databases | Prevent automated tests from modifying real application data. |

### Important security consideration

Tool arguments and results should not contain API keys, credentials, or other unnecessary sensitive information.

Error messages should also be reviewed before being exposed to users.

## 14. Current limitations

The current Sprint 1 database implementation has a deliberately limited scope.

1. **No user authentication:** Conversations are currently associated with application sessions rather than authenticated user accounts.
2. **No conversation recovery interface:** The database can store and retrieve records, but the current UI does not provide a complete historical conversation browser.
3. **No conversation deletion interface:** Cascading deletion is defined at the database level, but a user-facing deletion workflow is not currently implemented.
4. **SQLite deployment limitations:** SQLite is suitable for the current project scope, but a larger multi-user deployment may require a server-based database.
5. **No dedicated tool-result table:** Tool arguments and results are stored as JSON text in the execution log table.

## 15. Future improvements

Possible improvements for later development stages include:

- Add a users table and authenticated user accounts.
- Associate conversations with individual users.
- Implement conversation history and recovery in the UI.
- Add conversation deletion and management.
- Add indexes for frequently queried foreign-key columns.
- Introduce database migration management.
- Add retention policies for old tool execution logs.
- Add more automated tests for foreign-key constraints, cascading deletion, and timestamp updates.

These improvements are future possibilities and are not part of the currently tested Sprint 1 implementation.

## 16. Summary

The PetCare AI database provides a persistent storage layer for the application's conversational and AI tool execution activities.

The implementation consists of three related tables:

- `conversations` stores chat session information.
- `messages` stores user and assistant messages.
- `tool_execution_logs` stores successful and unsuccessful AI tool execution attempts.

The database uses SQLite, Python's built-in `sqlite3` module, primary and foreign keys, cascading deletion, and JSON serialization.

The database service separates persistence operations from the application interface and AI agent.

The six automated tests currently pass, providing repeatable verification of the implemented database operations and error-logging behaviour.

**The database layer therefore provides the foundation for conversation persistence, tool execution traceability, and future evaluation of PetCare AI.**
