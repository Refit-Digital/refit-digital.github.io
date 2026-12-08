# Usage: ROTA_PIN=xxxxx python3 decrypt.py [path-or-url] > rota.json
# Default source: the live page. Recovers the rota data from the encrypted page.
import os,sys,re,json,base64,urllib.request
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
src=sys.argv[1] if len(sys.argv)>1 else 'https://refit-digital.github.io/rota-faloria/'
html=urllib.request.urlopen(src).read().decode() if src.startswith('http') else open(src).read()
raw=json.loads(re.search(r'<script id="rota" type="application/json">(.*?)</script>',html,re.S).group(1))
b=base64.b64decode
key=PBKDF2HMAC(algorithm=hashes.SHA256(),length=32,salt=b(raw['s']),iterations=raw['i']).derive(os.environ['ROTA_PIN'].encode())
print(AESGCM(key).decrypt(b(raw['v']),b(raw['c']),None).decode())
