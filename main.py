
import os
import time
import traceback
import threading
from collections import deque

from flask import Flask, jsonify

from data import PumpPortalDataProvider
from agents import (
    RugAgent,
    SniperAgent,
    LiquidityAgent,
    NarrativeAgent,
    CourtAgent
)
from ledger import Ledger
from models import Decision

SCAN_INTERVAL = 60

app = Flask(__name__)
recent_coins = deque(maxlen=200)
data_lock = threading.Lock()


def assess(coin):
    results = [
        RugAgent().check(coin),
        SniperAgent().check(coin),
        LiquidityAgent().check(coin),
        NarrativeAgent().check(coin)
    ]

    court = CourtAgent().decide(coin, results)
    results.append(court)

    vetoes = [result for result in results if result.veto]
    verdict = "PASS" if vetoes else "BUY_CANDIDATE"

    named_risk = (
        vetoes[0].agent + ": " + vetoes[0].reason
        if vetoes else "No configured veto; risk remains"
    )

    return Decision(
        coin.mint,
        coin.symbol,
        verdict,
        named_risk,
        results
    )


def save_coin(coin, decision):
    item = {
        "name": str(coin.name),
        "symbol": str(coin.symbol),
        "mint": str(coin.mint),
        "age": round(coin.age_minutes or 0, 2),
        "scan_count": coin.scan_count,
        "verdict": decision.verdict,
        "risk": decision.named_risk,
        "reasons": [
            {
                "agent": str(r.agent),
                "reason": str(r.reason),
                "veto": bool(r.veto)
            }
            for r in decision.reasons
        ]
    }

    with data_lock:
        recent_coins.appendleft(item)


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
        background:#080d16;color:white;
        font-family:Arial;padding:20px;
    }
    h1 {color:#00e5a0;text-align:center}
    .status {
        text-align:center;color:#00e5a0;
        margin:20px;
    }
    .coin {
        background:#172438;
        border:1px solid #263c55;
        border-radius:12px;
        padding:16px;margin:12px 0;
        overflow-wrap:anywhere;
    }
    .pass {color:#ff6464;font-weight:bold}
    .candidate {color:#00e5a0;font-weight:bold}
    .muted {color:#9aabc0;font-size:13px}
    </style>
    </head>
    <body>
    <h1>SOLANA RISK DESK</h1>
    <div class="status">● LIVE DASHBOARD</div>
    <h3>Son Bulunan Coinler</h3>
    <div id="coins">Veriler bekleniyor...</div>

    <script>
    async function update() {
        try {
            const response = await fetch('/api/coins');
            const coins = await response.json();
            const box = document.getElementById('coins');

            if (!coins.length) {
                box.innerHTML = 'Henüz coin alınmadı.';
                return;
            }

            box.innerHTML = coins.map(c => `
                <div class="coin">
                    <h2>${c.symbol} - ${c.name}</h2>
                    <p class="${c.verdict === 'PASS' ? 'pass' : 'candidate'}">
                        ${c.verdict}
                    </p>
                    <p>Ana risk: ${c.risk}</p>
                    <p>Yaş: ${c.age} dakika</p>
                    <p>Tarama sayısı: ${c.scan_count}</p>
                    <p class="muted">Mint: ${c.mint}</p>
                    <hr>
                    ${c.reasons.map(r =>
                        `<p>${r.veto ? '⛔' : '✓'} ${r.agent}: ${r.reason}</p>`
                    ).join('')}
                </div>
            `).join('');
        } catch(e) {
            document.getElementById('coins').innerText =
                'Veri bağlantı hatası';
        }
    }

    update();
    setInterval(update, 5000);
    </script>
    </body>
    </html>
    """


@app.route("/api/coins")
def api_coins():
    with data_lock:
        return jsonify(list(recent_coins))


@app.route("/health")
def health():
    return jsonify({"status": "online"})


def start_web():
    port = int(os.environ.get("PORT", 8080))
    app.run(
        host="0.0.0.0",
        port=port,
        debug=False,
        use_reloader=False,
        threaded=True
    )


def print_decision(coin, decision):
    print("\n------------------------------", flush=True)
    print("COIN:", coin.name, flush=True)
    print("SYMBOL:", coin.symbol, flush=True)
    print("MINT:", coin.mint, flush=True)
    print("VERDICT:", decision.verdict, flush=True)
    print("MAIN RISK:", decision.named_risk, flush=True)

    for result in decision.reasons:
        status = "VETO" if result.veto else "CLEAR"
        print(
            status, "|", result.agent, "|", result.reason,
            flush=True
        )

    if decision.verdict == "BUY_CANDIDATE":
        print("NOT OPENED: Human approval required.", flush=True)


def run():
    print("SOLANA RISK DESK STARTED", flush=True)
    print("PUMPPORTAL LIVE DATA", flush=True)
    print("PAPER MODE ONLY - NO REAL TRADES", flush=True)

    threading.Thread(target=start_web, daemon=True).start()

    provider = PumpPortalDataProvider()
    ledger = Ledger()
    scan_number = 0

    while True:
        scan_number += 1
        print("SCAN NUMBER:", scan_number, flush=True)

        try:
            coins = provider.fetch_new_coins()

            if not coins:
                print("No tokens received yet.", flush=True)

            for coin in coins:
                try:
                    decision = assess(coin)

                    ledger.record_decision(
                        decision,
                        coin.scan_count
                    )

                    save_coin(coin, decision)
                    print_decision(coin, decision)

                except Exception as error:
                    print("COIN ANALYSIS ERROR:", repr(error), flush=True)

            ledger.show_ledger()

        except Exception as error:
            print("SCAN ERROR:", repr(error), flush=True)
            traceback.print_exc()

        print("Next scan in", SCAN_INTERVAL, "seconds.", flush=True)
        time.sleep(SCAN_INTERVAL)


if __name__ == "__main__":
    run()
