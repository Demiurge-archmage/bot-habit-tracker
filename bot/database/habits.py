import aiosqlite

from aiogram.types import User


async def upsert_user(db: aiosqlite.Connection, tg_user: User) -> None:
    await db.execute(
        """INSERT INTO users (telegram_id, username, first_name)
           VALUES (?, ?, ?)
           ON CONFLICT(telegram_id) DO UPDATE SET
               username = excluded.username,
               first_name = excluded.first_name""",
        (tg_user.id, tg_user.username, tg_user.first_name),
    )
    await db.commit()


async def add_habit(
    db: aiosqlite.Connection, user_id: int, name: str, reminder_time: str
) -> int:
    cursor = await db.execute(
        "INSERT INTO habits (user_id, name, reminder_time) VALUES (?, ?, ?)",
        (user_id, name, reminder_time),
    )
    await db.commit()
    return cursor.lastrowid


async def get_user_habits(db: aiosqlite.Connection, user_id: int) -> list[aiosqlite.Row]:
    cursor = await db.execute(
        "SELECT id, name, reminder_time, created_at FROM habits "
        "WHERE user_id = ? AND is_active = 1 ORDER BY id",
        (user_id,),
    )
    return await cursor.fetchall()


async def mark_done(db: aiosqlite.Connection, habit_id: int, date: str) -> bool:
    cursor = await db.execute(
        "INSERT OR IGNORE INTO habit_logs (habit_id, date) VALUES (?, ?)",
        (habit_id, date),
    )
    await db.commit()
    return cursor.rowcount > 0


async def get_habit_log_dates(db: aiosqlite.Connection, habit_id: int) -> set[str]:
    cursor = await db.execute(
        "SELECT date FROM habit_logs WHERE habit_id = ?", (habit_id,)
    )
    rows = await cursor.fetchall()
    return {row["date"] for row in rows}


async def deactivate_habit(db: aiosqlite.Connection, habit_id: int, user_id: int) -> bool:
    cursor = await db.execute(
        "UPDATE habits SET is_active = 0 WHERE id = ? AND user_id = ?",
        (habit_id, user_id),
    )
    await db.commit()
    return cursor.rowcount > 0
