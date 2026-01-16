from flask import Flask, jsonify, request
import time, requests, os, json  # Đã thêm thư viện json
from jose import jwt

# ---- OIDC config ----
ISSUER   = os.getenv("OIDC_ISSUER",   "http://keycloak:8080/realms/master")
AUDIENCE = os.getenv("OIDC_AUDIENCE", "myapp")
JWKS_URL = f"{ISSUER}/protocol/openid-connect/certs"

# ---- JWKS cache ----
_JWKS = None
_JWKS_TS = 0

def get_jwks():
    global _JWKS, _JWKS_TS
    now = time.time()
    # Cache JWKS trong 300 giây để tránh gọi Keycloak quá nhiều
    if (not _JWKS) or (now - _JWKS_TS > 300):
        try:
            resp = requests.get(JWKS_URL, timeout=5)
            resp.raise_for_status()
            _JWKS = resp.json()
            _JWKS_TS = now
        except Exception as e:
            print(f"Error fetching JWKS: {e}")
            # Nếu lỗi thì trả về None hoặc cache cũ nếu có
            pass
    return _JWKS

def verify_token(auth_header: str):
    if not auth_header or not auth_header.lower().startswith("bearer "):
        raise ValueError("Missing or invalid Authorization header")
    
    token = auth_header.split(" ", 1)[1].strip()
    
    # Lấy key ID từ header của token
    try:
        unverified = jwt.get_unverified_header(token)
    except Exception:
        raise ValueError("Invalid token header")
        
    kid = unverified.get("kid")
    jwks = get_jwks()
    
    if not jwks:
        raise ValueError("JWKS not available")

    key = None
    for k in jwks.get("keys", []):
        if k.get("kid") == kid:
            key = k
            break
            
    if not key:
        raise ValueError("JWKS key not found for kid")
    
    # Giải mã và xác thực token
    payload = jwt.decode(token, key, algorithms=["RS256"], audience=AUDIENCE, issuer=ISSUER, options={"verify_at_hash": False})
    return payload

app = Flask(__name__)

# --- API Public ---
@app.get("/hello")
def hello():
    return jsonify(message="Hello from App Server! (public)")

# --- PHẦN MỞ RỘNG: API /student ---
@app.get("/student")
def student():
    try:
        # Đọc file students.json nằm cùng thư mục với app.py
        # encoding='utf-8' để hỗ trợ tiếng Việt
        with open("students.json", "r", encoding="utf-8") as f:
            data = json.load(f)
        return jsonify(data)
    except FileNotFoundError:
        return jsonify(error="File students.json not found"), 404
    except Exception as e:
        return jsonify(error=str(e)), 500
# ----------------------------------

# --- API Bảo mật (Cần Token) ---
@app.get("/secure")
def secure():
    try:
        payload = verify_token(request.headers.get("Authorization"))
        return jsonify(
            message="Secure resource OK",
            sub=payload.get("sub"),
            preferred_username=payload.get("preferred_username")
        )
    except Exception as e:
        return jsonify(error=str(e)), 401

if __name__ == "__main__":
    # Chạy server lắng nghe mọi IP (0.0.0.0) trên cổng 8081
    app.run(host="0.0.0.0", port=8081)