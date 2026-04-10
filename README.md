# Trading Simulator Platform (Paper Trading MVP)

A full-stack **Python FastAPI** paper-trading simulator with:
- Live-ish market dashboard (mock + optional API provider integration)
- Candlestick chart with interval switching
- Virtual wallet (default ₹1,00,000)
- Buy/Sell simulation with transaction history
- Moving Average crossover strategy signals (10/50)
- SQLite persistence via SQLAlchemy
- Beginner-friendly modular architecture

---

## 1) Project Structure

```text
satta/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── wallet.py
│   │   ├── holding.py
│   │   └── trade.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── market.py
│   │   ├── trade.py
│   │   └── wallet.py
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── market.py
│   │   ├── trading.py
│   │   └── wallet.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── market_service.py
│   │   ├── strategy_service.py
│   │   └── trading_service.py
│   └── utils/
│       ├── __init__.py
│       ├── auth.py
│       └── seed_data.py
├── static/
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── tests/
│   └── test_strategy.py
├── .env.example
├── requirements.txt
└── README.md
```

---

## 2) Backend Highlights (REST API)

### Core API endpoints

- `POST /api/auth/signup` - create user + wallet
- `POST /api/auth/login` - returns JWT token
- `GET /api/market/tickers` - current market cards for assets
- `GET /api/market/candles?symbol=BTCUSDT&interval=1m&limit=100` - OHLC candles
- `GET /api/market/strategy/signals?symbol=BTCUSDT&interval=1d` - MA crossover signals
- `GET /api/wallet/me` - wallet + portfolio overview
- `GET /api/trading/history` - transaction history
- `POST /api/trading/buy` - buy at latest market price
- `POST /api/trading/sell` - sell holding at latest market price

---

## 3) Frontend Highlights

Single-page UI in plain HTML/CSS/JS:
- Dashboard cards auto-refresh every 5s
- Chart uses Plotly candlestick + BUY/SELL signal markers
- Trading panel for quantity based buy/sell
- Wallet summary and trade history table
- JWT auth form (signup/login)

---

## 4) Database Schema (SQLite)

- `users`:
  - id, email, full_name, password_hash, created_at
- `wallets`:
  - id, user_id, initial_balance, available_balance
- `holdings`:
  - id, user_id, symbol, quantity, avg_buy_price
- `trades`:
  - id, user_id, symbol, side, quantity, price, notional, created_at

Relational design keeps MVP simple while still scalable toward multi-user systems.

---

## 5) Setup Instructions (Step-by-step)

### A. Create virtual environment and install dependencies

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### B. Configure environment

```bash
cp .env.example .env
```

Edit `.env` as needed.

### C. Run backend

```bash
uvicorn app.main:app --reload
```

Open: `http://127.0.0.1:8000` (serves frontend)

---

## 6) Sample test data

Default assets:
- `BTCUSDT`, `ETHUSDT`, `AAPL`, `MSFT`, `RELIANCE.NS`

Mock price stream is generated with deterministic random walk if external API is not configured.

---

## 7) Strategy implementation (MA Crossover)

- Short MA: 10-period rolling close average
- Long MA: 50-period rolling close average
- BUY signal: short MA crosses above long MA
- SELL signal: short MA crosses below long MA

Signals are available from API and rendered as markers on chart.

---

## 8) Scale to real trading system (next steps)

1. Add background workers + websockets for live ticks.
2. Move SQLite to PostgreSQL.
3. Add Redis cache for quote snapshots.
4. Add broker adapters (Zerodha/Alpaca/Binance) with risk layer.
5. Add robust order states (placed/partial/filled/cancelled).
6. Add audit logs and compliance reports.
7. Add portfolio analytics (Sharpe, drawdown, exposure).

---

## Notes

- This is paper trading only (no real-money execution).
- For production, enforce stronger security: HTTPS, key rotation, rate limits, and 2FA.
