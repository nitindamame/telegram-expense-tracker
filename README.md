📊 Telegram Expense Tracker Bot
A serverless Telegram bot for tracking expenses, links, and notes directly to Google Sheets. Built for personal finance management with zero infrastructure costs.

✨ Features

💰 Expense Tracking - Log expenses with amount, description, and payment mode
🔗 Link Management - Save important URLs with categories
📝 Note Taking - Quick notes with categorization
👥 Multi-User Support - User authentication with custom names
📊 Organized Storage - Separate Google Sheets for each data type
🕐 Detailed Timestamps - Separate date and time columns
🆓 100% Free - Uses only free tiers (Cloudflare, Google)
⚡ Serverless - No servers to maintain, scales automatically

🏗️ Architecture
Telegram Bot → Cloudflare Worker (Python) → Google Apps Script → Google Sheets

Telegram Bot API: User interface via messaging
Cloudflare Workers: Serverless Python runtime for webhook handling
Google Apps Script: Authentication bridge for Google Sheets
Google Sheets: Database with separate sheets for expenses, links, and notes

🚀 Quick Start
Prerequisites

Telegram account
Google account
Cloudflare account (free)
Node.js installed (for Wrangler CLI)

Installation
1. Create Telegram Bot

Open Telegram and message @BotFather
Send /newbot and follow instructions
Save your Bot Token (format: 123456789:ABCdef...)
Get your User ID from @userinfobot

2. Setup Google Sheets
Create a new Google Sheet
Note the Sheet ID from URL: https://docs.google.com/spreadsheets/d/{SHEET_ID}/edit

3. Deploy Google Apps Script
In your Google Sheet: Extensions → Apps Script
Copy code from google-apps-script/Code.gs
Replace SHEET_ID with your actual Sheet ID
Deploy → New deployment
Settings:

Type: Web app
Execute as: Me
Who has access: Anyone


Click Deploy and authorize
Copy the Web App URL (ends with /exec)

4. Deploy Cloudflare Worker
bash# Install Wrangler CLI
npm install -g wrangler

# Login to Cloudflare
wrangler login

# Clone this repository
git clone https://github.com/yourusername/telegram-expense-tracker
cd telegram-expense-tracker

# Set secrets
wrangler secret put TELEGRAM_BOT_TOKEN
# Enter your bot token

wrangler secret put ALLOWED_USER_IDS
# Format: userid1:Name1,userid2:Name2
# Example: 123456789:John,987654321:Jane

wrangler secret put APPS_SCRIPT_URL
# Enter your Google Apps Script Web App URL

# Deploy
wrangler deploy
5. Set Telegram Webhook
bashcurl -X POST "https://api.telegram.org/bot<YOUR_BOT_TOKEN>/setWebhook" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://telegram-expense-bot.your-subdomain.workers.dev"}'
Replace <YOUR_BOT_TOKEN> with your actual token and use your Worker URL.
📝 Usage
Commands
Start the bot:
/start
Log an expense:
expense, 500, monthly groceries, cash
expense, 1200, electricity bill, upi
Save a link:
link, https://github.com/user/repo, work projects, my coding project
link, https://article.com, personal reading, interesting AI article
Add a note:
note, work tasks, meeting with client at 3pm
note, personal errands, buy milk and call dentist
Format Rules

All commands use comma-separated values
Spaces around commas are automatically trimmed
Multi-word descriptions and categories are supported
Expenses: expense, amount, description, mode
Links: link, url, category, description
Notes: note, category, text

Payment Modes
Common modes: cash, card, upi, netbanking
You can use any custom mode you prefer!
🔧 Configuration
Multi-User Setup
Add multiple users with names:
bashwrangler secret put ALLOWED_USER_IDS
# Enter: 123456789:John,987654321:Jane,456789123:Bob
Each user's name will appear in the Google Sheets logs.
Customizing Sheets
Edit google-apps-script/Code.gs to:

Change sheet names
Modify column headers
Add validation rules
Customize data formatting

💰 Cost Breakdown
Free Tier Limits
ServiceFree TierYour UsageStatusCloudflare Workers100,000 req/day~50 req/day✅ 0.05%Google Apps ScriptUnlimitedMinimal✅ FreeTelegram Bot APIUnlimitedMinimal✅ Free
Total Monthly Cost: $0
Even with 100 entries per day, you'll stay well within free limits!
🛠️ Development
Project Structure
telegram-expense-tracker/
├── src/
│   └── index.py              # Cloudflare Worker (main bot logic)
├── google-apps-script/
│   └── Code.gs               # Google Apps Script (Sheets bridge)
├── wrangler.toml             # Cloudflare configuration
├── README.md                 # This file
└── LICENSE
Local Development
bash# Install dependencies
npm install

# Run locally (requires Cloudflare account)
wrangler dev

# View logs
wrangler tail
Testing
Test the Google Apps Script independently:

Open Apps Script editor
Select testLogging function
Click Run
Check your Google Sheet for test data

🐛 Troubleshooting
Bot not responding
Check webhook status:
bashcurl https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getWebhookInfo
View Worker logs:
bashwrangler tail
"Unauthorized" message

Verify your User ID with @userinfobot
Check ALLOWED_USER_IDS format: userid:Name (no spaces)
Redeploy after updating secrets

Google Sheets not updating

Verify Apps Script is deployed with "Anyone" access
Check APPS_SCRIPT_URL is correct (must end with /exec)
Test Apps Script directly using testLogging function
Check Worker logs for error messages

Common Errors
ErrorSolutionAPPS_SCRIPT_URL not foundSet the secret: wrangler secret put APPS_SCRIPT_URL404 Not Found (webhook)Bot token is incorrectUnauthorizedUser ID not in ALLOWED_USER_IDSGoogle Sheets errorApps Script needs "Anyone" access permission
🔒 Security

User Authentication: Only authorized Telegram user IDs can use the bot
No API Keys in Code: All sensitive data stored as Cloudflare secrets
HTTPS Only: All communications encrypted
Serverless: No exposed servers or ports
Google OAuth: Apps Script handles authentication automatically

🚦 Roadmap
 Add expense categories
 Monthly/weekly reports
 Budget alerts
 Data export to CSV
 Visualization dashboard
 Recurring expense templates
 Multi-currency support
 LLM based Analysis

🤝 Contributing
Contributions are welcome! Please feel free to submit a Pull Request.

Fork the repository
Create your feature branch (git checkout -b feature/AmazingFeature)
Commit your changes (git commit -m 'Add some AmazingFeature')
Push to the branch (git push origin feature/AmazingFeature)
Open a Pull Request

📄 License
This project is licensed under the MIT License - see the LICENSE file for details.
🙏 Acknowledgments

Built with Cloudflare Workers
Powered by Telegram Bot API
Storage via Google Sheets
AI-assisted development with Claude

📧 Contact
Your Name - @nitindamame
Project Link: https://github.com/nitindamame/telegram-expense-tracker

⭐ If you found this project helpful, please consider giving it a star!
Built with ❤️ during a weekend coding session