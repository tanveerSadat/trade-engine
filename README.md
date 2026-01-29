# Trade Engine

A modular automated trading system built in Python.


## Virtual Environment

python -m venv venv
source venv/bin/activate # Mac/Linux
venv\Scripts\activate # Windows

## Architecture

The system is separated into layers:
- `core/` — shared models and interfaces (MVP)
- `market_data/` — live and historical data providers (MVP)
- `strategy/` — trading decision logic (MVP)
- `risk/` — trade validation and sizing
- `broker/` — order execution (MVP)
- `portfolio/` — position tracking (MVP)
- `backtester/` — historical simulation

## Modes

- Backtest mode
- Paper trading mode (MVP)
- Live trading mode