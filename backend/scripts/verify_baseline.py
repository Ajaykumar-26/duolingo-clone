import sqlite3
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATABASE_PATH = ROOT / "duolingo.db"


EXPECTED_COLUMNS = {
    "users": [
        ("id", "INTEGER", 1, None, True),
        ("username", "VARCHAR(50)", 1, None, False),
        ("email", "VARCHAR(255)", 1, None, False),
        ("password_hash", "VARCHAR(255)", 1, None, False),
        ("created_at", "DATETIME", 0, "CURRENT_TIMESTAMP", False),
    ],
    "user_stats": [
        ("id", "INTEGER", 1, None, True),
        ("user_id", "INTEGER", 1, None, False),
        ("xp", "INTEGER", 1, None, False),
        ("hearts", "INTEGER", 1, None, False),
        ("current_streak", "INTEGER", 1, None, False),
        ("total_completed_lessons", "INTEGER", 1, None, False),
        ("gems", "INTEGER", 1, None, False),
    ],
    "courses": [
        ("id", "INTEGER", 1, None, True),
        ("title", "VARCHAR(100)", 1, None, False),
        ("description", "TEXT", 0, None, False),
        ("source_language", "VARCHAR(50)", 1, None, False),
        ("target_language", "VARCHAR(50)", 1, None, False),
        ("is_active", "BOOLEAN", 1, None, False),
        ("created_at", "DATETIME", 0, "CURRENT_TIMESTAMP", False),
    ],
    "units": [
        ("id", "INTEGER", 1, None, True),
        ("title", "VARCHAR(100)", 1, None, False),
        ("description", "TEXT", 0, None, False),
        ("order", "INTEGER", 1, None, False),
        ("course_id", "INTEGER", 1, None, False),
    ],
    "skills": [
        ("id", "INTEGER", 1, None, True),
        ("title", "VARCHAR(100)", 1, None, False),
        ("description", "TEXT", 0, None, False),
        ("order", "INTEGER", 1, None, False),
        ("unit_id", "INTEGER", 1, None, False),
    ],
    "lessons": [
        ("id", "INTEGER", 1, None, True),
        ("title", "VARCHAR(100)", 1, None, False),
        ("order", "INTEGER", 1, None, False),
        ("skill_id", "INTEGER", 1, None, False),
    ],
    "exercises": [
        ("id", "INTEGER", 1, None, True),
        ("question", "TEXT", 1, None, False),
        ("exercise_type", "VARCHAR(50)", 1, None, False),
        ("options", "JSON", 0, None, False),
        ("correct_answer", "VARCHAR(255)", 1, None, False),
        ("explanation", "TEXT", 0, None, False),
        ("order", "INTEGER", 1, None, False),
        ("lesson_id", "INTEGER", 1, None, False),
    ],
}


EXPECTED_FOREIGN_KEYS = {
    "user_stats": [("user_id", "users", "id")],
    "units": [("course_id", "courses", "id")],
    "skills": [("unit_id", "units", "id")],
    "lessons": [("skill_id", "skills", "id")],
    "exercises": [("lesson_id", "lessons", "id")],
}


EXPECTED_INDEXES = {
    table: [f"ix_{table}_id"]
    for table in EXPECTED_COLUMNS
}
EXPECTED_INDEXES["users"] = ["ix_users_id"]
EXPECTED_INDEXES["user_stats"] = ["ix_user_stats_id"]

EXPECTED_UNIQUE_COLUMNS = {
    "users": [{"username"}, {"email"}],
    "user_stats": [{"user_id"}],
}


def normalized_default(value):
    if value is None:
        return None
    return value.strip("() ")


def verify():
    if not DATABASE_PATH.exists():
        return ["Database file is missing."]

    connection = sqlite3.connect(DATABASE_PATH)
    errors = []
    actual_tables = {
        row[0]
        for row in connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )
        if not row[0].startswith("sqlite_")
    }
    expected_tables = set(EXPECTED_COLUMNS)
    missing_tables = expected_tables - actual_tables
    step5_tables = {
        "alembic_version",
        "user_course_progress",
        "user_skill_progress",
        "user_lesson_progress",
    }
    unexpected_tables = actual_tables - expected_tables - step5_tables
    if missing_tables:
        errors.append(f"Missing baseline tables: {sorted(missing_tables)}")
    if unexpected_tables:
        errors.append(f"Unexpected baseline tables: {sorted(unexpected_tables)}")

    for table, expected_columns in EXPECTED_COLUMNS.items():
        if table not in actual_tables:
            continue

        actual_columns = list(connection.execute(f"PRAGMA table_info({table})"))
        actual_by_name = {
            row[1]: (row[2], row[3], normalized_default(row[4]), bool(row[5]))
            for row in actual_columns
        }

        if [row[1] for row in actual_columns] != [row[0] for row in expected_columns]:
            errors.append(
                f"{table}: column names or order differ "
                f"(actual={[row[1] for row in actual_columns]}, "
                f"expected={[row[0] for row in expected_columns]})"
            )

        for name, type_name, not_null, default, primary_key in expected_columns:
            if name not in actual_by_name:
                continue
            actual_type, actual_not_null, actual_default, actual_primary_key = actual_by_name[name]
            if actual_type != type_name:
                errors.append(
                    f"{table}.{name}: type differs (actual={actual_type}, expected={type_name})"
                )
            if bool(actual_not_null) != bool(not_null):
                errors.append(
                    f"{table}.{name}: not-null differs "
                    f"(actual={bool(actual_not_null)}, expected={bool(not_null)})"
                )
            if actual_default != default:
                errors.append(
                    f"{table}.{name}: default differs "
                    f"(actual={actual_default}, expected={default})"
                )
            if actual_primary_key != primary_key:
                errors.append(
                    f"{table}.{name}: primary-key differs "
                    f"(actual={actual_primary_key}, expected={primary_key})"
                )

        actual_foreign_keys = [
            (row[3], row[2], row[4])
            for row in connection.execute(f"PRAGMA foreign_key_list({table})")
        ]
        expected_foreign_keys = EXPECTED_FOREIGN_KEYS.get(table, [])
        if actual_foreign_keys != expected_foreign_keys:
            errors.append(
                f"{table}: foreign keys differ "
                f"(actual={actual_foreign_keys}, expected={expected_foreign_keys})"
            )

        actual_named_indexes = {
            row[1]
            for row in connection.execute(f"PRAGMA index_list({table})")
            if not row[1].startswith("sqlite_autoindex")
        }
        if actual_named_indexes != set(EXPECTED_INDEXES[table]):
            errors.append(
                f"{table}: indexes differ "
                f"(actual={sorted(actual_named_indexes)}, "
                f"expected={sorted(EXPECTED_INDEXES[table])})"
            )

        actual_unique_sets = set()
        for row in connection.execute(f"PRAGMA index_list({table})"):
            if row[2]:
                column_rows = list(connection.execute(f"PRAGMA index_info({row[1]})"))
                actual_unique_sets.add(frozenset(column[2] for column in column_rows))
        expected_unique_sets = {
            frozenset(columns)
            for columns in EXPECTED_UNIQUE_COLUMNS.get(table, [])
        }
        if actual_unique_sets != expected_unique_sets:
            errors.append(
                f"{table}: unique constraints differ "
                f"(actual={sorted(map(sorted, actual_unique_sets))}, "
                f"expected={sorted(map(sorted, expected_unique_sets))})"
            )

    connection.close()
    return errors


if __name__ == "__main__":
    verification_errors = verify()
    if verification_errors:
        print("Baseline schema verification failed:")
        for error in verification_errors:
            print(f"- {error}")
        sys.exit(1)

    print("Baseline schema verification passed.")
