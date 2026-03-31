import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, CallbackQueryHandler
from supabase import create_client, Client

# 1. Setup
logging.basicConfig(level=logging.INFO)
TOKEN = os.environ.get("8639629401:AAHQyhtr4ycQCi0AnPu6lJY4epUEo2CERn8")
S_URL = os.environ.get("https://impcexwdenfospefklsn.supabase.co")
S_KEY = os.environ.get("eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImltcGNleHdkZW5mb3NwZWZrbHNuIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzQ5MjAzNjIsImV4cCI6MjA5MDQ5NjM2Mn0.xTfV-c2DUatZ_XCUs0EQg7RqE7lUInLCsQ__XD-fSiE")
supabase: Client = create_client(S_URL, S_KEY)

# 2. Functions
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    # Save to Supabase
    supabase.table("profiles").upsert({"id": user.id, "username": user.username}).execute()
    
    keyboard = [[InlineKeyboardButton("💰 Check Balance", callback_data='bal')],
                [InlineKeyboardButton("🔗 My Link", callback_data='ref')]]
    await update.message.reply_text(f"Welcome {user.first_name}! Use the buttons:", reply_markup=InlineKeyboardMarkup(keyboard))

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    
    if query.data == 'bal':
        res = supabase.table("profiles").select("balance").eq("id", user_id).execute()
        bal = res.data[0]['balance'] if res.data else 0
        await query.edit_message_text(f"💳 Balance: {bal} ETB")
    
    if query.data == 'ref':
        bot = await context.bot.get_me()
        link = f"https://t.me/{bot.username}?start={user_id}"
        await query.edit_message_text(f"Share this link to earn:\n\n{link}")

# 3. Run
if __name__ == '__main__':
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    print("Bot is alive...")
    app.run_polling()
