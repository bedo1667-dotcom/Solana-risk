
import requests
from datetime import datetime, timezone
from models import CoinSnapshot

PUMP_API = "https://frontend-api-v3.pump.fun/coins"


class PumpFunDataProvider:

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 Version/17.0 Mobile/15E148 Safari/604.1",
            "Accept": "application/json",
            "Origin": "https://pump.fun",
            "Referer": "https://pump.fun/"
        })
        self.scan_counts = {}

    def fetch_new_coins(self):

        params = {
            "offset": 0,
            "limit": 50,
            "sort": "created_timestamp",
            "order": "DESC",
            "includeNsfw": "false"
        }

        try:
            response = self.session.get(
                PUMP_API,
                params=params,
                timeout=20
            )

            response.raise_for_status()
            data = response.json()

        except requests.exceptions.HTTPError as e:
            print("PUMPFUN HTTP ERROR:", e, flush=True)
            return []

        except requests.exceptions.RequestException as e:
            print("PUMPFUN CONNECTION ERROR:", e, flush=True)
            return []

        except ValueError as e:
            print("PUMPFUN JSON ERROR:", e, flush=True)
            return []

        if not isinstance(data, list):
            print("PUMPFUN: Unexpected API response format", flush=True)
            return []

        coins = []

        for item in data:

            mint = item.get("mint")

            if not mint:
                continue

            self.scan_counts[mint] = (
                self.scan_counts.get(mint, 0) + 1
            )

            age_minutes = None
            created = item.get("created_timestamp")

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
                    pass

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

                scan_count=self.scan_counts[mint],
                narrative=None
            )

            coins.append(coin)

        print(
            "PUMPFUN COINS RECEIVED:",
            len(coins),
            flush=True
        )

        return coins

    def fetch_position_updates(self, positions):
        return {}


class MockDataProvider(PumpFunDataProvider):
    pass
