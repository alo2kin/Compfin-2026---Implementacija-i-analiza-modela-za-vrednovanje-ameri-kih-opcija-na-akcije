import yfinance as yf
import pandas as pd


def get_stock_info(ticker_symbol):

    ticker = yf.Ticker(ticker_symbol)

    info = ticker.info

    current_price = info.get(
        "currentPrice",
        info.get("regularMarketPrice")
    )

    dividend_yield = info.get(
        "dividendYield",
        0.0
    )

    if dividend_yield is None:
        dividend_yield = 0.0

    return {
        "ticker": ticker_symbol,
        "stock_price": current_price,
        "dividend_yield": dividend_yield
    }


# =============================================================
# EXPIRATION DATES
# =============================================================

def get_expiration_dates(ticker_symbol):

    ticker = yf.Ticker(ticker_symbol)

    return list(ticker.options)


# =============================================================
# OPTION CHAIN
# =============================================================

def get_option_chain(
    ticker_symbol,
    expiration
):

    ticker = yf.Ticker(ticker_symbol)

    chain = ticker.option_chain(
        expiration
    )

    calls = chain.calls.copy()
    puts = chain.puts.copy()

    calls["option_type"] = "call"
    puts["option_type"] = "put"

    calls["expiration"] = expiration
    puts["expiration"] = expiration

    return calls, puts


# =============================================================
# MARKET PRICE
# =============================================================

def calculate_market_price(row):

    bid = row["bid"]
    ask = row["ask"]

    if (
        pd.notna(bid)
        and pd.notna(ask)
        and bid > 0
        and ask > 0
    ):
        return (bid + ask) / 2

    return row["lastPrice"]


# =============================================================
# PREPARE OPTION DATA
# =============================================================

def prepare_option_data(
    ticker_symbol,
    expiration
):

    calls, puts = get_option_chain(
        ticker_symbol,
        expiration
    )

    data = pd.concat(
        [calls, puts],
        ignore_index=True
    )

    data["market_price"] = data.apply(
        calculate_market_price,
        axis=1
    )

    return data


# =============================================================
# SAVE DATA
# =============================================================

def save_option_data(
    ticker_symbol,
    expiration,
    filename
):

    data = prepare_option_data(
        ticker_symbol,
        expiration
    )

    data.to_csv(
        filename,
        index=False
    )

    print(
        f"Podaci sačuvani u: {filename}"
    )


# =============================================================
# TEST
# =============================================================

if __name__ == "__main__":

    ticker = "AAPL"

    print(
        "Stock info:"
    )

    print(
        get_stock_info(ticker)
    )

    print(
        "\nExpiration dates:"
    )

    dates = get_expiration_dates(ticker)

    for date in dates[:10]:
        print(date)