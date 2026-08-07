import numpy as np


def binomial_option_pricing(
    S0: float,
    K: float,
    T: float,
    r: float,
    sigma: float,
    N: int,
    q: float = 0.0,
    option_type: str = "put",
    style: str = "american"
) -> float:
    """
    Vrednovanje opcija pomoću Cox-Ross-Rubinstein (CRR)
    binomnog modela.

    Parameters
    ----------
    S0 : float
        Trenutna cena akcije.

    K : float
        Strike cena.

    T : float
        Vreme do dospeća u godinama.

    r : float
        Bezrizična kamatna stopa.

    sigma : float
        Volatilnost akcije.

    N : int
        Broj vremenskih koraka.

    q : float
        Kontinualni dividend yield.

    option_type : str
        "call" ili "put".

    style : str
        "european" ili "american".

    Returns
    -------
    float
        Cena opcije.
    """

    # ---------------------------------------------------------
    # VALIDACIJA ULAZA
    # ---------------------------------------------------------

    if S0 <= 0:
        raise ValueError("S0 mora biti veće od 0.")

    if K <= 0:
        raise ValueError("K mora biti veće od 0.")

    if T <= 0:
        raise ValueError("T mora biti veće od 0.")

    if sigma <= 0:
        raise ValueError("sigma mora biti veće od 0.")

    if N <= 0 or not isinstance(N, (int, np.integer)):
        raise ValueError("N mora biti pozitivan ceo broj.")


    if option_type.lower() not in ["call", "put"]:
        raise ValueError("option_type mora biti 'call' ili 'put'.")

    if style.lower() not in ["european", "american"]:
        raise ValueError("style mora biti 'european' ili 'american'.")

    # ---------------------------------------------------------
    # VREMENSKI KORAK
    # ---------------------------------------------------------

    dt = T / N

    # ---------------------------------------------------------
    # CRR PARAMETRI
    # ---------------------------------------------------------

    u = np.exp(sigma * np.sqrt(dt))
    d = 1 / u

    # ---------------------------------------------------------
    # RISK-NEUTRAL PROBABILITY
    #
    # p = [exp((r-q)dt)-d] / (u-d)
    # ---------------------------------------------------------

    p = (
        np.exp((r - q) * dt) - d
    ) / (u - d)

    if not (0 < p < 1):
        raise ValueError(
            f"Risk-neutral probability p={p:.6f} nije u intervalu (0,1). "
            f"Povećajte broj koraka N."
        )

    # ---------------------------------------------------------
    # DISCOUNT FACTOR
    # ---------------------------------------------------------

    discount = np.exp(-r * dt)

    # ---------------------------------------------------------
    # CENE AKCIJE NA DOSPEĆU
    #
    # S(N,j) = S0 * u^j * d^(N-j)
    # ---------------------------------------------------------

    j = np.arange(N, -1, -1)

    stock_prices = (
        S0
        * (u ** j)
        * (d ** (N - j))
    )

    # ---------------------------------------------------------
    # PAYOFF NA DOSPEĆU
    # ---------------------------------------------------------

    if option_type.lower() == "call":
        option_values = np.maximum(
            stock_prices - K,
            0.0
        )

    else:
        option_values = np.maximum(
            K - stock_prices,
            0.0
        )

    # ---------------------------------------------------------
    # BACKWARD INDUCTION
    # ---------------------------------------------------------

    for i in range(N - 1, -1, -1):

        # Vrednost ako držimo opciju
        option_values = discount * (
            p * option_values[:i + 1]
            +
            (1 - p) * option_values[1:i + 2]
        )

        # -----------------------------------------------------
        # AMERICAN OPTION
        # -----------------------------------------------------

        if style.lower() == "american":

            j_i = np.arange(i, -1, -1)

            stock_prices_i = (
                S0
                * (u ** j_i)
                * (d ** (i - j_i))
            )

            # Vrednost ranog izvršenja
            if option_type.lower() == "call":

                exercise_value = np.maximum(
                    stock_prices_i - K,
                    0.0
                )

            else:

                exercise_value = np.maximum(
                    K - stock_prices_i,
                    0.0
                )

            # American option:
            #
            # V = max(hold value, exercise value)

            option_values = np.maximum(
                option_values,
                exercise_value
            )

    return float(option_values[0])


# =============================================================
# FUNKCIJA ZA RAČUNANJE DETALJA MODELA
# =============================================================

def get_binomial_parameters(
    T: float,
    r: float,
    sigma: float,
    N: int,
    q: float = 0.0
):
    """
    Vraća osnovne parametre CRR modela.
    """

    dt = T / N

    u = np.exp(sigma * np.sqrt(dt))

    d = 1 / u

    p = (
        np.exp((r - q) * dt) - d
    ) / (u - d)

    discount = np.exp(-r * dt)

    return {
        "dt": dt,
        "u": u,
        "d": d,
        "p": p,
        "discount": discount
    }


# =============================================================
# PRORAČUN GRČKIH SLOVA (DELTA I GAMMA)
# =============================================================

def calculate_greeks(
    S0: float,
    K: float,
    T: float,
    r: float,
    sigma: float,
    N: int,
    q: float = 0.0,
    option_type: str = "call",
    style: str = "american",
    dS_pct: float = 0.01
):
    """
    Izračunava Delta i Gamma opcije pomoću metode centralnih konačnih razlika.
    """
    dS = S0 * dS_pct

    V0 = binomial_option_pricing(S0, K, T, r, sigma, N, q, option_type, style)
    V_up = binomial_option_pricing(S0 + dS, K, T, r, sigma, N, q, option_type, style)
    V_down = binomial_option_pricing(S0 - dS, K, T, r, sigma, N, q, option_type, style)

    delta = (V_up - V_down) / (2 * dS)
    gamma = (V_up - 2 * V0 + V_down) / (dS ** 2)

    return {
        "price": V0,
        "delta": delta,
        "gamma": gamma
    }



# =============================================================
# TEST
# =============================================================

if __name__ == "__main__":

    S0 = 100
    K = 100
    T = 1
    r = 0.05
    sigma = 0.20
    q = 0.02
    N = 100

    american_put = binomial_option_pricing(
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

    european_put = binomial_option_pricing(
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

    print(
        f"American Put:  {american_put:.6f}"
    )

    print(
        f"European Put:  {european_put:.6f}"
    )