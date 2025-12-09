TESTING GUIDE

1) After you deploy the service on Render and set env vars, test with curl:

curl -X POST "https://<your-service>.onrender.com/webhook" -H "Content-Type: application/json" -d '{
  "secret": "YOUR_WEBHOOK_SECRET",
  "price": "18450.25",
  "totp": "123456",
  "mpin": "xxxxxx"
}'

Replace values accordingly.

2) Check recent:
curl "https://<your-service>.onrender.com/recent"

3) Use TradingView alert JSON (set to POST) with the same body.
