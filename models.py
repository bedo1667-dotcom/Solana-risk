
from dataclasses import dataclass, field
from datetime import datetime, timezone

def utc_now():
    return datetime.now(timezone.utc).isoformat()

@dataclass
class CoinSnapshot:
    mint: str
    symbol: str
    name: str
    age_minutes: float
    mint_authority_open: object
    freeze_authority_open: object
    lp_locked_or_burned_pct: object
    linked_wallet_network: object
    top10_holding_pct: object
    dev_holding_pct: object
    flagged_early_wallets_pct: object
    liquidity_usd: object
    fdv_usd: object
    lp_jump_1h_pct: object
    trades_per_hour: object
    volume_1h_usd: object
    price_change_5m_pct: float = 0.0
    lp_change_pct: float = 0.0
    scan_count: int = 0
    first_seen_at: str = field(default_factory=utc_now)
    narrative: object = None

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
