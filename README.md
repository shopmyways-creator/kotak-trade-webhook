# Kotak Neo Trading Webhook (Render Deploy Bundle)

This bundle contains a simple webhook server that accepts TradingView alerts and places
F&O orders (ATM NIFTY, qty 75) through Kotak Neo APIs. It is intended to be deployed to Render.com.

IMPORTANT:
- Rotate your ACCESS_TOKEN after uploading it here earlier.
- Do NOT store MPIN in environment variables long-term.
- This bundle is provided as-is; test using a small/test account first.

Files:
- app/main.py       : Flask server
- app/scripmaster.py: helper parsing scripts
- app/kotak_client.py: utility client functions
- Dockerfile
- render.yaml
- app/requirements.txt

Deployment (Render):
1. Create a GitHub repo and push this project.
2. Sign up on Render.com and connect your GitHub.
3. Create a new Web Service, pick this repo, set environment to Docker.
4. Add env vars on Render: ACCESS_TOKEN, MOBILE, UCC, WEBHOOK_SECRET.
5. Deploy. After Live, use https://<service>.onrender.com/webhook as TradingView webhook.
