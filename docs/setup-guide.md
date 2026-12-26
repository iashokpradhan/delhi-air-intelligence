# Setup Guide — Things Ash Needs To Do

Muse can build code, SQL, dashboard files and n8n workflow changes when the n8n tab is shared. Some steps need Ash because they use his laptop, accounts, passwords or API keys.

## 1. Keep n8n and PostgreSQL running

For hourly automation on the local laptop:
- Keep the laptop on and connected to internet.
- Keep n8n running.
- Keep PostgreSQL running.
- Do not close the database service.

If the laptop sleeps, hourly collection will pause. That is normal for a local free setup.

## 2. data.gov.in API key

Ash needs to:
1. Log in to data.gov.in.
2. Generate or copy his API key.
3. Paste the key only inside n8n credentials or a local `.env` file.
4. Never paste the key in GitHub, screenshots or chat.

Muse should not ask for the raw key in chat.

## 3. PostgreSQL password

Ash needs to keep the PostgreSQL password in:
- n8n credential store, or
- local `.env` file that is not uploaded to GitHub.

Do not commit `.env` to GitHub.

## 4. Supabase account, only if public dashboard is needed

Local PostgreSQL is enough for building. For a public dashboard link:
1. Create a free Supabase project.
2. Create the same tables there.
3. Copy the database connection string into Streamlit secrets or Vercel environment variables.
4. Do not share the service-role key publicly.

Muse can prepare SQL and app code, but account creation and secret entry must be done by Ash.

## 5. Streamlit deployment

For a free public dashboard:
1. Push the project to GitHub without secrets.
2. Connect the repo to Streamlit Community Cloud.
3. Add database secrets in Streamlit settings.
4. Deploy `app/app.py`.

## 6. Telegram alert, optional

If Telegram alerts are wanted:
1. Create a bot with BotFather.
2. Copy the bot token into n8n credentials or `.env`.
3. Start a chat with the bot so it can message Ash.
4. Muse can then build the alert workflow logic.

Never publish the bot token.

## 7. GitHub repo

Ash needs to create or approve the GitHub repository. Muse can prepare all files locally first. Before pushing, check:
- No `.env`
- No API keys
- No database password
- No n8n credential export
- README links and screenshots work
