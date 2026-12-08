# Usage: ROTA_PIN=xxxxx python3 build_site.py rota.json out.html
# Encrypts rota.json (AES-GCM, PBKDF2 600k) into template.html. rota.json must contain "ft" (Franco's WhatsApp number).
import json,os,sys,base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
W=os.path.dirname(os.path.abspath(__file__))
data=open(sys.argv[1]).read();assert '"ft"' in data
salt=os.urandom(16);iv=os.urandom(12);ITER=600000
key=PBKDF2HMAC(algorithm=hashes.SHA256(),length=32,salt=salt,iterations=ITER).derive(os.environ['ROTA_PIN'].encode())
b=lambda x:base64.b64encode(x).decode()
payload=json.dumps({'enc':1,'i':ITER,'s':b(salt),'v':b(iv),'c':b(AESGCM(key).encrypt(iv,data.encode(),None))})
open(sys.argv[2],'w').write(open(W+'/template.html').read().replace('__DATA__',payload))
