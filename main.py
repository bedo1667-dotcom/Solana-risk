
import time
import traceback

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


def assess(coin):

    results = [
        RugAgent().check(coin),
        SniperAgent().check(coin),
        LiquidityAgent().check(coin),
        NarrativeAgent().check(coin)
    ]

    court = CourtAgent().decide(coin, results)
    results.append(court)

    vetoes = [
        result for result in results
        if result.veto
    ]

    verdict = "PASS" if vetoes else "BUY_CANDIDATE"

    named_risk = (
        vetoes[0].agent + ": " + vetoes[0].reason
        if vetoes
        else "No configured veto; risk remains"
    )

    return Decision(
        coin.mint,
        coin.symbol,
        verdict,
        named_risk,
        results
    )


def print_decision(coin, decision):

    print("\n------------------------------", flush=True)
    print("COIN:", coin.name, flush=True)
    print("SYMBOL:", coin.symbol, flush=True)
    print("MINT:", coin.mint, flush=True)
    print("AGE:", round(coin.age_minutes or 0, 2), "minutes", flush=True)
    print("SCAN COUNT:", coin.scan_count, flush=True)
    print("VERDICT:", decision.verdict, flush=True)
    print("MAIN RISK:", decision.named_risk, flush=True)

    for result in decision.reasons:

        status = "VETO" if result.veto else "CLEAR"

        print(
            status,
            "|",
            result.agent,
            "|",
            result.reason,
            flush=True
        )

    if decision.verdict == "BUY_CANDIDATE":
        print(
            "NOT OPENED: Human approval required.",
            flush=True
        )


def run():

    print("\n================================", flush=True)
    print("SOLANA RISK DESK STARTED", flush=True)
    print("PUMPPORTAL LIVE DATA", flush=True)
    print("PAPER MODE ONLY", flush=True)
    print("NO REAL TRADES", flush=True)
    print("NO WALLET REQUIRED", flush=True)
    print("SCAN INTERVAL:", SCAN_INTERVAL, "SECONDS", flush=True)
    print("================================\n", flush=True)

    provider = PumpPortalDataProvider()
    ledger = Ledger()

    scan_number = 0

    while True:

        scan_number += 1

        print("\n==============================", flush=True)
        print("SCAN NUMBER:", scan_number, flush=True)
        print("==============================", flush=True)

        try:

            coins = provider.fetch_new_coins()

            if not coins:
                print(
                    "No tokens received yet. Waiting for live events.",
                    flush=True
                )

            for coin in coins:

                try:
                    decision = assess(coin)

                    ledger.record_decision(
                        decision,
                        coin.scan_count
                    )

                    print_decision(coin, decision)

                except Exception as coin_error:

                    print(
                        "COIN ANALYSIS ERROR:",
                        coin.symbol,
                        repr(coin_error),
                        flush=True
                    )

            ledger.show_ledger()

        except Exception as e:

            print("SCAN ERROR:", repr(e), flush=True)
            traceback.print_exc()

        print(
            "\nNext scan in",
            SCAN_INTERVAL,
            "seconds.",
            flush=True
        )

        time.sleep(SCAN_INTERVAL)


if __name__ == "__main__":
    run()
    if __name__ == "__main__":
        import os
        port = int(os.environ.get("PORT", 5000))
        app.run(host="0.0.0.0", port=port)
        
