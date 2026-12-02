
import asyncio
import json
import threading
import time
from datetime import datetime, timezone

import websockets

from models import CoinSnapshot


PUMPPORTAL_WS = "wss://pumpportal.fun/api/data"


class PumpPortalDataProvider:

    def __init__(self):
        self.coins = {}
        self.scan_counts = {}
        self.created_times = {}

        self.lock = threading.Lock()
        self.connected = threading.Event()
        self.started = False
        self.thread = None

    def start(self):
        if self.started:
            return

        self.started = True
        self.thread = threading.Thread(
            target=self._thread_worker,
            daemon=True
        )
        self.thread.start()

    def _thread_worker(self):
        asyncio.run(self._listen_forever())

    async def _listen_forever(self):
        delay = 3

        while True:
            try:
                print("PUMPPORTAL: Connecting...", flush=True)

                async with websockets.connect(
                    PUMPPORTAL_WS,
                    ping_interval=20,
                    ping_timeout=20,
                    close_timeout=10,
                    max_size=2**22
                ) as ws:

                    await ws.send(json.dumps({
                        "method": "subscribeNewToken"
                    }))

                    self.connected.set()
                    delay = 3

                    print(
                        "PUMPPORTAL: CONNECTED",
                        flush=True
                    )
                    print(
                        "PUMPPORTAL: New token subscription active",
                        flush=True
                    )

                    async for message in ws:
                        self._handle_message(message)

            except Exception as e:
                self.connected.clear()

                print(
                    "PUMPPORTAL CONNECTION ERROR:",
                    repr(e),
                    flush=True
                )

                print(
                    "Reconnecting in",
                    delay,
                    "seconds",
                    flush=True
                )

                await asyncio.sleep(delay)
                delay = min(delay * 2, 60)

    def _handle_message(self, message):
        try:
            item = json.loads(message)

            if not isinstance(item, dict):
                return

            mint = item.get("mint")

            if not mint:
                return

            tx_type = item.get("txType")

            if tx_type and tx_type != "create":
                return

            with self.lock:

                if mint in self.coins:
                    return

                coin = CoinSnapshot(
                    mint=mint,
                    symbol=item.get("symbol") or "UNKNOWN",
                    name=item.get("name") or "Unknown",

                    age_minutes=0,

                    mint_authority_open=None,
                    freeze_authority_open=None,
                    lp_locked_or_burned_pct=None,
                    linked_wallet_network=None,
                    top10_holding_pct=None,
                    dev_holding_pct=None,
                    flagged_early_wallets_pct=None,

                    liquidity_usd=None,
                    fdv_usd=None,
                    lp_jump_1h_pct=None,
                    trades_per_hour=None,
                    volume_1h_usd=None,

                    price_change_5m_pct=None,
                    lp_change_pct=None,

                    scan_count=0,
                    narrative=None
                )

                self.coins[mint] = coin
                self.scan_counts[mint] = 0
                self.created_times[mint] = time.time()

            print(
                "NEW TOKEN:",
                coin.symbol,
                "|",
                mint,
                flush=True
            )

        except Exception as e:
            print(
                "TOKEN PARSE ERROR:",
                repr(e),
                flush=True
            )

    def fetch_new_coins(self):
        self.start()

        if not self.connected.wait(timeout=10):
            print(
                "WARNING: PumpPortal connection not confirmed yet.",
                flush=True
            )

        now = time.time()
        result = []

        with self.lock:

            expired = []

            for mint, coin in self.coins.items():

                created_at = self.created_times.get(mint, now)
                age_minutes = max(0, (now - created_at) / 60)

                if age_minutes > 60:
                    expired.append(mint)
                    continue

                self.scan_counts[mint] = (
                    self.scan_counts.get(mint, 0) + 1
                )

                coin.age_minutes = age_minutes
                coin.scan_count = self.scan_counts[mint]

                result.append(coin)

            for mint in expired:
                self.coins.pop(mint, None)
                self.scan_counts.pop(mint, None)
                self.created_times.pop(mint, None)

        print(
            "PUMPPORTAL DATA:",
            len(result),
            "tracked tokens",
            flush=True
        )

        return result

    def fetch_position_updates(self, positions):
        return {}
