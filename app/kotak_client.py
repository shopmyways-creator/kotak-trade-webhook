# kotak_client.py
# Lightweight Kotak API client helpers (not used directly by main but handy).
import os, requests, json
ACCESS_TOKEN = os.environ.get('ACCESS_TOKEN')

def get_masterscrip_paths(base_url):
    url = f"{base_url}/script-details/1.0/masterscrip/file-paths"
    headers = {'Authorization': ACCESS_TOKEN}
    r = requests.get(url, headers=headers, timeout=15)
    r.raise_for_status()
    return r.json()

def place_order(base_url, auth, sid, jdata_dict):
    url = f"{base_url}/quick/order/rule/ms/place"
    headers = {'Auth': auth, 'Sid': sid, 'neo-fin-key': 'neotradeapi', 'Content-Type': 'application/x-www-form-urlencoded'}
    from urllib.parse import urlencode
    body = urlencode({'jData': json.dumps(jdata_dict)})
    r = requests.post(url, headers=headers, data=body, timeout=15)
    return r.json()
