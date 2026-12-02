
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional, Any


def utc_now():
    return datetime.now(timezone.utc).isoformat()


@dataclass
class CoinSnapshot:
    mint: str
    symbol: str
    name: str

    age_minutes: Optional[float] = None

    mint_authority_open: Any = None
    freeze_authority_open: Any = None

    lp_locked_or_burned_pct: Any = None
    linked_wallet_network: Any = None

    top10_holding_pct: Any = None
    dev_holding_pct: Any = None
    flagged_early_wallets_pct: Any = None

    liquidity_usd: Any = None
    fdv_usd: Any = None
    lp_jump_1h_pct: Any = None
    trades_per_hour: Any = None
    volume_1h_usd: Any = None

    price_change_5m_pct: Any = None
    lp_change_pct: Any = None

    scan_count: int = 0

    first_seen_at: str = field(default_factory=utc_now)

    narrative: Any = None


@dataclass
class AgentResult:
    agent: str
    veto: bool
    reason: str
    evidence: str = ""
    checked_at: str = field(default_factory=utc_now)


@dataclass
class Decision:
    mint: str
    symbol: str
    verdict: str
    named_risk: str
    reasons: list
    decided_at: str = field(default_factory=utc_now)


@dataclass
class PaperPosition:
    mint: str
    symbol: str
    entry_price: float
    ticket_usd: float = 20.0
    opened_at: str = field(default_factory=utc_now)
    half_taken: bool = False
    peak_gain_pct: float = 0.0
    status: str = "OPEN"
