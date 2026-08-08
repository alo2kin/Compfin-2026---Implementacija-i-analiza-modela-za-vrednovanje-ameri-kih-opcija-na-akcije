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
#  OPTION VALUE VS STOCK PRICE FOR TWO MATURITIES
#     AND INTRINSIC VALUE
# =============================================================

def analyze_convergence_to_intrinsic(
    K,
    T_short,
    T_long,
    r,
    sigma,
    q,
    N,
    option_type="call",
    style="american",
    S_min=50,
    S_max=150,
    points=100
):
    """
    Analizira vrednost opcije za dve različite maturities
    i poredi ih sa intrinzičnom vrednošću.

    Returns
    -------
    stock_prices : np.ndarray
        Niz cena akcije.

    intrinsic_values : np.ndarray
        Intrinzična vrednost opcije.

    prices_short : np.ndarray
        Vrednost opcije sa kraćim vremenom do dospeća.

    prices_long : np.ndarray
        Vrednost opcije sa dužim vremenom do dospeća.
    """

    stock_prices = np.linspace(
        S_min,
        S_max,
        points
    )

    prices_short = []
    prices_long = []

    # ---------------------------------------------------------
    # Intrinzična vrednost
    # ---------------------------------------------------------

    if option_type.lower() == "call":

        intrinsic_values = np.maximum(
            stock_prices - K,
            0
        )

    else:

        intrinsic_values = np.maximum(
            K - stock_prices,
            0
        )

    # ---------------------------------------------------------
    # Vrednost opcije za svaku cenu akcije
    # ---------------------------------------------------------

    for S0 in stock_prices:

        price_short = binomial_option_pricing(
            S0=S0,
            K=K,
            T=T_short,
            r=r,
            sigma=sigma,
            N=N,
            q=q,
            option_type=option_type,
            style=style
        )

        price_long = binomial_option_pricing(
            S0=S0,
            K=K,
            T=T_long,
            r=r,
            sigma=sigma,
            N=N,
            q=q,
            option_type=option_type,
            style=style
        )

        prices_short.append(price_short)
        prices_long.append(price_long)

    return (
        stock_prices,
        intrinsic_values,
        np.array(prices_short),
        np.array(prices_long)
    )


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
# AMERICAN VS EUROPEAN PUT VS INTRINSIC VALUE
# =============================================================

def analyze_put_comparison(
    K,
    T,
    r,
    sigma,
    q,
    N,
    S_min=50,
    S_max=150,
    points=100
):
    """
    Poredi vrednost američke i evropske put opcije
    sa njihovom intrinzičnom vrednošću.

    Returns
    -------
    stock_prices : np.ndarray
        Cene osnovne akcije.

    intrinsic_values : np.ndarray
        Intrinzična vrednost put opcije.

    american_prices : np.ndarray
        Vrednost američke put opcije.

    european_prices : np.ndarray
        Vrednost evropske put opcije.
    """

    stock_prices = np.linspace(
        S_min,
        S_max,
        points
    )

    intrinsic_values = []
    american_prices = []
    european_prices = []

    for S0 in stock_prices:

        # -----------------------------------------------------
        # Intrinzična vrednost PUT opcije
        # -----------------------------------------------------

        intrinsic = max(K - S0, 0.0)

        # -----------------------------------------------------
        # American PUT
        # -----------------------------------------------------

        american = binomial_option_pricing(
            S0=S0,
            K=K,
            T=T,
            r=r,
            sigma=sigma,
            N=N,
            q=q,
            option_type="put",
            style="american"
        )

        # -----------------------------------------------------
        # European PUT
        # -----------------------------------------------------

        european = binomial_option_pricing(
            S0=S0,
            K=K,
            T=T,
            r=r,
            sigma=sigma,
            N=N,
            q=q,
            option_type="put",
            style="european"
        )

        intrinsic_values.append(intrinsic)
        american_prices.append(american)
        european_prices.append(european)

    return (
        stock_prices,
        np.array(intrinsic_values),
        np.array(american_prices),
        np.array(european_prices)
    )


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

def plot_convergence_to_intrinsic(
    stock_prices,
    intrinsic_values,
    prices_short,
    prices_long,
    K,
    T_short,
    T_long,
    option_type="call"
):

    plt.figure(figsize=(10, 6))

    # ---------------------------------------------------------
    # Intrinzična vrednost
    # ---------------------------------------------------------

    plt.plot(
        stock_prices,
        intrinsic_values,
        linestyle="--",
        linewidth=2.5,
        label="Intrinsic Value"
    )

    # ---------------------------------------------------------
    # Duže vreme do dospeća
    # ---------------------------------------------------------

    plt.plot(
        stock_prices,
        prices_long,
        linewidth=2.5,
        label=f"American Option, T = {T_long:.2f} years"
    )

    # ---------------------------------------------------------
    # Kraće vreme do dospeća
    # ---------------------------------------------------------

    plt.plot(
        stock_prices,
        prices_short,
        linewidth=2.5,
        label=f"American Option, T = {T_short:.2f} years"
    )

    # ---------------------------------------------------------
    # Strike cena
    # ---------------------------------------------------------

    plt.axvline(
        K,
        linestyle=":",
        linewidth=2,
        label=f"Strike K = {K:.2f}"
    )

    # ---------------------------------------------------------
    # Oznake
    # ---------------------------------------------------------

    plt.xlabel("Stock Price S")
    plt.ylabel("Option Value")

    plt.title(
        f"American {option_type.upper()} Option "
        f"and Convergence to Intrinsic Value"
    )

    plt.grid(True, alpha=0.25)
    plt.legend()

    plt.tight_layout()
    plt.show()

# =============================================================
# PLOT: AMERICAN VS EUROPEAN PUT
# =============================================================

def plot_put_comparison(
    stock_prices,
    intrinsic_values,
    american_prices,
    european_prices,
    K,
    T
):

    plt.figure(figsize=(10, 6))

    # ---------------------------------------------------------
    # Intrinsic value
    # ---------------------------------------------------------

    plt.plot(
        stock_prices,
        intrinsic_values,
        linestyle="--",
        linewidth=2.5,
        label="Intrinsic Value"
    )

    # ---------------------------------------------------------
    # European put
    # ---------------------------------------------------------

    plt.plot(
        stock_prices,
        european_prices,
        linewidth=2.5,
        label=f"European Put, T = {T:.2f} years"
    )

    # ---------------------------------------------------------
    # American put
    # ---------------------------------------------------------

    plt.plot(
        stock_prices,
        american_prices,
        linewidth=2.5,
        label=f"American Put, T = {T:.2f} years"
    )

    # ---------------------------------------------------------
    # Strike
    # ---------------------------------------------------------

    plt.axvline(
        K,
        linestyle=":",
        linewidth=2,
        label=f"Strike K = {K:.2f}"
    )

    # ---------------------------------------------------------
    # Labels
    # ---------------------------------------------------------

    plt.xlabel("Stock Price S")
    plt.ylabel("Option Value")

    plt.title(
        "American vs European Put Option"
    )

    plt.grid(True, alpha=0.25)
    plt.legend()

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

    stock_prices, intrinsic, prices_short, prices_long = (
        analyze_convergence_to_intrinsic(
            K=K,
            T_short=0.25,
            T_long=1.0,
            r=r,
            sigma=sigma,
            q=q,
            N=N,
            option_type="call",
            style="american",
            S_min=50,
            S_max=150,
            points=100
        )
    )

    plot_convergence_to_intrinsic(
        stock_prices,
        intrinsic,
        prices_short,
        prices_long,
        K=K,
        T_short=0.25,
        T_long=1.0,
        option_type="call"
    )

# ---------------------------------------------------------
    # AMERICAN VS EUROPEAN PUT
# ---------------------------------------------------------

    stock_prices, intrinsic, american, european = (
        analyze_put_comparison(
            K=K,
            T=1.0,
            r=r,
            sigma=sigma,
            q=q,
            N=N,
            S_min=50,
            S_max=150,
            points=100
        )
    )

    plot_put_comparison(
        stock_prices=stock_prices,
        intrinsic_values=intrinsic,
        american_prices=american,
        european_prices=european,
        K=K,
        T=1.0
    )