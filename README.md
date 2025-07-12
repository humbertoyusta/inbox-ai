## Inbox AI

Capabilities:
* Process messages from gmail inbox and telegram bot.
* Transcribes telegram voice messages to text, using openai speech-to-text.
* Classifies messages and extract important entities using openai model.
* Has UI to display messages received, with several filters, and sorting options

### Set up and run

1. Start database container: `docker compose up -d`
2. Create venv and install server deps `python -m venv .venv && source .venv/bin/activate && pip install -e server`
3. Migrate DB `prisma migrate deploy`
4. Set up telegram bot and openai api keys in `server/.env`
5. Set up google oauth2 credentials with Gmail API read access json in `server/src/integrations/gmail/credentials-oauth2.json`
6. Start back-end Server `python -m server.src.main`
7. In another terminal, start front-end server, `cd webgui && npm i && npm run dev`

![Screenshot of Inbox AI](inbox-ai-screenshot.png)