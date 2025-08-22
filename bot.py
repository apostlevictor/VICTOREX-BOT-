import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler

# Enable logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Replace with your bot token from @BotFather
BOT_TOKEN = "7783484055:AAGRPTf1y7GLPQHGRdPFxXOB6Yd_6cSduHQ"

# Replace with your Telegram user ID (you can get it from @userinfobot)
OWNER_ID = 8367788232

# Store user data and conversation states
user_sessions = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send a message when the command /start is issued."""
    user = update.effective_user
    welcome_message = (
        f"Hi {user.first_name}! 👋\n\n"
        "I'm VictorEx I'le, am here for your aid. "
        "You can chat with me here , and I'll help you, with anything you need , remember we trade gift cards🧧 and  crypto currency 📈📉.\n\n"
        "Just type your message☎️!"
    )
    
    await update.message.reply_text(welcome_message)
    
    # Notify owner about new user
    owner_notification = (
        f"🆕 New user started conversation:\n"
        f"Name: {user.full_name}\n"
        f"Username: @{user.username}\n"
        f"ID: {user.id}"
    )
    await context.bot.send_message(chat_id=OWNER_ID, text=owner_notification)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send a message when the command /help is issued."""
    help_text = (
        "🤖 <b>VictorEx Bot Help</b>\n\n"
        "• Just send a message to me , only for business deals 📶📶nn"
        "• Your messages will be forwarded privately\n"
        "• The owner will reply to you through this bot\n"
        "• Your privacy is protected - no personal info is shared\n\n"
        "Start by typing any message below!"
    )
    await update.message.reply_text(help_text, parse_mode='HTML')

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Forward user message to owner with reply options."""
    user = update.effective_user
    message = update.message
    
    # Prepare message for owner
    forward_message = (
        f"📩 <b>New Message from:</b>\n"
        f"Name: {user.full_name}\n"
        f"Username: @{user.username}\n"
        f"ID: {user.id}\n\n"
        f"<b>Message:</b>\n{message.text}"
    )
    
    # Create reply keyboard
    keyboard = [
        [InlineKeyboardButton("📤 Reply", callback_data=f"reply_{user.id}")],
        [InlineKeyboardButton("❌ Ignore", callback_data=f"ignore_{user.id}")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    # Send to owner
    await context.bot.send_message(
        chat_id=OWNER_ID, 
        text=forward_message, 
        parse_mode='HTML',
        reply_markup=reply_markup
    )
    
    # Confirm to user
    await message.reply_text("✅ I'll get back to you soon, lemme check out something!")
    
    # Store message context for replying
    user_sessions[user.id] = {
        "name": user.full_name,
        "username": user.username,
        "chat_id": message.chat_id
    }

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle button callbacks."""
    query = update.callback_query
    await query.answer()
    
    data = query.data
    if data.startswith("reply_"):
        user_id = int(data.split("_")[1])
        user_data = user_sessions.get(user_id)
        
        if user_data:
            # Ask owner for reply message
            context.user_data['replying_to'] = user_id
            await query.edit_message_text(
                text=f"✍️ Now replying to {user_data['name']} (@{user_data['username']}).\n\nPlease type your response:"
            )
        else:
            await query.edit_message_text("❌ User session expired. Ask them to send a new message.")
    
    elif data.startswith("ignore_"):
        await query.edit_message_text("✅ Message ignored.")

async def handle_owner_reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle owner's replies to users."""
    if update.effective_user.id != OWNER_ID:
        return
    
    if 'replying_to' in context.user_data:
        user_id = context.user_data['replying_to']
        user_data = user_sessions.get(user_id)
        
        if user_data:
            # Send reply to user
            await context.bot.send_message(
                chat_id=user_data['chat_id'],
                text=f"📨 <b>Victorex Trader 📈📉</b>\n\n{update.message.text}",
                parse_mode='HTML'
            )
            
            # Confirm to owner
            await update.message.reply_text(f"✅ Reply sent to {user_data['name']}!")
            
            # Clear reply state
            del context.user_data['replying_to']
        else:
            await update.message.reply_text("❌ User session expired. Ask them to send a new message.")
    else:
        # Regular owner message (not a reply)
        await update.message.reply_text("Use the reply buttons on messages to respond to users.")

def main():
    """Start the bot."""
    # Create the Application
    application = Application.builder().token(BOT_TOKEN).build()

    # Add handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    application.add_handler(CallbackQueryHandler(button_handler))
    application.add_handler(MessageHandler(filters.TEXT & filters.User(OWNER_ID), handle_owner_reply))

    # Start the Bot
    print("VictorEx Bot is running...")
    application.run_polling()

if __name__ == '__main__':
    main()
