import argparse
import sqlite3
from pathlib import Path


def promote_admin(email: str, database_path: str) -> int:
    """Promote an existing local user to admin in the SQLite demo database."""
    db_path = Path(database_path)
    if not db_path.exists():
        raise SystemExit(f"Database not found: {db_path}")

    with sqlite3.connect(db_path) as connection:
        cursor = connection.execute(
            "UPDATE users SET role = ? WHERE email = ?",
            ("admin", email.strip().lower()),
        )
        connection.commit()
        if cursor.rowcount == 0:
            raise SystemExit(
                f"No user found for {email}. Register the user first, then rerun this command."
            )

        row = connection.execute(
            "SELECT email, role FROM users WHERE email = ?",
            (email.strip().lower(),),
        ).fetchone()

    print(f"Promoted {row[0]} to {row[1]}. Log out and log in again.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Promote an existing local user to admin for demo/testing."
    )
    parser.add_argument("email", help="User email to promote")
    parser.add_argument(
        "--database",
        default="data/edtut.sqlite3",
        help="SQLite database path. Defaults to data/edtut.sqlite3",
    )
    args = parser.parse_args()
    return promote_admin(email=args.email, database_path=args.database)


if __name__ == "__main__":
    raise SystemExit(main())
