
import sqlite3
from datetime import datetime, timezone
import config

class Ledger:

    def __init__(self):
        self.db = sqlite3.connect(config.DATABASE_PATH)
        self.db.row_factory = sqlite3.Row
        self.create_tables()

    def create_tables(self):

        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY,
            ts TEXT,
            mint TEXT,
            symbol TEXT,
            verdict TEXT,
            named_risk TEXT,
            scan_count INTEGER
        );

        CREATE TABLE IF NOT EXISTS agent_events (
            id INTEGER PRIMARY KEY,
            scan_id INTEGER,
            agent TEXT,
            veto INTEGER,
            reason TEXT,
            evidence TEXT
        );

        CREATE TABLE IF NOT EXISTS paper_positions (
            id INTEGER PRIMARY KEY,
            mint TEXT,
            symbol TEXT,
            ticket_usd REAL,
            status TEXT,
            opened_at TEXT,
            closed_at TEXT,
            pnl_usd REAL DEFAULT 0,
            exit_reason TEXT
        );
        """)
        self.db.commit()

    def record_decision(self, decision, scan_count):

        cur = self.db.execute("""
        INSERT INTO scans
        (ts,mint,symbol,verdict,named_risk,scan_count)
        VALUES (?,?,?,?,?,?)
        """, (
            decision.decided_at,
            decision.mint,
            decision.symbol,
            decision.verdict,
            decision.named_risk,
            scan_count
        ))

        scan_id = cur.lastrowid

        for r in decision.reasons:
            self.db.execute("""
            INSERT INTO agent_events
            (scan_id,agent,veto,reason,evidence)
            VALUES (?,?,?,?,?)
            """, (
                scan_id, r.agent, int(r.veto),
                r.reason, r.evidence
            ))

        self.db.commit()

    def threat_costs(self):

        rows = self.db.execute("""
        SELECT agent,
        COUNT(*) AS veto_count
        FROM agent_events
        WHERE veto=1
        GROUP BY agent
        ORDER BY veto_count DESC
        """).fetchall()

        return [dict(r) for r in rows]

    def show_ledger(self):

        rows = self.db.execute("""
        SELECT symbol,verdict,named_risk
        FROM scans ORDER BY id DESC LIMIT 20
        """).fetchall()

        print("\\n=== DECISION LEDGER ===")

        for r in rows:
            print(
                r["symbol"],
                r["verdict"],
                r["named_risk"]
            )

        print("\\n=== THREAT COSTS ===")

        for r in self.threat_costs():
            print(
                r["agent"],
                "Vetoes:",
                r["veto_count"]
            )
