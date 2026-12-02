
import requests
from datetime import datetime, timezone
from models import CoinSnapshot


PUMP_API = "https://frontend-api-v3.pump.fun/coins"


class PumpFunDataProvider:

    def __init__(self):
        self.session = requests.Session()

        self.session.headers.update({
            "User-Agent": "Mozilla/5.0",
            "Accept": "application/json",
            "Origin": "https://pump.fun",
            "Referer": "https://pump.fun/"
        })

        self.scan_counts = {}

    def fetch_new_coins(self):

        response = None

        try:
            params = {
                "offset": 0,
                "limit": 50,
                "sort": "created_timestamp",
                "order": "DESC",
                "includeNsfw": "false"
            }

            response = self.session.get(
                PUMP_API,
                params=params,
                timeout=20
            )

            response.raise_for_status()

            data = response.json()

            if not isinstance(data, list):
                raise ValueError("Beklenmeyen API yanıtı")

            coins = []

            for item in data:

                mint = item.get("mint")

                if not mint:
                    continue

                self.scan_counts[mint] = (
                    self.scan_counts.get(mint, 0) + 1
                )

                created = item.get("created_timestamp")
                age_minutes = None

                if created is not None:
                    try:
                        timestamp = float(created)

                        if timestamp > 1000000000000:
                            timestamp /= 1000

                        age_minutes = max(
                            0,
                            (
                                datetime.now(timezone.utc).timestamp()
                                - timestamp
                            ) / 60
                        )

                    except (ValueError, TypeError):
                        age_minutes = None

                coin = CoinSnapshot(
                    mint=mint,
                    symbol=item.get("symbol") or "UNKNOWN",
                    name=item.get("name") or "Unknown",

                    age_minutes=age_minutes,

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

                    scan_count=self.scan_counts[mint],
                    narrative=None
                )

                coins.append(coin)

            print(
                "PUMPFUN DATA RECEIVED:",
                len(coins),
                "coins",
                flush=True
            )

            return coins

        except requests.exceptions.HTTPError as e:

            print("PUMPFUN HTTP ERROR:", e, flush=True)

            if response is not None:
                print(
                    "SERVER RESPONSE:",
                    response.text[:1000],
                    flush=True
                )

            return []

        except requests.exceptions.RequestException as e:

            print("PUMPFUN CONNECTION ERROR:", e, flush=True)
            return []

        except Exception as e:

            print("DATA ERROR:", repr(e), flush=True)
            return []

    def fetch_position_updates(self, positions):
        return {}


class MockDataProvider(PumpFunDataProvider):
    pass
