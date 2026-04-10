let token = localStorage.getItem("token") || "";
let symbols = [];

async function api(path, options = {}) {
  const headers = options.headers || {};
  if (token) headers.Authorization = `Bearer ${token}`;
  if (options.body) headers["Content-Type"] = "application/json";
  const resp = await fetch(path, { ...options, headers });
  const data = await resp.json();
  if (!resp.ok) throw new Error(data.detail || "Request failed");
  return data;
}

async function signup() {
  const payload = {
    email: document.getElementById("email").value,
    full_name: document.getElementById("fullName").value,
    password: document.getElementById("password").value,
  };
  try {
    const data = await api("/api/auth/signup", { method: "POST", body: JSON.stringify(payload) });
    token = data.access_token;
    localStorage.setItem("token", token);
    document.getElementById("authStatus").innerText = "Signup successful";
    await loadWallet();
    await loadHistory();
  } catch (err) {
    document.getElementById("authStatus").innerText = err.message;
  }
}

async function login() {
  const payload = {
    email: document.getElementById("email").value,
    password: document.getElementById("password").value,
  };
  try {
    const data = await api("/api/auth/login", { method: "POST", body: JSON.stringify(payload) });
    token = data.access_token;
    localStorage.setItem("token", token);
    document.getElementById("authStatus").innerText = "Login successful";
    await loadWallet();
    await loadHistory();
  } catch (err) {
    document.getElementById("authStatus").innerText = err.message;
  }
}

async function loadTickers() {
  const data = await api("/api/market/tickers");
  symbols = data.map((x) => x.symbol);

  const tickerGrid = document.getElementById("tickerGrid");
  tickerGrid.innerHTML = "";
  data.forEach((row) => {
    const cls = row.change_percent >= 0 ? "green" : "red";
    tickerGrid.innerHTML += `<div class='ticker-card'>
      <h3>${row.symbol}</h3>
      <p>Price: ₹${row.price}</p>
      <p class='${cls}'>Change: ${row.change_percent}%</p>
      <p>Volume: ${row.volume.toFixed(2)}</p>
    </div>`;
  });

  const symbolSelect = document.getElementById("symbolSelect");
  symbolSelect.innerHTML = symbols.map((s) => `<option value='${s}'>${s}</option>`).join("");
}

async function loadChart() {
  const symbol = document.getElementById("symbolSelect").value;
  const interval = document.getElementById("intervalSelect").value;
  const candles = await api(`/api/market/candles?symbol=${symbol}&interval=${interval}&limit=150`);
  const signalsResp = await api(`/api/market/strategy/signals?symbol=${symbol}&interval=${interval}&limit=150`);

  const trace = {
    x: candles.map((c) => c.timestamp),
    open: candles.map((c) => c.open),
    high: candles.map((c) => c.high),
    low: candles.map((c) => c.low),
    close: candles.map((c) => c.close),
    type: "candlestick",
    name: symbol,
  };

  const buySignals = signalsResp.signals.filter((s) => s.type === "BUY");
  const sellSignals = signalsResp.signals.filter((s) => s.type === "SELL");

  const buyTrace = {
    x: buySignals.map((s) => s.timestamp),
    y: buySignals.map((s) => s.price),
    mode: "markers",
    type: "scatter",
    marker: { color: "green", size: 10, symbol: "triangle-up" },
    name: "BUY",
  };

  const sellTrace = {
    x: sellSignals.map((s) => s.timestamp),
    y: sellSignals.map((s) => s.price),
    mode: "markers",
    type: "scatter",
    marker: { color: "red", size: 10, symbol: "triangle-down" },
    name: "SELL",
  };

  Plotly.newPlot("chart", [trace, buyTrace, sellTrace], {
    paper_bgcolor: "#1e293b",
    plot_bgcolor: "#1e293b",
    font: { color: "#e2e8f0" },
  });
}

async function buyAsset() {
  await trade("buy");
}

async function sellAsset() {
  await trade("sell");
}

async function trade(side) {
  const symbol = document.getElementById("symbolSelect").value;
  const quantity = Number(document.getElementById("tradeQty").value);
  try {
    const resp = await api(`/api/trading/${side}`, {
      method: "POST",
      body: JSON.stringify({ symbol, quantity }),
    });
    document.getElementById("tradeStatus").innerText = resp.message;
    await loadWallet();
    await loadHistory();
  } catch (err) {
    document.getElementById("tradeStatus").innerText = err.message;
  }
}

async function loadWallet() {
  if (!token) return;
  const data = await api("/api/wallet/me");
  document.getElementById("walletData").innerText = JSON.stringify(data, null, 2);
}

async function loadHistory() {
  if (!token) return;
  const rows = await api("/api/trading/history");
  const body = document.getElementById("historyBody");
  body.innerHTML = rows
    .map((r) => `<tr>
      <td>${r.created_at || "-"}</td><td>${r.symbol}</td><td>${r.side}</td>
      <td>${r.quantity}</td><td>${r.price}</td><td>${r.notional}</td>
    </tr>`)
    .join("");
}

async function bootstrap() {
  await loadTickers();
  if (symbols.length) await loadChart();
  if (token) {
    loadWallet();
    loadHistory();
  }
  setInterval(loadTickers, 5000);
}

bootstrap();
