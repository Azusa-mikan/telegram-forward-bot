import asyncio
from telebot.async_telebot import AsyncTeleBot
from telebot import types
from telebot.util import extract_arguments
from .config import config
from .log import telegram_log
from .sql import (
    add_forward_to_db,
    get_forwards_db,
    del_forwards_db,
    add_user_to_db,
    add_chat_to_db,
    get_chat_name,
    get_users_db,
    get_user_name,
    get_forwards_list_db,
)

cfg = config()
bot = AsyncTeleBot(cfg.telegram.token)

telegram_log.info("Telegram bot started")

commands = [
    types.BotCommand("/start", "Register"),
    types.BotCommand("/add", "Add a forward"),
    types.BotCommand("/list", "List forwards"),
    types.BotCommand("/del", "Delete a forward"),
    types.BotCommand("/chat_id", "Get chat ID"),
    types.BotCommand("/list_users", "List users"),
    types.BotCommand("/list_forwards", "List forwards for a user"),
]

asyncio.run(bot.set_my_commands(commands))
telegram_log.info(f"Registered {len(commands)} commands")

def admin(func):
    """仅允许管理员使用的装饰器"""
    async def wrapper(message):
        user_id = message.from_user.id
        if user_id not in cfg.telegram.admins:
            await bot.send_message(
                message.chat.id,
                "You are not authorized to use this command"
            )
            return
        return await func(message)
    return wrapper

def user(func):
    """仅允许注册用户使用的装饰器"""
    async def wrapper(message):
        user_id = message.from_user.id
        user_name = await get_user_name(user_id)
        if user_name is None:
            await bot.send_message(
                message.chat.id,
                "You are not registered. Use /start to register."
            )
            return
        return await func(message)
    return wrapper

@bot.message_handler(commands=["start"])
async def start(message) -> None:
    await add_user_to_db(message.from_user.id, message.from_user.full_name)
    await bot.send_message(
        message.chat.id,
        "Registration complete. Use /add to add a forward."
    )

@bot.message_handler(commands=["help"])
async def help(message) -> None:
    await bot.send_message(
        message.chat.id,
        "Available commands:\n" + "\n".join([f"/{cmd.command} - {cmd.description}" for cmd in commands])
    )

@bot.message_handler(commands=["add"])
@user
async def add_forward(message) -> None:
    if cfg.telegram.only_admin_add_forward:
        await bot.send_message(
            message.chat.id,
            "Only admins can add forwards."
        )
        return

    def help() -> str:
        return (
            "Usage: /add <from_chat> <to_chat>\n"
            "Example: /add -1001234567890 -1009876543210"
        )
    
    user_id = message.from_user.id
    arg = extract_arguments(message.text)

    if arg is not None:
        args = arg.split()
        if len(args) != 2:
            await bot.send_message(
                message.chat.id,
                help()
            )
            return
        try:
            from_chat = int(args[0])
            to_chat = int(args[1])

            await add_forward_to_db(user_id, from_chat, to_chat)
            await bot.send_message(
                message.chat.id,
                f"Successfully added forward from {from_chat} to {to_chat}"
            )

            telegram_log.info(f"Added forward from {from_chat} to {to_chat} for user {user_id}")
        except ValueError:
            await bot.send_message(
                message.chat.id,
                help()
            )

            return
    else:
        await bot.send_message(
            message.chat.id,
            help()
        )

        return

@bot.message_handler(commands=["chat_id"])
async def get_chat_id(message) -> None:
    if message.chat.type == "private":
        return
    else:
        await bot.send_message(
            message.chat.id,
            f"Chat ID: `{message.chat.id}`",
            parse_mode="Markdown"
        )

@bot.message_handler(commands=["list"])
@user
async def get_forwards(message) -> None:
    user_id = message.from_user.id
    forwards = await get_forwards_list_db(user_id)
    final_msg = "Forwards:"

    if forwards:
        for id, from_chat, to_chat in forwards:
            from_chat_name = await get_chat_name(from_chat)
            to_chat_name = await get_chat_name(to_chat)
            final_msg = "".join([final_msg, f"\n{id}: {from_chat_name or from_chat} -> {to_chat_name or to_chat}"])
        await bot.send_message(
            message.chat.id,
            final_msg
        )
    else:
        final_msg = "".join([final_msg, "\nNo forwards found"])
        await bot.send_message(
            message.chat.id,
            final_msg
        )

@bot.message_handler(commands=["del"])
@user
async def del_forward(message) -> None:
    def help() -> str:
        return (
            "Usage: /del <forward_id>\n"
            "Example: /del 1"
        )
    
    def no_forwards() -> str:
        return "No forwards found"
    
    user_id = message.from_user.id
    arg = extract_arguments(message.text)
    
    if arg is not None:
        try:
            forward_id = int(arg)
        except ValueError:
            await bot.send_message(
                message.chat.id,
                help()
            )
            return
        
        forwards = await get_forwards_db(user_id) # 这里只会返回user_id的forward

        if forwards:
            for id, from_chat, to_chat in forwards:
                if id == forward_id:
                    if await del_forwards_db(user_id, forward_id):
                        await bot.send_message(
                            message.chat.id,
                            f"Successfully deleted forward {forward_id} from {from_chat} to {to_chat}"
                        )
                        telegram_log.info(f"Deleted forward {forward_id} from {from_chat} to {to_chat} for user {user_id}")
                        break
            
            await bot.send_message(
                message.chat.id,
                no_forwards()
            )

            return
        else:
            await bot.send_message(
                message.chat.id,
                no_forwards()
            )
    else:
        await bot.send_message(
            message.chat.id,
            help()
        )

        return

@bot.message_handler(commands=["list_users"])
@admin
async def list_users(message) -> None:
    users = await get_users_db()
    final_msg = "Users:"
    
    if users:
        for user_id, name in users:
            final_msg = "".join([final_msg, f"\n{name}({user_id})"])
        await bot.send_message(
            message.chat.id,
            final_msg
        )
    else:
        final_msg = "".join([final_msg, "\nNo users found"])
        await bot.send_message(
            message.chat.id,
            final_msg
        )

@bot.message_handler(commands=["list_forwards"])
@admin
async def list_forwards(message) -> None:
    def help() -> str:
        return (
            "Usage: /list_forwards <user_id>\n"
            "Example: /list_forwards 5935909415"
        )
    
    arg = extract_arguments(message.text)
    
    if arg is not None:
        try:
            user_id = int(arg)
        except ValueError:
            await bot.send_message(
                message.chat.id,
                help()
            )
            return
    else:
        user_id = 0
    
    forwards = await get_forwards_list_db(user_id)
    user_name = await get_user_name(user_id)
    
    if user_name is None:
        await bot.send_message(
            message.chat.id,
            f"User {user_id} not found"
        )
        return
    
    final_msg = f"Forwards for user {user_name}({user_id}):"

    if forwards:
        for id, from_chat, to_chat in forwards:
            from_chat_name = await get_chat_name(from_chat)
            to_chat_name = await get_chat_name(to_chat)
            final_msg = "".join([final_msg, f"\n{id}: {from_chat_name or from_chat} -> {to_chat_name or to_chat}"])
        await bot.send_message(
            message.chat.id,
            final_msg
        )
    else:
        final_msg = "".join([final_msg, "\nNo forwards found"])
        await bot.send_message(
            message.chat.id,
            final_msg
        )

@bot.channel_post_handler(func=lambda post: True)
async def forward_channel(post):
    await add_chat_to_db(
        post.chat.id,
        post.chat.title
    )

    forwards = await get_forwards_db(post.chat.id)

    if forwards:
        for _, from_chat, to_chat in forwards:
            if post.chat.id == from_chat:
                await bot.forward_message(
                    to_chat,
                    post.chat.id,
                    post.message_id
                )
                telegram_log.debug(f"Forwarded message from {from_chat} to {to_chat} for chat {post.chat.id}")

@bot.message_handler(func=lambda message: True)
async def forward_message(message) -> None:
    if message.chat.type == "private":
        await add_user_to_db(
            message.from_user.id,
            message.from_user.full_name
        )

        return

    await add_chat_to_db(
        message.chat.id,
        message.chat.title
    )

    chat_id = message.chat.id
    forwards = await get_forwards_db(chat_id)

    if forwards:
        for _, from_chat, to_chat in forwards:
            if message.chat.id == from_chat:
                await bot.forward_message(
                    to_chat,
                    message.chat.id,
                    message.message_id
                )
                telegram_log.debug(f"Forwarded message from {from_chat} to {to_chat} for chat {chat_id}")
