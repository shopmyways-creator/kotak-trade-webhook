# main.py
import os, time, json
from flask import Flask, request, jsonify
import requests, io, csv
from urllib.parse import urlencode

app = Flask(__name__)

ACCESS_TOKEN = os.environ.get("ACCESS_TOKEN")
MOBILE = os.environ.get("MOBILE")
UCC = os.environ.get("UCC")
WEBHOOK_SECRET = os.environ.get("WEBHOOK_SECRET", "please_change_me")

# In-memory cache
SESSION = {"auth": None, "sid": None, "base_url": None, "last_login": 0}
SCRAPED_SCRIPS = None
RECENT = []

def totp_login(totp_code):
    url = "https://mis.kotaksecurities.com/login/1.0/tradeApiLogin"
    headers = {
        "Authorization": ACCESS_TOKEN,
        "neo-fin-key": "neotradeapi",
        "Content-Type": "application/json"
    }
    payload = {"mobileNumber": MOBILE, "ucc": UCC, "totp": totp_code}
    r = requests.post(url, json=payload, headers=headers, timeout=15)
    r.raise_for_status()
    return r.json()['data']

def mpin_validate(view_token, view_sid, mpin):
    url = "https://mis.kotaksecurities.com/login/1.0/tradeApiValidate"
    headers = {
        "Authorization": ACCESS_TOKEN,
        "neo-fin-key": "neotradeapi",
        "sid": view_sid,
        "Auth": view_token,
        "Content-Type": "application/json"
    }
    payload = {"mpin": mpin}
    r = requests.post(url, json=payload, headers=headers, timeout=15)
    r.raise_for_status()
    return r.json()['data']

def ensure_session(totp_code, mpin=None):
    now = time.time()
    if SESSION['auth'] and now - SESSION['last_login'] < 3500:
        return
    data = totp_login(totp_code)
    view_token = data['token']
    view_sid = data['sid']
    if mpin is None:
        raise Exception("MPIN required for tradeApiValidate. Provide MPIN via secure input or set up server-side TOTP automation.")
    data2 = mpin_validate(view_token, view_sid, mpin)
    SESSION['auth'] = data2['token']
    SESSION['sid'] = data2['sid']
    SESSION['base_url'] = data2['baseUrl']
    SESSION['last_login'] = time.time()
    app.logger.info("Logged in. base_url=%s", SESSION['base_url'])

def refresh_scrip_master():
    global SCRAPED_SCRIPS
    if not SESSION['base_url']:
        raise Exception("No base_url in session; login first")
    url = f"{SESSION['base_url']}/script-details/1.0/masterscrip/file-paths"
    headers = {"Authorization": ACCESS_TOKEN}
    r = requests.get(url, headers=headers, timeout=15)
    r.raise_for_status()
    files = r.json()['data']['filesPaths']
    csv_url = next((f for f in files if 'nse_fo' in f), files[0])
    r2 = requests.get(csv_url, timeout=20)
    r2.raise_for_status()
    SCRAPED_SCRIPS = list(csv.DictReader(io.StringIO(r2.text)))

def find_nifty_atm_symbol(price):
    best = None
    best_diff = 1e12
    if not SCRAPED_SCRIPS:
        return None
    for row in SCRAPED_SCRIPS:
        sym = row.get('pTrdSymbol') or row.get('pSymbol') or row.get('symbol') or ''
        if not sym: continue
        if 'NIFTY' not in sym.upper(): continue
        try:
            strike = float(row.get('strikePrice') or row.get('strike') or 0)
        except:
            strike = 0
        diff = abs(strike - price) if strike > 0 else 0
        if diff < best_diff:
            best = (sym, row.get('pExchSeg') or 'nse_fo')
            best_diff = diff
    return best

def place_order(trading_symbol, exchange_segment, qty):
    url = f"{SESSION['base_url']}/quick/order/rule/ms/place"
    headers = {
        'Auth': SESSION['auth'],
        'Sid': SESSION['sid'],
        'neo-fin-key': 'neotradeapi',
        'Content-Type': 'application/x-www-form-urlencoded'
    }
    jdata = {
        'am': 'NO', 'dq': '0', 'es': exchange_segment,
        'mp': '0', 'pc': 'NRML', 'pf': 'N', 'pr': '0',
        'pt': 'MKT', 'qt': str(qty), 'rt': 'DAY', 'tp': '0',
        'ts': trading_symbol, 'tt': 'B'
    }
    body = urlencode({'jData': json.dumps(jdata)})
    r = requests.post(url, headers=headers, data=body, timeout=15)
    return r.json()

@app.route('/webhook', methods=['POST'])
def webhook():
    payload = request.get_json(force=True)
    if payload.get('secret') != WEBHOOK_SECRET:
        return jsonify({'error': 'unauthorized'}), 401
    price = float(payload.get('price', 0) or 0)
    totp = payload.get('totp')
    mpin = payload.get('mpin')
    if not totp:
        return jsonify({'error': 'missing totp'}), 400
    try:
        ensure_session(totp, mpin)
    except Exception as e:
        return jsonify({'error': 'login_failed', 'detail': str(e)}), 500
    try:
        if SCRAPED_SCRIPS is None:
            refresh_scrip_master()
    except Exception as e:
        return jsonify({'error': 'scripmaster_failed', 'detail': str(e)}), 500
    symbol_pair = find_nifty_atm_symbol(price)
    if not symbol_pair:
        return jsonify({'error': 'no_atm_found'}), 500
    ts, es = symbol_pair
    qty = 75
    try:
        order_resp = place_order(ts, es, qty)
    except Exception as e:
        return jsonify({'error': 'place_order_failed', 'detail': str(e)}), 500
    RECENT.insert(0, {'time': int(time.time()), 'payload': payload, 'order_resp': order_resp})
    if len(RECENT) > 200: RECENT.pop()
    return jsonify({'placed': True, 'order_resp': order_resp})

@app.route('/recent', methods=['GET'])
def recent():
    return jsonify(RECENT[:50])

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=10000)
