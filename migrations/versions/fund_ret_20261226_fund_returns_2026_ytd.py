"""Обновить доходности фондов за 2026 (YTD ~2026-12-25)

Revision ID: fund_ret_20261226
Revises: food_rest_781360
Create Date: 2026-12-26 12:40:00.000000

"""
from __future__ import annotations

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "fund_ret_20261226"
down_revision: Union[str, Sequence[str], None] = "food_rest_781360"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

YEAR = 2026

# ticker → return_pct
# биржевые: close 2025-12-30 → close 2026-12-25 (MOEX TQBR)
# RU000A109KH9 / RU000A109KS6: NAV 2025-12-30 → 2026-12-24 (T-Invest ZPIF_OTC)
# TLCN: NAV 2025-12-30 → 2026-11-30 (последняя опубликованная)
# TIND: close 2026-10-05 (листинг) → 2026-12-25 (SPBRU)
RETURNS_2026: list[tuple[str, str]] = [
    ("AKGD", "-14.2"),
    ("AKMB", "5.7"),
    ("AKME", "-12.5"),
    ("AKQU", "-13.5"),
    ("EQMX", "-12.4"),
    ("GOLD", "-9.7"),
    ("LQDT", "14.8"),
    ("OBLG", "12.1"),
    ("RU000A104172", "-2.1"),
    ("RU000A109KH9", "-0.3"),
    ("RU000A109KS6", "-4.3"),
    ("SAFE", "14.4"),
    ("SBBY", "13.4"),
    ("SBCB", "3.3"),
    ("SBCN", "11.1"),
    ("SBFR", "15.9"),
    ("SBGB", "3.3"),
    ("SBGD", "-14.2"),
    ("SBMX", "-12.4"),
    ("SBRB", "8.4"),
    ("SBRI", "-19.5"),
    ("TBRU", "7.6"),
    ("TDIV", "-5.9"),
    ("TGLD", "-14.4"),
    ("TIND", "-14.1"),
    ("TITR", "-17.7"),
    ("TLCB", "6.8"),
    ("TLCN", "6.7"),
    ("TMON", "13.8"),
    ("TMOS", "-12.1"),
    ("TOFZ", "1.8"),
    ("TPAY", "-0.05"),
    ("TRND", "-14.2"),
]

# значения после d7507f4e3872 — для downgrade
PREVIOUS_2026: list[tuple[str, str]] = [
    ("AKGD", "-6.7"),
    ("AKMB", "6.6"),
    ("AKME", "-6.9"),
    ("AKQU", "-6.5"),
    ("EQMX", "-4.7"),
    ("GOLD", "-2.6"),
    ("LQDT", "12.1"),
    ("OBLG", "11.5"),
    ("RU000A104172", "2.7"),
    ("RU000A109KH9", "3.4"),
    ("RU000A109KS6", "0.4"),
    ("SAFE", "12.4"),
    ("SBBY", "9.9"),
    ("SBCB", "1.0"),
    ("SBCN", "9.1"),
    ("SBFR", "12.9"),
    ("SBGB", "3.3"),
    ("SBGD", "-6.4"),
    ("SBMX", "-4.8"),
    ("SBRB", "9.8"),
    ("SBRI", "-10.1"),
    ("TBRU", "10.5"),
    ("TDIV", "-1.0"),
    ("TGLD", "-6.7"),
    ("TIND", "-2.1"),
    ("TITR", "-14.6"),
    ("TLCB", "5.4"),
    ("TLCN", "5.9"),
    ("TMON", "11.2"),
    ("TMOS", "-4.5"),
    ("TOFZ", "2.3"),
    ("TPAY", "2.0"),
    ("TRND", "-7.7"),
]


def _upsert(bind, ticker: str, value: str) -> None:
    exists = bind.execute(
        sa.text(
            "SELECT 1 FROM invest_fund_returns WHERE ticker = :ticker AND year = :year"
        ),
        {"ticker": ticker, "year": YEAR},
    ).first()
    params = {"ticker": ticker, "year": YEAR, "return_pct": float(value)}
    if exists:
        bind.execute(
            sa.text(
                "UPDATE invest_fund_returns SET return_pct = :return_pct "
                "WHERE ticker = :ticker AND year = :year"
            ),
            params,
        )
    else:
        bind.execute(
            sa.text(
                "INSERT INTO invest_fund_returns (ticker, year, return_pct) "
                "VALUES (:ticker, :year, :return_pct)"
            ),
            params,
        )


def upgrade() -> None:
    bind = op.get_bind()
    for ticker, value in RETURNS_2026:
        _upsert(bind, ticker, value)


def downgrade() -> None:
    bind = op.get_bind()
    for ticker, value in PREVIOUS_2026:
        _upsert(bind, ticker, value)
