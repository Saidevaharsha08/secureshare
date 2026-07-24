from flask import Flask, render_template, request, redirect, session, send_file
import sqlite3, os, time, hmac, hashlib, uuid, platform, random
from werkzeug.security import generate_password_hash, check_password_hash
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
import struct

# AI Anomaly Detection & Blockchain Audit Integration
from ai.anomaly import detect_anomaly
from blockchain.chain import add_block, get_chain, verify_chain

UPLOAD = "encrypted"
DECRYPTED = "decrypted"

os.makedirs(UPLOAD, exist_ok=True)
os.makedirs(DECRYPTED, exist_ok=True)

# ---------------- KEY BOOTSTRAPPING ----------------
def ensure_keys_exist():
    """Generates cryptographic RSA & Fernet keys automatically if missing."""
    keys = ["private_key.pem", "public_key.pem", "fernet_key.txt", "secret_key.txt"]
    if not all(os.path.exists(k) for k in keys):
        # Generate RSA Keys
        priv = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        pub = priv.public_key()

        with open("private_key.pem", "wb") as f:
            f.write(priv.private_bytes(
                serialization.Encoding.PEM,
                serialization.PrivateFormat.PKCS8,
                serialization.NoEncryption()
            ))

        with open("public_key.pem", "wb") as f:
            f.write(pub.public_bytes(
                serialization.Encoding.PEM,
                serialization.PublicFormat.SubjectPublicKeyInfo
            ))

        # Generate Fernet Key
        with open("fernet_key.txt", "wb") as f:
            f.write(Fernet.generate_key())

        # Generate Secret HMAC Key
        with open("secret_key.txt", "w") as f:
            f.write("supersecretkey_steganographic_hmac_2026")

ensure_keys_exist()

app = Flask(__name__)
app.secret_key = "secret_zero_trust_session_key"

# ---------------- LOAD KEYS ----------------
cipher = Fernet(open("fernet_key.txt", "rb").read().strip())
secret_key = open("secret_key.txt", "r").read().strip().encode()

private_key = serialization.load_pem_private_key(
    open("private_key.pem", "rb").read(), password=None
)

public_key = serialization.load_pem_public_key(
    open("public_key.pem", "rb").read()
)

# Initial Genesis Block for Immutable Audit Ledger
if not get_chain():
    add_block("Genesis Security Block Initialized")

# ---------------- DEVICE FINGERPRINT ----------------
def get_device_id():
    return str(uuid.getnode()) + platform.node()

# ---------------- RISK ENGINE WITH AI ANOMALY ----------------
def calculate_risk(tampered, unknown_device, file_size=0):
    base_risk = (70 if tampered else 0) + (30 if unknown_device else 0)
    
    # Run AI Anomaly Model
    is_anomaly = detect_anomaly(file_size, 1 if unknown_device else 0)
    ai_risk = 20 if is_anomaly else 0
    
    total_risk = min(100, base_risk + ai_risk)
    return total_risk, is_anomaly

# ---------------- TRUST SCORE ----------------
def calculate_trust(user):
    conn = sqlite3.connect("db.db")
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM logs WHERE action LIKE '%Tamper%' OR action LIKE '%Blocked%'")
    tamper_count = c.fetchone()[0]
    conn.close()
    return max(0, 100 - tamper_count * 20)

# ---------------- DATABASE INIT ----------------
def init_db():
    conn = sqlite3.connect("db.db")
    c = conn.cursor()

    c.execute("CREATE TABLE IF NOT EXISTS users (username TEXT, password TEXT)")

    c.execute("""
    CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY,
        sender TEXT,
        receiver TEXT,
        filepath TEXT,
        status TEXT,
        device TEXT,
        timestamp REAL,
        expiry REAL,
        downloads INTEGER DEFAULT 0
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS logs (
        id INTEGER PRIMARY KEY,
        file TEXT,
        action TEXT,
        time REAL
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS devices (
        user TEXT,
        device_id TEXT,
        trusted INTEGER
    )
    """)

    conn.commit()
    conn.close()

init_db()

# ---------------- AUTH ----------------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = request.form["user"]
        pwd = request.form["pwd"]

        conn = sqlite3.connect("db.db")
        c = conn.cursor()
        c.execute("SELECT password FROM users WHERE username=?", (user,))
        data = c.fetchone()
        conn.close()

        if data and check_password_hash(data[0], pwd):
            session["user"] = user
            add_block(f"User Logged In: {user}")
            return redirect("/home")

    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        user = request.form["user"]
        pwd = generate_password_hash(request.form["pwd"])

        conn = sqlite3.connect("db.db")
        c = conn.cursor()
        c.execute("INSERT INTO users VALUES (?,?)", (user, pwd))
        conn.commit()
        conn.close()

        add_block(f"New User Registered: {user}")
        return redirect("/")

    return render_template("register.html")

@app.route("/logout")
def logout():
    user = session.get("user", "Unknown")
    add_block(f"User Logged Out: {user}")
    session.clear()
    return redirect("/")

# ---------------- HOME ----------------
@app.route("/home")
def home():
    if "user" not in session:
        return redirect("/")
    return render_template("home.html")

# ---------------- SEND FILE ----------------
@app.route("/send", methods=["POST"])
def send():
    if "user" not in session:
        return redirect("/")

    sender = session["user"]
    receiver = request.form["receiver"]
    file = request.files["file"]

    data = file.read()
    file_size = len(data)

    # 🔐 STEGANOGRAPHY (watermark)
    watermark = f"\n--Sent by {sender}--"
    data += watermark.encode()

    encrypted = cipher.encrypt(data)
    mac = hmac.new(secret_key, encrypted, hashlib.sha256).digest()

    signature = private_key.sign(
        mac,
        padding.PSS(mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH),
        hashes.SHA256()
    )

    device_id = get_device_id()

    package = (
        struct.pack("I", len(mac)) + mac +
        struct.pack("I", len(signature)) + signature +
        struct.pack("I", len(device_id.encode())) + device_id.encode() +
        encrypted
    )

    filename = file.filename
    path = os.path.abspath(os.path.join(UPLOAD, filename + ".secure"))

    with open(path, "wb") as f:
        f.write(package)

    expiry = time.time() + 300  # 5 min expiry

    conn = sqlite3.connect("db.db")
    c = conn.cursor()

    c.execute("""
    INSERT INTO messages VALUES (NULL,?,?,?,?,?,?,?,?)
    """, (sender, receiver, path, "sent", device_id, time.time(), expiry, 0))

    c.execute("INSERT INTO logs VALUES (NULL,?,?,?)",
              (filename, f"File Sent to {receiver} ({file_size} B)", time.time()))

    conn.commit()
    conn.close()

    # Blockchain Audit Block
    add_block(f"File Encrypted & Sent: {filename} from {sender} to {receiver}")

    return redirect("/dashboard")

# ---------------- OTP ----------------
@app.route("/request_otp/<msg_id>")
def request_otp(msg_id):
    if "user" not in session:
        return redirect("/")
    otp = str(random.randint(100000, 999999))
    session["otp"] = otp
    session["msg_id"] = msg_id
    print("OTP:", otp)
    return render_template("otp.html")

@app.route("/verify_otp", methods=["POST"])
def verify_otp():
    if "user" not in session:
        return redirect("/")
    if request.form["otp"] == session.get("otp"):
        return redirect(f"/download/{session['msg_id']}")
    return "❌ Invalid OTP"

# ---------------- DOWNLOAD FILE ----------------
@app.route("/download/<msg_id>")
def download(msg_id):
    if "user" not in session:
        return redirect("/")

    conn = sqlite3.connect("db.db")
    c = conn.cursor()
    c.execute("SELECT filepath, expiry, downloads FROM messages WHERE id=?", (msg_id,))
    res = c.fetchone()

    if not res:
        conn.close()
        return "❌ File Not Found"

    path, expiry, downloads = res

    if time.time() > expiry:
        conn.close()
        return "❌ File Expired"

    if downloads >= 2:
        conn.close()
        return "❌ Download Limit Reached"

    if not os.path.exists(path):
        conn.close()
        return "❌ File Storage Missing"

    with open(path, "rb") as f:
        package = f.read()

    try:
        offset = 0

        mac_len = struct.unpack("I", package[offset:offset+4])[0]
        offset += 4
        mac = package[offset:offset+mac_len]
        offset += mac_len

        sig_len = struct.unpack("I", package[offset:offset+4])[0]
        offset += 4
        signature = package[offset:offset+sig_len]
        offset += sig_len

        dev_len = struct.unpack("I", package[offset:offset+4])[0]
        offset += 4
        device = package[offset:offset+dev_len].decode()
        offset += dev_len

        encrypted = package[offset:]
        file_size = len(encrypted)

        tampered = False
        if mac != hmac.new(secret_key, encrypted, hashlib.sha256).digest():
            tampered = True
            c.execute("INSERT INTO logs VALUES (NULL,?,?,?)",
                      (os.path.basename(path), "Tampering Detected", time.time()))
            conn.commit()
            conn.close()
            add_block(f"SECURITY ALERT: Tampering Detected in {os.path.basename(path)}")
            return redirect("/tampered")

        public_key.verify(
            signature, mac,
            padding.PSS(mgf=padding.MGF1(hashes.SHA256()),
                        salt_length=padding.PSS.MAX_LENGTH),
            hashes.SHA256()
        )

        current_device = get_device_id()
        unknown_device = (current_device != device)
        risk, is_anomaly = calculate_risk(tampered, unknown_device, file_size)

        if risk >= 70:
            c.execute("INSERT INTO logs VALUES (NULL,?,?,?)",
                      (os.path.basename(path), f"Blocked High Risk ({risk}%)", time.time()))
            conn.commit()
            conn.close()
            add_block(f"SECURITY BLOCK: Access Denied for Risk Score {risk}%")
            return redirect("/blocked")

        # DEVICE TRUST
        c.execute("SELECT trusted FROM devices WHERE user=? AND device_id=?",
                  (session["user"], device))
        data = c.fetchone()

        if not data:
            alert = "⚠️ New Device"
            c.execute("INSERT INTO devices VALUES (?,?,?)",
                      (session["user"], device, 0))
        elif data[0] == 0:
            alert = "⚠️ Untrusted Device"
        else:
            alert = "✅ Trusted Device"

        if is_anomaly:
            alert += " | 🤖 AI Anomaly Detected"

        ip = request.remote_addr or "127.0.0.1"

        decrypted = cipher.decrypt(encrypted)

        original_name = os.path.basename(path).replace(".secure", "")
        output = os.path.join(DECRYPTED, original_name)

        with open(output, "wb") as f:
            f.write(decrypted)

        # update downloads
        c.execute("UPDATE messages SET downloads = downloads + 1 WHERE id=?", (msg_id,))

        c.execute("INSERT INTO logs VALUES (NULL,?,?,?)",
                  (original_name, f"{alert} | Risk:{risk}% | IP:{ip}", time.time()))

        conn.commit()
        conn.close()

        # Add to Blockchain Audit Ledger
        add_block(f"File Decrypted & Downloaded: {original_name} by {session['user']}")

        return send_file(output, as_attachment=True)

    except Exception as e:
        conn.close()
        return redirect("/tampered")

# ---------------- BLOCK PAGE ----------------
@app.route("/blocked")
def blocked():
    return "<h1>🚫 Access Blocked (High Risk Security Engine)</h1>"

# ---------------- TAMPER PAGE ----------------
@app.route("/tampered")
def tampered():
    return render_template("tampered.html")

# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/")

    conn = sqlite3.connect("db.db")
    c = conn.cursor()

    c.execute("SELECT * FROM messages WHERE sender=? OR receiver=?",
              (session["user"], session["user"]))
    msgs = c.fetchall()

    c.execute("SELECT * FROM logs ORDER BY id DESC")
    logs = c.fetchall()

    conn.close()

    device = get_device_id()
    trust = calculate_trust(session["user"])
    risk = 0

    return render_template(
        "dashboard.html",
        msgs=msgs,
        logs=logs,
        device=device,
        alert="Active Zero-Trust",
        trust=trust,
        risk=risk,
        blockchain_ledger=get_chain(),
        chain_valid=verify_chain()
    )

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)