from js import Response, fetch, Object
import json
from datetime import datetime

async def on_fetch(request, env):
    """Main handler for Cloudflare Worker"""
    
    # Only accept POST requests
    if request.method != "POST":
        return Response.new("Method not allowed", {"status": 405})
    
    try:
        data = await request.json()
        
        # Convert JS object to Python dict
        data_dict = data.to_py() if hasattr(data, 'to_py') else dict(data)
        
        # Handle Telegram webhook
        if "message" in data_dict:
            await handle_message(data_dict["message"], env)
        
        return Response.new("OK", {"status": 200})
    
    except Exception as e:
        print(f"Error: {str(e)}")
        return Response.new("Error processing request", {"status": 500})


async def handle_message(message, env):
    """Process incoming Telegram messages"""
    
    # Convert message to dict if it's a JsProxy
    if hasattr(message, 'to_py'):
        message = message.to_py()
    
    chat_id = message["chat"]["id"]
    user_id = message["from"]["id"]
    
    # Check authentication and get user name
    user_map = parse_user_map(env.ALLOWED_USER_IDS)
    
    if str(user_id) not in user_map:
        await send_telegram_message(
            chat_id, 
            "❌ Unauthorized. You are not allowed to use this bot.",
            env.TELEGRAM_BOT_TOKEN
        )
        return
    
    user_name = user_map[str(user_id)]
    
    # Get message text
    text = message.get("text", "")
    
    if text.startswith("/start"):
        await send_telegram_message(
            chat_id,
            f"✅ Welcome {user_name}! Send messages in these formats:\n\n"
            "💰 Expense: expense, 500, monthly groceries shopping, personal, cash\n"
            "   Categories: personal, bills, food, transport, entertainment, shopping, health, other\n"
            "   Modes: cash, card, upi, netbanking\n"
            "🔗 Link: link, https://example.com, work projects, my new project\n"
            "📝 Note: note, personal tasks, remember to call doctor tomorrow\n\n"
            "Use commas to separate fields!",
            env.TELEGRAM_BOT_TOKEN
        )
        return
    
    # Parse and log to Google Sheets using comma-separated format
    if "," not in text:
        await send_telegram_message(
            chat_id,
            "❌ Invalid format. Use commas to separate fields!\n\n"
            "Examples:\n"
            "expense, 500, groceries and vegetables\n"
            "link, https://url.com, work, project documentation\n"
            "note, personal, buy milk and call dentist",
            env.TELEGRAM_BOT_TOKEN
        )
        return
    
    parts = [p.strip() for p in text.split(",")]
    
    if len(parts) < 2:
        await send_telegram_message(
            chat_id,
            "❌ Invalid format. Need at least 2 parts separated by commas.",
            env.TELEGRAM_BOT_TOKEN
        )
        return
    
    entry_type = parts[0].lower()
    
    if entry_type == "expense":
        if len(parts) < 5:
            await send_telegram_message(
                chat_id,
                "❌ Format: expense, [amount], [description], [category], [mode]\n"
                "Example: expense, 500, monthly groceries shopping, food, cash\n"
                "Categories: personal, bills, food, transport, entertainment, shopping, health, other\n"
                "Modes: cash, card, upi, netbanking",
                env.TELEGRAM_BOT_TOKEN
            )
            return
        amount = parts[1]
        description = parts[2]
        category = parts[3]
        mode = parts[4]
        success = await log_to_sheets(env, "expense", amount, description, user_name, category, mode)
        if success:
            await send_telegram_message(
                chat_id,
                f"✅ Expense logged: ₹{amount} - {description} [{category}] [{mode}]",
                env.TELEGRAM_BOT_TOKEN
            )
        else:
            await send_telegram_message(
                chat_id,
                "❌ Error logging to Google Sheets.",
                env.TELEGRAM_BOT_TOKEN
            )
    
    elif entry_type == "link":
        if len(parts) < 4:
            await send_telegram_message(
                chat_id,
                "❌ Format: link, [url], [category], [description]\n"
                "Example: link, https://github.com/user/repo, work projects, my new project repo",
                env.TELEGRAM_BOT_TOKEN
            )
            return
        url = parts[1]
        category = parts[2]
        description = parts[3]
        success = await log_to_sheets(env, "link", url, description, user_name, category, "")
        if success:
            await send_telegram_message(
                chat_id,
                f"✅ Link saved: {description} [{category}]",
                env.TELEGRAM_BOT_TOKEN
            )
        else:
            await send_telegram_message(
                chat_id,
                "❌ Error logging to Google Sheets.",
                env.TELEGRAM_BOT_TOKEN
            )
    
    elif entry_type == "note":
        if len(parts) < 3:
            await send_telegram_message(
                chat_id,
                "❌ Format: note, [category], [note text]\n"
                "Example: note, personal tasks, remember to call doctor and buy milk",
                env.TELEGRAM_BOT_TOKEN
            )
            return
        category = parts[1]
        note_text = parts[2]
        success = await log_to_sheets(env, "note", "", note_text, user_name, category, "")
        if success:
            await send_telegram_message(
                chat_id,
                f"✅ Note saved: {note_text} [{category}]",
                env.TELEGRAM_BOT_TOKEN
            )
        else:
            await send_telegram_message(
                chat_id,
                "❌ Error logging to Google Sheets.",
                env.TELEGRAM_BOT_TOKEN
            )
    
    else:
        await send_telegram_message(
            chat_id,
            "❌ Unknown type. Use: expense, link, or note",
            env.TELEGRAM_BOT_TOKEN
        )


async def send_telegram_message(chat_id, text, token):
    """Send message via Telegram Bot API"""
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    
    try:
        await fetch(
            url,
            Object.fromEntries([
                ["method", "POST"],
                ["headers", Object.fromEntries([["Content-Type", "application/json"]])],
                ["body", json.dumps({"chat_id": chat_id, "text": text})]
            ])
        )
    except Exception as e:
        print(f"Error sending message: {str(e)}")


async def log_to_sheets(env, entry_type, value, description, user_name, category, mode):
    """Append data to Google Sheets via Apps Script"""
    
    try:
        timestamp = datetime.now().isoformat()
        
        # Prepare the data
        data = {
            "timestamp": timestamp,
            "type": entry_type,
            "value": value,
            "description": description,
            "userName": user_name,
            "category": category,
            "mode": mode
        }
        
        print(f"Sending to Apps Script: {json.dumps(data)}")
        
        # Call the Apps Script Web App
        url = env.APPS_SCRIPT_URL
        
        response = await fetch(
            url,
            Object.fromEntries([
                ["method", "POST"],
                ["headers", Object.fromEntries([
                    ["Content-Type", "application/json"]
                ])],
                ["body", json.dumps(data)]
            ])
        )
        
        print(f"Apps Script response status: {response.status}")
        
        # Try to read response text for debugging
        try:
            response_text = await response.text()
            print(f"Apps Script response: {response_text}")
        except:
            pass
        
        return response.status == 200
    
    except Exception as e:
        print(f"Error logging to sheets: {str(e)}")
        return False


def parse_user_map(user_ids_str):
    """Parse ALLOWED_USER_IDS into a dict of id:name pairs
    Format: userid1:Name1,userid2:Name2
    """
    user_map = {}
    pairs = user_ids_str.split(",")
    
    for pair in pairs:
        if ":" in pair:
            user_id, name = pair.split(":", 1)
            user_map[user_id.strip()] = name.strip()
        else:
            # Backwards compatibility - if no name provided, use "User"
            user_map[pair.strip()] = "User"
    
    return user_map


# Export the handler
exports = {"fetch": on_fetch}