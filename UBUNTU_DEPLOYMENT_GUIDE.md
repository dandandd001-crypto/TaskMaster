# 🚀 Ubuntu Deployment Guide
## Professional Trading Signal System

---

## 📋 **Prerequisites**

- Ubuntu 20.04+ Server
- Root or sudo access
- Minimum 2GB RAM
- Internet connection

---

## 🔧 **Step 1: System Update**

```bash
sudo apt update && sudo apt upgrade -y
```

---

## 🐍 **Step 2: Install Python 3.11**

```bash
sudo apt install software-properties-common -y
sudo add-apt-repository ppa:deadsnakes/ppa -y
sudo apt update
sudo apt install python3.11 python3.11-venv python3.11-dev -y
```

Verify installation:
```bash
python3.11 --version
```

---

## 🗄️ **Step 3: Install PostgreSQL**

```bash
sudo apt install postgresql postgresql-contrib -y
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

Create database and user:
```bash
sudo -u postgres psql
```

In PostgreSQL shell:
```sql
CREATE DATABASE trading_pro;
CREATE USER trader WITH PASSWORD 'YourSecurePassword123!';
GRANT ALL PRIVILEGES ON DATABASE trading_pro TO trader;
ALTER DATABASE trading_pro OWNER TO trader;
\q
```

---

## 📁 **Step 4: Clone Your Repository**

```bash
cd /home/ubuntu
git clone https://github.com/YOUR_USERNAME/trading-pro.git
cd trading-pro
```

---

## 🐍 **Step 5: Create Virtual Environment**

```bash
python3.11 -m venv venv
source venv/bin/activate
```

---

## 📦 **Step 6: Install Python Dependencies**

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

---

## ⚙️ **Step 7: Configure Environment Variables**

```bash
cp .env.example .env
nano .env
```

Update the following variables:

```env
# MEXC API Keys
MEXC_API_KEY=your_actual_mexc_api_key
MEXC_API_SECRET=your_actual_mexc_secret

# Telegram
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TELEGRAM_CHAT_ID=your_telegram_chat_id
TELEGRAM_MONITOR_BOT_TOKEN=your_monitor_bot_token
TELEGRAM_MONITOR_CHAT_ID=your_monitor_chat_id

# Database (use what you set in Step 3)
DB_HOST=localhost
DB_PORT=5432
DB_NAME=trading_pro
DB_USER=trader
DB_PASSWORD=YourSecurePassword123!

# Trading Settings (customize as needed)
SCAN_INTERVAL=60
BATCH_SIZE=50
MIN_CONFIDENCE=7
```

Save and exit: **Ctrl+X**, **Y**, **Enter**

---

## 🪙 **Step 8: Configure Tokens to Monitor**

```bash
nano config/watchlist.txt
```

Add your tokens (one per line):
```
BTC
ETH
SOL
BNB
XRP
ADA
DOGE
AVAX
DOT
MATIC
```

Supports multiple formats:
- `BTC` → converts to `BTC/USDT`
- `btc` → converts to `BTC/USDT`
- `BTC/USDT` → stays as is
- `BITCOIN` → converts to `BTC/USDT`

Save: **Ctrl+X**, **Y**, **Enter**

---

## 🧪 **Step 9: Test the System**

```bash
source venv/bin/activate
python3 main.py
```

You should see:
```
=== Professional Trading Signal System ===
Initializing...
✓ Database initialized
✓ Loaded X tokens
✓ Telegram notifications ready
=== System Ready ===
🚀 Starting trading signal system...
```

Press **Ctrl+C** to stop the test.

---

## 🔄 **Step 10: Setup Systemd Service (Auto-start)**

Create logs directory:
```bash
mkdir -p /home/ubuntu/trading-pro/logs
```

Copy service file:
```bash
sudo cp trading-signals.service /etc/systemd/system/
```

Reload systemd:
```bash
sudo systemctl daemon-reload
```

Enable service (auto-start on boot):
```bash
sudo systemctl enable trading-signals
```

Start the service:
```bash
sudo systemctl start trading-signals
```

Check status:
```bash
sudo systemctl status trading-signals
```

---

## 📊 **Step 11: Monitor the System**

### View Live Logs:
```bash
sudo journalctl -u trading-signals -f
```

### View Output Logs:
```bash
tail -f /home/ubuntu/trading-pro/logs/output.log
```

### View Error Logs:
```bash
tail -f /home/ubuntu/trading-pro/logs/error.log
```

### View Trading Log:
```bash
tail -f /home/ubuntu/trading-pro/trading_signals.log
```

---

## 🛠️ **System Management Commands**

### Start System:
```bash
sudo systemctl start trading-signals
```

### Stop System:
```bash
sudo systemctl stop trading-signals
```

### Restart System:
```bash
sudo systemctl restart trading-signals
```

### Check Status:
```bash
sudo systemctl status trading-signals
```

### Disable Auto-start:
```bash
sudo systemctl disable trading-signals
```

---

## 🔐 **Step 12: Security Best Practices**

### 1. Secure the .env file:
```bash
chmod 600 .env
```

### 2. Enable UFW Firewall:
```bash
sudo ufw allow OpenSSH
sudo ufw enable
```

### 3. Setup Fail2Ban (optional but recommended):
```bash
sudo apt install fail2ban -y
sudo systemctl enable fail2ban
sudo systemctl start fail2ban
```

---

## 📱 **Step 13: Get Telegram Bot Token & Chat ID**

### Create Telegram Bot:
1. Open Telegram and search for `@BotFather`
2. Send `/newbot`
3. Follow instructions to get your `BOT_TOKEN`

### Get Chat ID:
1. Search for your bot in Telegram
2. Send it a message
3. Visit: `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates`
4. Look for `"chat":{"id":123456789}` - that's your `CHAT_ID`

---

## 🔑 **Step 14: Get MEXC API Keys**

1. Login to MEXC account
2. Go to **Account** → **API Management**
3. Create new API key
4. Enable **Futures Trading** permission
5. Save API Key and Secret (you'll need them for `.env`)

⚠️ **IMPORTANT**: Never share your API keys!

---

## 🎯 **Step 15: Customize Settings**

Edit `.env` to customize:

### Scanning Settings:
```env
SCAN_INTERVAL=60          # Seconds between full scans (60 = 1 minute)
BATCH_SIZE=50             # Tokens per batch
BATCH_INTERVAL=5          # Seconds between batches
```

### Signal Quality:
```env
MIN_CONFIDENCE=7          # Minimum confidence score (7-10)
MIN_RISK_REWARD=2.0       # Minimum risk/reward ratio (1:2.0)
```

### Timeframes:
```env
TREND_TIMEFRAMES=1h,4h    # Higher timeframes for trend
ENTRY_TIMEFRAME=15m       # Lower timeframe for entry
```

### TP/SL Allocation:
```env
TP1_PERCENTAGE=25         # Close 25% at TP1
TP2_PERCENTAGE=50         # Close 50% at TP2
TP3_PERCENTAGE=25         # Close 25% at TP3
ATR_MULTIPLIER=2.0        # ATR multiplier for SL
```

### Indicator Weights (for confidence scoring):
```env
WEIGHT_SUPERTREND=2
WEIGHT_ORDER_BLOCK=3
WEIGHT_MARKET_STRUCTURE=2
WEIGHT_LIQUIDITY_SWEEP=2
WEIGHT_FVG=1
WEIGHT_VOLUME=1
WEIGHT_FIB=2
```

---

## 🐛 **Troubleshooting**

### Issue: Service won't start
```bash
sudo systemctl status trading-signals
sudo journalctl -u trading-signals -n 50
```

### Issue: Database connection error
```bash
# Check PostgreSQL is running
sudo systemctl status postgresql

# Test database connection
psql -h localhost -U trader -d trading_pro
```

### Issue: MEXC API errors
- Check API keys in `.env`
- Verify API permissions on MEXC
- Check rate limits

### Issue: No Telegram notifications
- Verify bot token and chat ID
- Check bot permissions
- Send a test message to the bot first

---

## 🔄 **Updating the System**

```bash
cd /home/ubuntu/trading-pro
sudo systemctl stop trading-signals
git pull origin main
source venv/bin/activate
pip install -r requirements.txt --upgrade
sudo systemctl start trading-signals
```

---

## 📈 **Performance Optimization**

### For 100+ tokens:
```env
BATCH_SIZE=50
BATCH_INTERVAL=3
SCAN_INTERVAL=120
```

### For faster scanning (20-50 tokens):
```env
BATCH_SIZE=20
BATCH_INTERVAL=2
SCAN_INTERVAL=60
```

---

## 💾 **Database Maintenance**

### Backup database:
```bash
pg_dump -U trader trading_pro > backup_$(date +%Y%m%d).sql
```

### Restore database:
```bash
psql -U trader trading_pro < backup_20250118.sql
```

### Clear old signals (optional):
```sql
psql -U trader -d trading_pro
DELETE FROM signal_history WHERE timestamp < NOW() - INTERVAL '30 days';
```

---

## ✅ **Verification Checklist**

- [ ] Python 3.11 installed
- [ ] PostgreSQL running
- [ ] Database created and accessible
- [ ] Virtual environment activated
- [ ] Dependencies installed
- [ ] .env file configured with real API keys
- [ ] Watchlist configured with tokens
- [ ] System tested manually
- [ ] Systemd service enabled
- [ ] Service running successfully
- [ ] Logs showing activity
- [ ] Telegram notifications working

---

## 📞 **Support**

If you encounter issues:

1. Check logs: `sudo journalctl -u trading-signals -f`
2. Verify .env configuration
3. Test database connection
4. Verify API keys are correct
5. Check firewall settings

---

## 🎉 **Success!**

Your Professional Trading Signal System is now running 24/7 on Ubuntu!

You'll receive Telegram alerts whenever high-quality trading signals are detected.

**Happy Trading!** 🚀💰
