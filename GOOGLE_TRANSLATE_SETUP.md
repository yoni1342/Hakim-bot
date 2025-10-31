# Google Translate API Setup (Using API Key)

To enable automatic multi-language translation, you need to set up a Google Cloud Translate API Key.

## Steps:

### 1. Create Google Cloud Project
- Go to https://console.cloud.google.com/
- Create a new project or select an existing one
- Note your **Project ID**

### 2. Enable Cloud Translation API
- In the Google Cloud Console, navigate to **"APIs & Services" > "Library"**
- Search for **"Cloud Translation API"**
- Click on it and click **"Enable"**

### 3. Create API Key (Much Simpler than Service Account!)

#### Option A: Via Google Cloud Console (Recommended)
1. Go to **"APIs & Services" > "Credentials"**
2. Click **"+ CREATE CREDENTIALS"** at the top
3. Select **"API key"**
4. Copy the generated API key immediately
5. (Optional but recommended) Click "Edit API key" to:
   - Restrict the key to only "Cloud Translation API"
   - Add application restrictions (e.g., IP addresses)

#### Option B: Via Command Line
```bash
gcloud auth login
gcloud config set project YOUR_PROJECT_ID
gcloud services enable translate.googleapis.com
gcloud alpha services api-keys create --display-name="Medical Bot Translation Key"
```

### 4. Add API Key to Your Project

**Option 1: Using .env file (Recommended for security)**

Create or edit the `.env` file:
```bash
echo "GOOGLE_TRANSLATE_API_KEY=your-api-key-here" >> app/.env
```

**Option 2: Export as environment variable**
```bash
export GOOGLE_TRANSLATE_API_KEY="your-api-key-here"
```

**Option 3: Add directly to docker-compose.yml** (Not recommended for production)
```yaml
services:
  fastapi:
    environment:
      - GOOGLE_TRANSLATE_API_KEY=your-api-key-here
```

### 5. Restart the Bot

```bash
docker compose restart fastapi
```

Or if you need to rebuild:
```bash
docker compose up -d --build fastapi
```

### 6. Verify It's Working

Check the logs:
```bash
docker logs medical-bot --tail 50
```

You should see:
```
INFO:app.translator:Google Translate client initialized successfully with API Key
```

## How It Works

Once configured, the bot will:
1. **Auto-detect** the language of incoming messages
2. **Translate** non-English messages to English
3. **Process** with the AI model (in English)
4. **Translate** the response back to the original language

Supports: **Amharic (አማርኛ), Afan Oromo, Tigrinya (ትግርኛ), Somali, and 100+ other languages!**

## Testing

Send messages in different languages:
- **English**: "I have a headache"
- **Amharic**: "ራስ ይምታል"
- **Afan Oromo**: "Mataan na dhukkuba"
- **Tigrinya**: "ርእሲ የቐልዓለይ"
- **Somali**: "Madax ayaa i xanuunaya"

The bot should respond in the same language you used!

## Cost Information

- Google Cloud Translation API pricing: https://cloud.google.com/translate/pricing
- Free tier: **500,000 characters per month** for free
- After free tier: **$20 per million characters**
- A typical message is ~100 characters = 10,000 free messages/month

## Troubleshooting

### Translation not working?
1. Check logs: `docker logs medical-bot --tail 100`
2. Verify API key is set: `docker exec medical-bot env | grep GOOGLE_TRANSLATE`
3. Ensure Cloud Translation API is enabled in Google Cloud Console
4. Check API key restrictions (if any)

### Bot works but only in English?
- The bot will work in English-only mode if API key is not set
- Check logs for warnings about missing `GOOGLE_TRANSLATE_API_KEY`

## Security Best Practices

✅ **DO:**
- Use `.env` file and add it to `.gitignore`
- Restrict API key to only Cloud Translation API
- Rotate keys periodically
- Monitor usage in Google Cloud Console

❌ **DON'T:**
- Commit API keys to git
- Share API keys publicly
- Use the same key for multiple projects

## Alternative: Testing Without API Key

The bot will still work without Google Translate API credentials, but:
- It will only respond in English
- Non-English messages won't be translated
- You'll see warnings in the logs

This is useful for development/testing before setting up translation.
