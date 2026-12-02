
import time
import traceback
import config

from data import MockDataProvider
from agents import (
    RugAgent,
    SniperAgent,
    LiquidityAgent,
    NarrativeAgent,
    CourtAgent
)
from models import Decision
from ledger import Ledger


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

    vetoes = [r for r in results if r.veto]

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


def run_mock():
    ledger = Ledger()
    provider = MockDataProvider()

    print("SOLANA RISK DESK STARTED", flush=True)
    print("MOCK MODE / PAPER MODE", flush=True)
    print("NO REAL TRADES", flush=True)
    print("SCAN INTERVAL:", SCAN_INTERVAL, "SECONDS", flush=True)

    scan_number = 0

    while True:
        scan_number += 1

        print("\n==============================", flush=True)
        print("SCAN NUMBER:", scan_number, flush=True)
        print("==============================", flush=True)

        try:
            coins = provider.fetch_new_coins()

            if not coins:
                print("No coins found in this scan.", flush=True)

            for coin in coins:
                decision = assess(coin)

                ledger.record_decision(
                    decision,
                    coin.scan_count
                )

                print(
                    "\n",
                    coin.symbol,
                    decision.verdict,
                    flush=True
                )

                print("Risk:", decision.named_risk, flush=True)

                for result in decision.reasons:
                    status = "VETO" if result.veto else "CLEAR"

                    print(
                        status,
                        result.agent,
                        result.reason,
                        flush=True
                    )

                if decision.verdict == "BUY_CANDIDATE":
                    print(
                        "NOT OPENED: Human approval required.",
                        flush=True
                    )

            ledger.show_ledger()

        except Exception:
            print("SCAN ERROR:", flush=True)
            traceback.print_exc()

        print(
            "\nNext scan in",
            SCAN_INTERVAL,
            "seconds.",
            flush=True
        )

        time.sleep(SCAN_INTERVAL)


if __name__ == "__main__":
    if config.MOCK_MODE:
        run_mock()
    else:
        print(
            "LIVE MODE IS NOT IMPLEMENTED. "
            "Stopping safely.",
            flush=True
        )
