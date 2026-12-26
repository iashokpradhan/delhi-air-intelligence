# Free Cloud Setup Checklist

Goal: project laptop ke bina bhi hourly update ho aur dashboard live dikhe.

Final free stack:

```text
GitHub Actions hourly script
-> Supabase PostgreSQL
-> Streamlit dashboard
```

n8n workflow local demo aur portfolio screenshot ke liye rahega. Cloud collection Python script se hogi, jo GitHub par zyada presentable hai.

## Step 1: Supabase project banao

1. supabase.com par login karo.
2. New project banao: `delhi-air-intelligence`.
3. Database password safe rakho. Chat mein mat bhejo.
4. SQL Editor kholo.
5. `sql/00_supabase_schema.sql` ka full code paste karke Run karo.

## Step 2: GitHub repository banao

1. GitHub par new public repository banao: `delhi-air-intelligence`.
2. Project folder ki files upload karo.
3. `.env` file upload mat karna.
4. API key aur database password code mein mat likhna.

## Step 3: GitHub secrets add karo

Repository Settings -> Secrets and variables -> Actions -> New repository secret.

Add:

- `DATABASE_URL`: Supabase database connection string
- `DATA_GOV_IN_API_KEY`: data.gov.in API key

## Step 4: First cloud run

1. GitHub repository mein Actions tab kholo.
2. `Hourly Delhi AQI Collection` workflow select karo.
3. `Run workflow` click karo.
4. Success hone par Supabase Table Editor mein `aqi_raw`, `weather_raw`, `ingestion_log` check karo.

## Step 5: Streamlit dashboard deploy karo

1. share.streamlit.io par login karo.
2. New app banao.
3. Repository: `delhi-air-intelligence`
4. Main file: `app/app.py`
5. App secrets mein `DATABASE_URL` add karo.
6. Deploy karo.

## Done when

- GitHub Actions hourly run success ho raha hai.
- Supabase mein har hour naye records aa rahe hain.
- Streamlit dashboard public link par khul raha hai.
- README mein dashboard link aur screenshot hai.
