from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
import json
import os

TOKEN = "8850602014:AAHTP8alQeNcCAVGLyGKS5CVI0yvs1KiE4k"
FILE_NAME = "tasks.json"

knopki = [
    ["➕ Add task", "📋 My tasks"],
    ["✅ Done task", "🗑 Delete task"],
    ["ℹ️ Help"]
]

reply_markup = ReplyKeyboardMarkup(knopki, resize_keyboard=True)

def load_tasks():
    if os.path.exists(FILE_NAME):
        with open(FILE_NAME, "r", encoding="utf-8") as file:
            return json.load(file)
    return {}

def save_tasks(tasks):
    with open(FILE_NAME, "w", encoding="utf-8") as file:
        json.dump(tasks, file, ensure_ascii=False, indent=4)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Welcome to To-Do List Bot!\n\n"
        "Use buttons below or commands:\n"
        "/add Buy milk\n"
        "/list\n"
        "/done 1\n"
        "/delete 1\n"
        "/help",
        reply_markup=reply_markup
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📌 Commands:\n\n"
        "/add <task> - Add a new task\n"
        "/list - Show all tasks\n"
        "/done <number> - Mark task as done\n"
        "/delete <number> - Delete task\n"
        "/help - Show help\n\n"
        "Example:\n"
        "/add Do homework",
        reply_markup=reply_markup
    )

async def add_task(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.message.from_user.id)
    task_text = " ".join(context.args)

    if not task_text:
        await update.message.reply_text("Write like this nub:\n/add Buy milk")
        return

    tasks = load_tasks()

    if user_id not in tasks:
        tasks[user_id] = []

    tasks[user_id].append({
        "task": task_text,
        "done": False
    })

    save_tasks(tasks)

    await update.message.reply_text(
        f"✅ Task added:\n{task_text}",
        reply_markup=reply_markup
    )

async def list_tasks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.message.from_user.id)
    tasks = load_tasks()

    if user_id not in tasks or len(tasks[user_id]) == 0:
        await update.message.reply_text("No tasks found. :(", reply_markup=reply_markup)
        return

    message = "📋 Your tasks:\n\n"

    for i, item in enumerate(tasks[user_id], start=1):
        status = "✅" if item["done"] else "⬜"
        message += f"{i}. {status} {item['task']}\n"

    await update.message.reply_text(message, reply_markup=reply_markup)

async def done_task(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.message.from_user.id)

    if not context.args:
        await update.message.reply_text("Write like this nub:\n/done 1")
        return

    try:
        task_num = int(context.args[0]) - 1
    except ValueError:
        await update.message.reply_text("❗Enter number.")
        return

    tasks = load_tasks()

    if user_id in tasks and 0 <= task_num < len(tasks[user_id]):
        tasks[user_id][task_num]["done"] = True
        save_tasks(tasks)
        await update.message.reply_text("✅ Task marked as done!", reply_markup=reply_markup)
    else:
        await update.message.reply_text("❌ Wrong task number.", reply_markup=reply_markup)

async def delete_task(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.message.from_user.id)

    if not context.args:
        await update.message.reply_text("Write like this nub:\n/delete 1")
        return

    try:
        task_num = int(context.args[0]) - 1
    except ValueError:
        await update.message.reply_text("❗Enter number.")
        return

    tasks = load_tasks()

    if user_id in tasks and 0 <= task_num < len(tasks[user_id]):
        removed = tasks[user_id].pop(task_num)
        save_tasks(tasks)
        await update.message.reply_text(
            f"🗑 Deleted:\n{removed['task']}",
            reply_markup=reply_markup
        )
    else:
        await update.message.reply_text("❌ Wrong task number.", reply_markup=reply_markup)

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text

    if text == "➕ Add task":
        await update.message.reply_text("Write:\n/add Buy milk")

    elif text == "📋 My tasks":
        await list_tasks(update, context)

    elif text == "✅ Done task":
        await update.message.reply_text("Write:\n/done 1")

    elif text == "🗑 Delete task":
        await update.message.reply_text("Write:\n/delete 1")

    elif text == "ℹ️ Help":
        await help_command(update, context)

    else:
        await update.message.reply_text("Use /add task or choose a button.", reply_markup=reply_markup)

app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("help", help_command))
app.add_handler(CommandHandler("add", add_task))
app.add_handler(CommandHandler("list", list_tasks))
app.add_handler(CommandHandler("done", done_task))
app.add_handler(CommandHandler("delete", delete_task))

app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, button_handler))

print("Bot rabotayet")
app.run_polling()