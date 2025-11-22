import aiosqlite
from .log import sqlite_log

db_file = "data.db"
_con: aiosqlite.Connection | None = None

async def get_con() -> aiosqlite.Connection:
    global _con
    if _con is None:
        _con = await aiosqlite.connect(db_file)
        await _con.execute("PRAGMA journal_mode=WAL")
        await _con.execute("PRAGMA synchronous=NORMAL")
        sqlite_log.info("Database Connected")
    return _con

async def init_db() -> None:
    con = await get_con()
    await con.execute(
        "CREATE TABLE IF NOT EXISTS forwards("
        "id INTEGER PRIMARY KEY AUTOINCREMENT,"
        "user_id INTEGER NOT NULL UNIQUE,"
        "from_chat INTEGER NOT NULL,"
        "to_chat INTEGER NOT NULL UNIQUE)"
    )
    await con.execute(
        "CREATE TABLE IF NOT EXISTS users("
        "id INTEGER PRIMARY KEY AUTOINCREMENT,"
        "user_id INTEGER NOT NULL UNIQUE,"
        "name TEXT NOT NULL)"
    )
    await con.execute(
        "CREATE TABLE IF NOT EXISTS chats("
        "id INTEGER PRIMARY KEY AUTOINCREMENT,"
        "chat_id INTEGER NOT NULL UNIQUE,"
        "name TEXT NOT NULL)"
    )
    await con.commit()
    return

async def add_forward_to_db(user_id: int, from_chat: int, to_chat: int) -> None:
    con = await get_con()
    await con.execute(
        "INSERT OR IGNORE INTO forwards (user_id, from_chat, to_chat) VALUES (:user_id, :from_chat, :to_chat)",
        {"user_id": user_id, "from_chat": from_chat, "to_chat": to_chat}
    )
    await con.commit()
    sqlite_log.info(f"Add forward {user_id} {from_chat} -> {to_chat}")
    return

async def get_forwards_list_db(user_id: int) -> list[tuple[int, int, int]]:
    con = await get_con()
    cur = await con.execute(
        "SELECT id, from_chat, to_chat FROM forwards WHERE user_id = :user_id",
        {"user_id": user_id}
        )
    return await cur.fetchall()  # type: ignore

async def get_forwards_db(chat_id: int) -> list[tuple[int, int, int]]:
    con = await get_con()
    cur = await con.execute(
        "SELECT id, from_chat, to_chat FROM forwards WHERE from_chat = :chat_id",
        {"chat_id": chat_id}
        )
    return await cur.fetchall()  # type: ignore

async def del_forwards_db(user_id: int, forward_id: int) -> None:
    con = await get_con()
    await con.execute(
        "DELETE FROM forwards WHERE user_id = :user_id AND id = :forward_id",
        {"user_id": user_id, "forward_id": forward_id}
    )
    await con.commit()
    sqlite_log.info(f"Delete forward {user_id} {forward_id}")
    return

async def add_user_to_db(user_id: int, name: str) -> None:
    con = await get_con()
    cur = await con.execute(
        "SELECT id FROM users WHERE user_id = :user_id",
        {"user_id": user_id}
    )
    user = await cur.fetchone()
    if user is None:
        await con.execute(
            "INSERT OR IGNORE INTO users (user_id, name) VALUES (:user_id, :name)",
            {"user_id": user_id, "name": name}
        )
        await con.commit()
        sqlite_log.info(f"Add user {user_id} is {name}")
    else:
        return
    return

async def add_chat_to_db(chat_id: int, name: str) -> None:
    con = await get_con()
    cur = await con.execute(
        "SELECT id FROM chats WHERE chat_id = :chat_id",
        {"chat_id": chat_id}
    )
    chat = await cur.fetchone()
    if chat is None:
        await con.execute(
            "INSERT OR IGNORE INTO chats (chat_id, name) VALUES (:chat_id, :name)",
            {"chat_id": chat_id, "name": name}
        )
        await con.commit()
        sqlite_log.info(f"Add chat {chat_id} is {name}")
    else:
        return
    return

async def get_chat_name(chat_id: int) -> str | None:
    con = await get_con()
    cur = await con.execute(
        "SELECT name FROM chats WHERE chat_id = :chat_id",
        {"chat_id": chat_id}
    )
    chat = await cur.fetchone()
    if chat is None:
        return None
    else:
        return chat[0]
    
async def get_users_db() -> list[tuple[int, str]]:
    con = await get_con()
    cur = await con.execute(
        "SELECT user_id, name FROM users"
    )
    return await cur.fetchall()  # type: ignore

async def get_user_name(user_id: int) -> str | None:
    con = await get_con()
    cur = await con.execute(
        "SELECT name FROM users WHERE user_id = :user_id",
        {"user_id": user_id}
    )
    user = await cur.fetchone()
    if user is None:
        return None
    else:
        return user[0]

async def close_con() -> None:
    global _con
    if _con is not None:
        await _con.close()
        sqlite_log.info("Closed database connection")
    return