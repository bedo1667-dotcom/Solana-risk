import os
from flask import Flask, jsonify

app = Flask(__name__)

@app.route("/")
def home():
    return """
    <!DOCTYPE html>
    <html lang="tr">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>SOLANA RISK DESK</title>
        <style>
            body {
                background:#080d16;
                color:#fff;
                font-family:Arial;
                text-align:center;
                padding:50px 15px;
            }
            h1 {color:#00e5a0;}
            .panel {
                background:#121c2b;
                padding:30px;
                border-radius:15px;
                max-width:500px;
                margin:30px auto;
            }
            .status {color:#00e5a0;font-weight:bold;}
        </style>
    </head>
    <body>
        <h1>SOLANA RISK DESK</h1>
        <div class="panel">
            <h2>Bot Dashboard</h2>
            <p class="status">WEB SERVER ACTIVE</p>
            <p>Solana Risk Desk bağlantısı başarılı.</p>
        </div>
    </body>
    </html>
    """

@app.route("/health")
def health():
    return jsonify({"status": "online"})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
