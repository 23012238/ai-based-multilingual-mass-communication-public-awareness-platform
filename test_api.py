import urllib.request
import json
import ssl

# 1. Login
data = json.dumps({"email": "admin@infosys.com", "password": "admin123"}).encode('utf-8')
req = urllib.request.Request("http://127.0.0.1:8000/api/v1/auth/login", data=data, headers={'Content-Type': 'application/json'})
try:
    resp = urllib.request.urlopen(req)
    token = json.loads(resp.read().decode('utf-8'))['access_token']
    
    # 2. Get deliveries
    req2 = urllib.request.Request("http://127.0.0.1:8000/api/v1/deliveries", headers={'Authorization': 'Bearer ' + token})
    resp2 = urllib.request.urlopen(req2)
    print(resp2.read().decode('utf-8'))
except urllib.error.HTTPError as e:
    print('HTTPError:', e.code)
    print(e.read().decode('utf-8'))
