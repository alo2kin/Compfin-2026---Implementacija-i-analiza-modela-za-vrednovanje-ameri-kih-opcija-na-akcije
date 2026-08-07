import yfinance as yf
import pandas as pd
from datetime import datetime


# ============================================================
# 1. OSNOVNI PODACI O AKCIJI
# ============================================================

ticker_symbol = "AAPL"

stock = yf.Ticker(ticker_symbol)

# Trenutna cena akcije
S0 = stock.fast_info["lastPrice"]

# Dividend yield
info = stock.info

q = info.get("dividendYield", 0.0)

if q is None:
    q = 0.0


print("=" * 60)
print("STOCK DATA")
print("=" * 60)

print(f"Ticker: {ticker_symbol}")
print(f"Spot price S0: ${S0:.2f}")
print(f"Dividend yield q: {q * 100:.2f}%")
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

# Biramo dva različita datuma
exp_date_1 = expirations[1]
exp_date_2 = expirations[3]

selected_data = []


# ============================================================
# 5. PREUZIMANJE OPCIJA
# ============================================================

for exp_date in [exp_date_1, exp_date_2]:

    # --------------------------------------------------------
    # T = vreme do dospeća u godinama
    # --------------------------------------------------------

    exp_dt = datetime.strptime(
        exp_date,
        "%Y-%m-%d"
    )

    T_years = (
        exp_dt - today
    ).total_seconds() / (
        365.25 * 24 * 60 * 60
    )

    # Ako je T <= 0, preskoči
    if T_years <= 0:
        continue


    # --------------------------------------------------------
    # OPTION CHAIN
    # --------------------------------------------------------

    chain = stock.option_chain(
        exp_date
    )


    # ========================================================
    # CALL + PUT
    # ========================================================

    for opt_df, opt_type in [
        (chain.calls, "call"),
        (chain.puts, "put")
    ]:

        # ----------------------------------------------------
        # Samo opcije sa validnom implied volatility
        # ----------------------------------------------------

        valid_opts = opt_df[
            opt_df["impliedVolatility"] > 0
        ].copy()


        # ----------------------------------------------------
        # Bid / Ask moraju imati smisla
        # ----------------------------------------------------

        valid_opts = valid_opts[
            (valid_opts["bid"] > 0) &
            (valid_opts["ask"] > 0)
        ].copy()


        # ----------------------------------------------------
        # Udaljenost strike-a od spot cene
        # ----------------------------------------------------

        valid_opts["strike_distance"] = (
            abs(valid_opts["strike"] - S0)
        )


        # ----------------------------------------------------
        # Uzimamo opcije najbliže ATM
        # ----------------------------------------------------

        top_opts = (
            valid_opts
            .sort_values("strike_distance")
            .head(2)
        )


        # ----------------------------------------------------
        # Dodavanje u finalni dataset
        # ----------------------------------------------------

        for _, row in top_opts.iterrows():

            bid = float(row["bid"])
            ask = float(row["ask"])

            mid_price = (
                bid + ask
            ) / 2


            selected_data.append({

                "ticker":
                    ticker_symbol,

                "data_date":
                    today.strftime("%Y-%m-%d"),

                "option_type":
                    opt_type,

                "strike":
                    float(row["strike"]),

                "expiration":
                    exp_date,

                "T":
                    T_years,

                "S0":
                    S0,

                "risk_free_rate":
                    4.5,

                "dividend_yield":
                    q,

                "market_price":
                    mid_price,

                "bid":
                    bid,

                "ask":
                    ask,

                "implied_volatility":
                    float(
                        row["impliedVolatility"]
                    ),

                "volume":
                    row["volume"],

                "open_interest":
                    row["openInterest"]

            })


# ============================================================
# 6. DATAFRAME
# ============================================================

df_validation = pd.DataFrame(
    selected_data
)


# ============================================================
# 7. PRIKAZ
# ============================================================

print()
print("=" * 60)
print("PODACI ZA VALIDACIJU")
print("=" * 60)

print(
    df_validation.to_string(
        index=False
    )
)


# ============================================================
# 8. ČUVANJE PODATAKA
# ============================================================

df_validation.to_csv(
    "../data/validation_data.csv",
    index=False
)

print()
print(
    "Podaci su sačuvani u "
    "../data/validation_data.csv"
)