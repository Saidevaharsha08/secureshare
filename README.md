# 🛡️ Zero-Trust Cryptographic Secure File Transfer System

![Python Version](https://img.shields.io/badge/python-3.9%2B-blue.svg)
![Framework](https://img.shields.io/badge/framework-Flask-lightgrey.svg)
![Security](https://img.shields.io/badge/cryptography-AES--256%20%7C%20RSA--256%20PSS-green.svg)
![Audit](https://img.shields.io/badge/blockchain-Immutable%20Ledger-orange.svg)
![AI](https://img.shields.io/badge/ai-Isolation%20Forest%20Anomaly-purple.svg)
![License](https://img.shields.io/badge/license-MIT-brightgreen.svg)

An enterprise-grade, **Zero-Trust Cryptographic Secure File Transfer Web Application** featuring multi-layered envelope encryption, digital signatures, steganographic watermarking, device fingerprinting, dynamic AI risk assessment, and an immutable SHA-256 blockchain audit trail.

---

## ✨ Key Features & Architecture

- 🔐 **Multi-Layer Cryptographic Packaging**:
  - **Fernet (AES-128 / CBC)** symmetric payload encryption.
  - **HMAC-SHA256** message authentication for tamper detection.
  - **RSA-256 PSS (Probabilistic Signature Scheme)** digital signatures for sender verification & non-repudiation.
- 🎨 **Steganographic Watermarking**:
  - Embeds dynamic sender verification metadata into binary data payloads before encryption.
- 🔗 **Immutable Blockchain Audit Trail**:
  - Every file transaction (Send, Download, Tamper, Block) is cryptographically hashed and chained into a local SHA-256 ledger.
- 🤖 **AI Anomaly Detection Engine**:
  - Integrates an **Isolation Forest** machine learning model to score transfer behavior, detecting unusual file sizes and unverified device transfers.
- 💻 **Hardware & Device Fingerprinting**:
  - Tracks MAC/Node hardware UUIDs and calculates real-time Trust Scores (0–100%).
- ⏳ **Time-to-Live (TTL) & One-Time Passcode (OTP)**:
  - 5-minute file expiration countdown.
  - Mandatory random 6-digit OTP verification upon download.
  - Strict maximum download limits (2 downloads max per link).
- 📊 **Security Operations Center (SOC) Dashboard**:
  - Live security timeline logs, dynamic risk gauges, user trust score tracking, and verified blockchain block visualization.

---

## 🏗 System Security Workflow

```
       ┌────────────────────────────────────────────────────────┐
       │                File Upload (Sender)                    │
       └──────────────────────────┬─────────────────────────────┘
                                  │
                  1. Embed Steganographic Metadata
                                  │
                  2. Encrypt Payload via Fernet AES
                                  │
                  3. Compute HMAC-SHA256 Integrity Mac
                                  │
                  4. Sign HMAC with RSA-256 PSS Private Key
                                  │
                  5. Pack Binary Struct: [MAC|Sig|DeviceID|Payload]
                                  │
                  6. Mine SHA-256 Block to Blockchain Ledger
                                  │
       ┌──────────────────────────▼─────────────────────────────┐
       │               Verification & Download (Receiver)        │
       └──────────────────────────┬─────────────────────────────┘
                                  │
                  1. Verify 6-Digit One-Time Passcode (OTP)
                                  │
                  2. Extract Binary Struct & Check TTL Expiry
                                  │
                  3. Verify HMAC & RSA Public Key Signature
                                  │
                  4. Evaluate Device Fingerprint + AI Anomaly Score
                                  │
           ┌──────────────────────┴──────────────────────┐
           │                                             │
   [Risk < 70%]                                   [Risk >= 70%]
           │                                             │
    Decrypt & Serve                             Block & Log Tamper Block
```

---

## 📁 Repository Structure

```
.
├── ai/
│   └── anomaly.py          # Isolation Forest ML Anomaly Detector
├── api/
│   └── index.py            # Vercel Serverless Function Entrypoint
├── blockchain/
│   └── chain.py            # SHA-256 Immutable Audit Ledger Engine
├── routes/
│   └── file_routes.py      # Modular route handlers
├── security/
│   ├── device.py           # Device Hardware Fingerprinting
│   ├── hashing.py          # File Hashing Utilities
│   └── signature.py       # RSA-256 PSS Signature Sign/Verify
├── static/
│   └── style.css           # Modern Dark UI Theme & Design Tokens
├── templates/
│   ├── dashboard.html      # SOC Control Dashboard & Blockchain View
│   ├── home.html           # Main Application Portal
│   ├── login.html          # Authentication Interface
│   ├── register.html       # User Registration Interface
│   ├── otp.html            # 6-Digit OTP Verification Screen
│   └── tampered.html       # Tampering Security Alert Screen
├── .gitignore              # Ignores PEM keys, DBs, and uploaded files
├── app.py                  # Main Flask Web Application & Key Bootstrapper
├── generate_keys.py        # Independent Cryptographic Key Generator
├── render.yaml             # Render Blueprint Configuration
├── requirements.txt        # Production Dependencies
├── vercel.json             # Vercel Serverless Routing Config
└── README.md               # Documentation
```

---

## 🚀 Quick Start (Local Setup)

### 1. Clone & Install Dependencies
```bash
git clone https://github.com/your-username/secure-file-transfer.git
cd secure-file-transfer
pip install -r requirements.txt
```

### 2. Run Application
Keys and database are automatically bootstrapped on first launch:
```bash
python app.py
```
Open your browser and navigate to `http://127.0.0.1:5000`.

---

## ☁️ Cloud Deployment

### ⚡ Deploy on Vercel
1. Install Vercel CLI or import repository on [Vercel Dashboard](https://vercel.com).
2. Run:
   ```bash
   vercel
   ```
3. Vercel will automatically detect `vercel.json` and deploy using `@vercel/python`.

### 🔮 Deploy on Render
1. Connect your repository to [Render](https://render.com).
2. Select **New Web Service** -> Choose **Blueprint** (`render.yaml`).
3. Render will install dependencies via `pip install -r requirements.txt` and start the server with `gunicorn app:app`.

---

## 🛡️ License

Distributed under the MIT License. See `LICENSE` for details.
