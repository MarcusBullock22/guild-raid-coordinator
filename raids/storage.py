import sqlite3

from .settings import DB


def connect():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON")
    return c


def init_db():
    with connect() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS profiles (
            user_id INTEGER PRIMARY KEY, class_name TEXT NOT NULL,
            spec TEXT NOT NULL, raid_role TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS raids (
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
            starts_at TEXT NOT NULL, capacity INTEGER NOT NULL,
            channel_id INTEGER, message_id INTEGER, creator_id INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS signups (
            raid_id INTEGER NOT NULL REFERENCES raids(id) ON DELETE CASCADE,
            user_id INTEGER NOT NULL, status TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            PRIMARY KEY (raid_id, user_id)
        );
        """)


def get_profile(user_id):
    with connect() as c:
        return c.execute(
            "SELECT * FROM profiles WHERE user_id=?", (user_id,)
        ).fetchone()


def get_raid(raid_id):
    with connect() as c:
        return c.execute("SELECT * FROM raids WHERE id=?", (raid_id,)).fetchone()


def get_signups(raid_id):
    with connect() as c:
        return c.execute(
            """SELECT s.*, p.class_name, p.spec, p.raid_role
          FROM signups s LEFT JOIN profiles p ON p.user_id=s.user_id
          WHERE s.raid_id=? ORDER BY s.updated_at, s.user_id""",
            (raid_id,),
        ).fetchall()
