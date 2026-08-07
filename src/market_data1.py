import os
import sys
import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime

# Osiguravamo UTF-8 ispis na Windows terminalu
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')


# ============================================================
# 1. OSNOVNI PODACI O AKCIJI
# ============================================================

ticker_symbol = "AAPL"
stock = yf.Ticker(ticker_symbol)

# Trenutna cena akcije
S0 = float(stock.fast_info["lastPrice"])

# Računamo istorijsku volatilnost (1 godina) kao stabilnu volatilnost
hist = stock.history(period="1y")
returns = np.log(hist["Close"] / hist["Close"].shift(1))
hist_vol = float(returns.std() * np.sqrt(252))

# Dividend yield
info = stock.info
q = info.get("dividendYield", 0.005)
if q is None:
    q = 0.005
elif q > 0.10: # Ako je npr. 0.35 u smislu 0.35%
    q = q / 100.0


print("=" * 60)
print("STOCK DATA")
print("=" * 60)

print(f"Ticker: {ticker_symbol}")
print(f"Spot price S0: ${S0:.2f}")
print(f"Dividend yield q: {q * 100:.2f}%")
print(f"Historical Volatility (1Y): {hist_vol * 100:.2f}%")
print()


# ============================================================
# 2. DATUM PREUZIMANJA
# ============================================================

today = datetime.now()

print(
    f"Datum preuzimanja podataka: "
    f"{today.strftime('%Y-%m-%d %H:%M:%S')}"
)

print()


# ============================================================
# 3. DATUMI DOSPEĆA
# ============================================================

expirations = stock.options

print("Dostupni datumi dospeća:")
for date in expirations[:10]:
    print(date)

print()


# ============================================================
# 4. IZBOR DATUMA
# ============================================================

# Biramo 2 različita datuma dospeća za raznolikost (npr. kraće i duže dospeće)
exp_date_1 = expirations[min(2, len(expirations)-1)]
exp_date_2 = expirations[min(6, len(expirations)-1)]

selected_data = []


# ============================================================
# 5. PREUZIMANJE OPCIJA (NAJMANJE 6 UGOVORA)
# ============================================================

for exp_date in [exp_date_1, exp_date_2]:

    exp_dt = datetime.strptime(exp_date, "%Y-%m-%d")
    T_years = (exp_dt - today).total_seconds() / (365.25 * 24 * 60 * 60)

    if T_years <= 0:
        continue

    chain = stock.option_chain(exp_date)

    for opt_df, opt_type in [(chain.calls, "call"), (chain.puts, "put")]:
        
        valid_opts = opt_df[opt_df["lastPrice"] > 0].copy()
        valid_opts["strike_distance"] = abs(valid_opts["strike"] - S0)
        
        # Uzimamo po 2 opcije sa različitim strike-ovima (ITM, ATM, OTM)
        top_opts = valid_opts.sort_values("strike_distance").head(2)

        for _, row in top_opts.iterrows():
            bid = float(row["bid"]) if pd.notna(row["bid"]) and row["bid"] > 0 else 0.0
            ask = float(row["ask"]) if pd.notna(row["ask"]) and row["ask"] > 0 else 0.0

            if bid > 0 and ask > 0:
                mid_price = (bid + ask) / 2
            else:
                mid_price = float(row["lastPrice"])

            iv = float(row["impliedVolatility"]) if pd.notna(row["impliedVolatility"]) else 0.0
            # Ako je implied volatility van berzanskog radnog vremena nerealan (< 5%), koristimo istorijsku volatilnost
            if iv < 0.05:
                vol_to_use = hist_vol
            else:
                vol_to_use = iv

            selected_data.append({
                "ticker": ticker_symbol,
                "data_date": today.strftime("%Y-%m-%d"),
                "option_type": opt_type,
                "strike": float(row["strike"]),
                "expiration": exp_date,
                "T": T_years,
                "S0": S0,
                "risk_free_rate": 0.045, # T-Bill ~4.5%
                "dividend_yield": q,
                "market_price": mid_price,
                "bid": bid,
                "ask": ask,
                "volatility": vol_to_use,
                "implied_volatility_raw": iv,
                "volume": row["volume"] if pd.notna(row["volume"]) else 0,
                "open_interest": row["openInterest"] if pd.notna(row["openInterest"]) else 0
            })


# ============================================================
# 6. DATAFRAME I PROVERA BROJA OPCIJA
# ============================================================

df_validation = pd.DataFrame(selected_data)

print()
print("=" * 60)
print(f"PODACI ZA VALIDACIJU (Ukupno opcija: {len(df_validation)})")
print("=" * 60)
print(df_validation[["ticker", "option_type", "strike", "expiration", "T", "market_price", "volatility"]].to_string(index=False))


# ============================================================
# 7. ČUVANJE PODATAKA
# ============================================================

data_dir = os.path.join(os.path.dirname(__file__), "..", "data")
os.makedirs(data_dir, exist_ok=True)
output_path = os.path.join(data_dir, "validation_data.csv")

df_validation.to_csv(output_path, index=False)

print()
print(f"Podaci su sačuvani u: {os.path.abspath(output_path)}")
