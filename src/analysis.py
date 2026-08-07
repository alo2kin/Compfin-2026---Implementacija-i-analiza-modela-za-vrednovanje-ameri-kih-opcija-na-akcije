import numpy as np
import matplotlib.pyplot as plt

from binomial import binomial_option_pricing


# =============================================================
# 1. PRICE VS VOLATILITY
# =============================================================

def analyze_volatility(
    S0,
    K,
    T,
    r,
    q,
    N,
    option_type="put",
    style="american",
    sigma_min=0.05,
    sigma_max=0.60,
    points=30
):

    volatilities = np.linspace(
        sigma_min,
        sigma_max,
        points
    )

    prices = []

    for sigma in volatilities:

        price = binomial_option_pricing(
            S0=S0,
            K=K,
            T=T,
            r=r,
            sigma=sigma,
            N=N,
            q=q,
            option_type=option_type,
            style=style
        )

        prices.append(price)

    return volatilities, np.array(prices)


# =============================================================
# 2. PRICE VS MATURITY
# =============================================================

def analyze_maturity(
    S0,
    K,
    r,
    sigma,
    q,
    N,
    option_type="put",
    style="american",
    T_min=0.1,
    T_max=2.0,
    points=30
):

    maturities = np.linspace(
        T_min,
        T_max,
        points
    )

    prices = []

    for T in maturities:

        price = binomial_option_pricing(
            S0=S0,
            K=K,
            T=T,
            r=r,
            sigma=sigma,
            N=N,
            q=q,
            option_type=option_type,
            style=style
        )

        prices.append(price)

    return maturities, np.array(prices)


# =============================================================
# 3. PRICE VS STOCK PRICE
# =============================================================

def analyze_stock_price(
    K,
    T,
    r,
    sigma,
    q,
    N,
    option_type="put",
    style="american",
    S_min=50,
    S_max=150,
    points=30
):

    stock_prices = np.linspace(
        S_min,
        S_max,
        points
    )

    prices = []

    for S0 in stock_prices:

        price = binomial_option_pricing(
            S0=S0,
            K=K,
            T=T,
            r=r,
            sigma=sigma,
            N=N,
            q=q,
            option_type=option_type,
            style=style
        )

        prices.append(price)

    return stock_prices, np.array(prices)


# =============================================================
# 4. CONVERGENCE VS NUMBER OF STEPS
# =============================================================

def analyze_convergence(
    S0,
    K,
    T,
    r,
    sigma,
    q,
    option_type="put",
    style="american",
    steps=None
):

    if steps is None:
        steps = [
            5,
            10,
            25,
            50,
            100,
            250,
            500,
            1000
        ]

    prices = []

    for N in steps:

        price = binomial_option_pricing(
            S0=S0,
            K=K,
            T=T,
            r=r,
            sigma=sigma,
            N=N,
            q=q,
            option_type=option_type,
            style=style
        )

        prices.append(price)

    return np.array(steps), np.array(prices)


# =============================================================
# 5. AMERICAN VS EUROPEAN
# =============================================================

def compare_option_styles(
    S0,
    K,
    T,
    r,
    sigma,
    q,
    N,
    option_type="put"
):

    american = binomial_option_pricing(
        S0=S0,
        K=K,
        T=T,
        r=r,
        sigma=sigma,
        N=N,
        q=q,
        option_type=option_type,
        style="american"
    )

    european = binomial_option_pricing(
        S0=S0,
        K=K,
        T=T,
        r=r,
        sigma=sigma,
        N=N,
        q=q,
        option_type=option_type,
        style="european"
    )

    return american, european


# =============================================================
# PLOTTING
# =============================================================

def plot_volatility(
    volatilities,
    prices,
    option_type="put"
):

    plt.figure(figsize=(9, 6))

    plt.plot(
        volatilities * 100,
        prices,
        marker="o"
    )

    plt.xlabel("Volatility (%)")
    plt.ylabel("Option Price")
    plt.title(
        f"Option Price vs Volatility ({option_type.upper()})"
    )

    plt.grid(True)
    plt.tight_layout()
    plt.show()


def plot_maturity(
    maturities,
    prices,
    option_type="put"
):

    plt.figure(figsize=(9, 6))

    plt.plot(
        maturities,
        prices,
        marker="o"
    )

    plt.xlabel("Time to Maturity (years)")
    plt.ylabel("Option Price")

    plt.title(
        f"Option Price vs Maturity ({option_type.upper()})"
    )

    plt.grid(True)
    plt.tight_layout()
    plt.show()


def plot_stock_price(
    stock_prices,
    option_prices,
    option_type="put"
):

    plt.figure(figsize=(9, 6))

    plt.plot(
        stock_prices,
        option_prices,
        marker="o"
    )

    plt.xlabel("Stock Price")
    plt.ylabel("Option Price")

    plt.title(
        f"Option Price vs Stock Price ({option_type.upper()})"
    )

    plt.grid(True)
    plt.tight_layout()
    plt.show()


def plot_convergence(
    steps,
    prices
):

    plt.figure(figsize=(9, 6))

    plt.plot(
        steps,
        prices,
        marker="o"
    )

    plt.xlabel("Number of Binomial Steps")
    plt.ylabel("Option Price")

    plt.title(
        "Convergence of Binomial Model"
    )

    plt.grid(True)
    plt.tight_layout()
    plt.show()


# =============================================================
# EXAMPLE
# =============================================================

if __name__ == "__main__":

    S0 = 100
    K = 100
    T = 1
    r = 0.05
    sigma = 0.20
    q = 0.02
    N = 200

    # ---------------------------------------------------------
    # VOLATILITY
    # ---------------------------------------------------------

    vols, prices = analyze_volatility(
        S0=S0,
        K=K,
        T=T,
        r=r,
        q=q,
        N=N
    )

    plot_volatility(
        vols,
        prices
    )

    # ---------------------------------------------------------
    # MATURITY
    # ---------------------------------------------------------

    maturities, prices = analyze_maturity(
        S0=S0,
        K=K,
        r=r,
        sigma=sigma,
        q=q,
        N=N
    )

    plot_maturity(
        maturities,
        prices
    )

    # ---------------------------------------------------------
    # STOCK PRICE
    # ---------------------------------------------------------

    stocks, prices = analyze_stock_price(
        K=K,
        T=T,
        r=r,
        sigma=sigma,
        q=q,
        N=N
    )

    plot_stock_price(
        stocks,
        prices
    )

    # ---------------------------------------------------------
    # CONVERGENCE
    # ---------------------------------------------------------

    steps, prices = analyze_convergence(
        S0=S0,
        K=K,
        T=T,
        r=r,
        sigma=sigma,
        q=q
    )

    plot_convergence(
        steps,
        prices
    )