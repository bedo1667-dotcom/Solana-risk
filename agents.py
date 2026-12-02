
import config
from models import AgentResult

def missing(value):
    return value is None

class RugAgent:

    def check(self, c):
        reasons = []

        if c.mint_authority_open is not False:
            reasons.append("Mint authority open or unknown")

        if c.freeze_authority_open is not False:
            reasons.append("Freeze authority open or unknown")

        if missing(c.lp_locked_or_burned_pct) or c.lp_locked_or_burned_pct < config.MIN_LP_LOCK_OR_BURN_PCT:
            reasons.append("LP lock below 95% or unknown")

        if c.linked_wallet_network is not False:
            reasons.append("Linked wallets found or unknown")

        if missing(c.top10_holding_pct) or c.top10_holding_pct > config.MAX_TOP10_HOLDING_PCT:
            reasons.append("Top 10 concentration too high")

        if missing(c.dev_holding_pct) or c.dev_holding_pct > config.MAX_DEV_HOLDING_PCT:
            reasons.append("Developer concentration too high")

        return AgentResult(
            "RUG", bool(reasons),
            "; ".join(reasons) or "RUG clear"
        )


class SniperAgent:

    def check(self, c):
        reasons = []

        if c.age_minutes < config.MIN_COIN_AGE_MINUTES:
            reasons.append("Coin younger than 20 minutes")

        if missing(c.flagged_early_wallets_pct) or c.flagged_early_wallets_pct > config.MAX_FLAGGED_EARLY_WALLETS_HOLDING_PCT:
            reasons.append("Early wallets concentration too high")

        return AgentResult(
            "SNIPER", bool(reasons),
            "; ".join(reasons) or "SNIPER clear"
        )


class LiquidityAgent:

    def check(self, c):
        reasons = []

        fields = [
            c.liquidity_usd,
            c.fdv_usd,
            c.lp_jump_1h_pct,
            c.trades_per_hour,
            c.volume_1h_usd
        ]

        if any(missing(x) for x in fields):
            reasons.append("Liquidity data missing")
        else:
            if c.liquidity_usd < config.MIN_LIQUIDITY_USD:
                reasons.append("Liquidity below $40k")

            if c.fdv_usd <= 0 or c.liquidity_usd / c.fdv_usd * 100 < config.MIN_LIQUIDITY_TO_FDV_PCT:
                reasons.append("Liquidity below 8% FDV")

            if c.lp_jump_1h_pct >= config.MAX_LP_JUMP_1H_PCT:
                reasons.append("LP jumped 20%+")

            if c.trades_per_hour < config.MIN_TRADES_PER_HOUR:
                reasons.append("Trades below 150/hour")

            if c.volume_1h_usd / c.liquidity_usd > config.MAX_VOLUME_TO_LIQUIDITY_RATIO:
                reasons.append("Volume exceeds 3x liquidity")

        return AgentResult(
            "LIQUIDITY", bool(reasons),
            "; ".join(reasons) or "LIQUIDITY clear"
        )


class NarrativeAgent:

    def check(self, c):
        n = c.narrative or {}
        reasons = []

        required = [
            "story", "stage", "shill_pattern",
            "catalysts_48h", "dev_red_flags", "evidence"
        ]

        if any(k not in n for k in required):
            reasons.append("Narrative data missing")

        if n.get("stage") != "early":
            reasons.append("Narrative not early")

        if n.get("shill_pattern") != "organic":
            reasons.append("Shilling not organic")

        if n.get("catalysts_48h"):
            reasons.append("Catalyst within 48 hours")

        if n.get("dev_red_flags"):
            reasons.append("Developer red flags")

        return AgentResult(
            "NARRATIVE", bool(reasons),
            "; ".join(reasons) or "Narrative clear",
            str(n.get("evidence", "No evidence"))
        )


class CourtAgent:

    def decide(self, c, results):

        vetoes = [r for r in results if r.veto]

        if c.scan_count < config.MIN_SCANS_BEFORE_JUDGMENT:
            return AgentResult(
                "COURT", True, "Fewer than 3 scans"
            )

        if vetoes:
            return AgentResult(
                "COURT", True,
                "PASS: " + vetoes[0].agent + " veto"
            )

        return AgentResult(
            "COURT", False,
            "BUY CANDIDATE: no configured veto"
        )


class ExitGuardAgent:

    def check(self, position, update, now_hours):

        if not update:
            return AgentResult(
                "EXIT_GUARD", True,
                "No fresh data: cannot evaluate exit"
            )

        gain = update.get("gain_pct")
        lp = update.get("lp_change_pct")
        change = update.get("price_change_5m_pct")

        if None in (gain, lp, change):
            return AgentResult(
                "EXIT_GUARD", True,
                "Incomplete exit data"
            )

        reasons = []

        if lp <= config.EXIT_LP_DROP_PCT:
            reasons.append("LP fell 15%")

        if change <= config.EXIT_DROP_5M_PCT:
            reasons.append("5 minute drop 12%")

        if gain <= config.HARD_STOP_PCT:
            reasons.append("Hard stop")

        if position.half_taken and position.peak_gain_pct - gain >= config.TRAILING_DRAWDOWN_AFTER_HALF_PCT:
            reasons.append("Trailing stop")

        if now_hours >= config.TIME_STOP_HOURS:
            reasons.append("24 hour time stop")

        return AgentResult(
            "EXIT_GUARD", bool(reasons),
            "; ".join(reasons) or "Position safe"
        )
