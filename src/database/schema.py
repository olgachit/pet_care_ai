from src.database.connection import managed_connection

def create_tables():
    """Create the PetCare AI database tables."""
    with managed_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                user_id INTEGER,
                title TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )        
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                
                FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS tool_execution_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id INTEGER NOT NULL,
                tool_name TEXT NOT NULL,
                arguments TEXT,
                result TEXT,
                status TEXT NOT NULL,
                error_message TEXT,
                execution_time_ms INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL COLLATE NOCASE UNIQUE,
            username TEXT COLLATE NOCASE UNIQUE,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS auth_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                token_hash TEXT NOT NULL UNIQUE,
                expires_at TIMESTAMP NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS pets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            species TEXT NOT NULL CHECK (species IN ('dog', 'cat')),
            sex TEXT DEFAULT 'not_set',
            breed TEXT,
            date_of_birth DATE,
            age_estimated BOOLEAN DEFAULT FALSE,
            weight_kg REAL,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS recommendation_profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL UNIQUE,
            preferred_species TEXT NOT NULL CHECK (preferred_species IN ('dog', 'cat', 'both')),
            home_type TEXT NOT NULL CHECK (home_type IN ('apartment', 'small_house', 'large_house')),
            daily_care_time TEXT NOT NULL CHECK (daily_care_time IN ('under_30', '30_60', 'over_60')),
            has_children BOOLEAN NOT NULL CHECK (has_children IN (0, 1)),
            has_other_pets BOOLEAN NOT NULL CHECK (has_other_pets IN (0, 1)),
            experience_level TEXT NOT NULL CHECK (experience_level IN ('first_time', 'some_experience', 'experienced')),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)

        connection.commit()
        print("PetCare AI database tables created successfully.")


def migrate_conversations():
    """Add user_id to existing conversations table and create indexes."""
    with managed_connection() as connection:
        columns = connection.execute(
            """
            PRAGMA table_info(conversations)
            """).fetchall()

        column_names = [column[1] for column in columns]

        if "user_id" not in column_names:
            connection.execute("""
                ALTER TABLE conversations
                ADD COLUMN user_id INTEGER
                REFERENCES users(id)
                ON DELETE CASCADE
            """)

        connection.execute("CREATE INDEX IF NOT EXISTS idx_conversations_user_updated ON conversations(user_id, updated_at DESC)")

        connection.execute("CREATE INDEX IF NOT EXISTS idx_conversations_session_updated ON conversations(session_id, updated_at DESC)")

        connection.commit()

def migrate_conversation_summaries():
    """Add persistent summary fields to conversations."""
    with managed_connection() as connection:
        columns = connection.execute(
            "PRAGMA table_info(conversations)"
        ).fetchall()

        column_names = [column[1] for column in columns]

        if "summary" not in column_names:
            connection.execute("""
                ALTER TABLE conversations
                ADD COLUMN summary TEXT
            """)

        if "summary_updated_at" not in column_names:
            connection.execute("""
                ALTER TABLE conversations
                ADD COLUMN summary_updated_at TIMESTAMP
            """)

        if "summary_through_message_id" not in column_names:
            connection.execute("""
                ALTER TABLE conversations
                ADD COLUMN summary_through_message_id INTEGER DEFAULT 0
            """)

        connection.commit()

if __name__ == "__main__":
    create_tables()
    migrate_conversations()
    migrate_conversation_summaries()
    