import os
import sys
import numpy as np
import matplotlib.pyplot as plt

# Dodajemo src direktorijum u path ako je potrebno
sys.path.append(os.path.dirname(__file__))

from binomial import binomial_option_pricing

# Osiguravamo UTF-8 ispis na Windows terminalu
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

# Podešavanje stila grafikona
plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
plt.rcParams['font.size'] = 11
plt.rcParams['axes.labelsize'] = 12
plt.rcParams['axes.titlesize'] = 14
plt.rcParams['xtick.labelsize'] = 10
plt.rcParams['ytick.labelsize'] = 10
plt.rcParams['figure.titlesize'] = 16

plots_dir = os.path.join(os.path.dirname(__file__), "..", "reports", "plots")
os.makedirs(plots_dir, exist_ok=True)


def generate_volatility_plot():
    """Grafik 1: Cena opcije u zavisnosti od volatilnosti (Call vs Put, American vs European)"""
    S0, K, T, r, q, N = 100, 100, 1.0, 0.05, 0.02, 100
    vols = np.linspace(0.05, 0.60, 30)

    amer_put = [binomial_option_pricing(S0, K, T, r, v, N, q, "put", "american") for v in vols]
    euro_put = [binomial_option_pricing(S0, K, T, r, v, N, q, "put", "european") for v in vols]
    amer_call = [binomial_option_pricing(S0, K, T, r, v, N, q, "call", "american") for v in vols]

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(vols * 100, amer_put, 'b-o', linewidth=2, label='Američki Put')
    ax.plot(vols * 100, euro_put, 'r--s', linewidth=2, label='Evropski Put')
    ax.plot(vols * 100, amer_call, 'g-^', linewidth=2, label='Američki Call')

    ax.set_xlabel(r'Volatilnost $\sigma$ (%)')
    ax.set_ylabel('Cena opcije ($)')
    ax.set_title(r'Uticaj volatilnost ($\sigma$) na cenu opcije (S0=100, K=100, T=1y)')
    ax.grid(True, linestyle='--', alpha=0.7)
    ax.legend(frameon=True, facecolor='white', framealpha=0.9)

    plt.tight_layout()
    filepath = os.path.join(plots_dir, 'volatility_analysis.png')
    fig.savefig(filepath, dpi=300)
    plt.close(fig)
    print(f"Sačuvan grafik: {os.path.abspath(filepath)}")


def generate_maturity_plot():
    """Grafik 2: Cena opcije u zavisnosti od vremena do dospeća T"""
    S0, K, r, sigma, q, N = 100, 100, 0.05, 0.20, 0.02, 100
    maturities = np.linspace(0.1, 2.0, 30)

    amer_put = [binomial_option_pricing(S0, K, t, r, sigma, N, q, "put", "american") for t in maturities]
    euro_put = [binomial_option_pricing(S0, K, t, r, sigma, N, q, "put", "european") for t in maturities]
    amer_call = [binomial_option_pricing(S0, K, t, r, sigma, N, q, "call", "american") for t in maturities]

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(maturities, amer_put, 'b-o', linewidth=2, label='Američki Put')
    ax.plot(maturities, euro_put, 'r--s', linewidth=2, label='Evropski Put')
    ax.plot(maturities, amer_call, 'g-^', linewidth=2, label='Američki Call')

    ax.set_xlabel('Vreme do dospeća T (godine)')
    ax.set_ylabel('Cena opcije ($)')
    ax.set_title(r'Uticaj vremena do dospeća (T) na cenu opcije ($\sigma$=20%, S0=100, K=100)')
    ax.grid(True, linestyle='--', alpha=0.7)
    ax.legend(frameon=True, facecolor='white', framealpha=0.9)

    plt.tight_layout()
    filepath = os.path.join(plots_dir, 'maturity_analysis.png')
    fig.savefig(filepath, dpi=300)
    plt.close(fig)
    print(f"Sačuvan grafik: {os.path.abspath(filepath)}")


def generate_stock_price_plot():
    """Grafik 3: Cena opcije u zavisnosti od cene akcije S0 i poređenje sa Intrinsic Value"""
    K, T, r, sigma, q, N = 100, 1.0, 0.05, 0.20, 0.02, 100
    stock_prices = np.linspace(50, 150, 40)

    amer_put = [binomial_option_pricing(s, K, T, r, sigma, N, q, "put", "american") for s in stock_prices]
    amer_call = [binomial_option_pricing(s, K, T, r, sigma, N, q, "call", "american") for s in stock_prices]
    payoff_put = np.maximum(K - stock_prices, 0)
    payoff_call = np.maximum(stock_prices - K, 0)

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(stock_prices, amer_put, 'b-', linewidth=2.5, label='Američki Put (Cena modela)')
    ax.plot(stock_prices, payoff_put, 'b--', linewidth=1.5, label='Put Unutrašnja vrednost max(K-S, 0)')
    ax.plot(stock_prices, amer_call, 'g-', linewidth=2.5, label='Američki Call (Cena modela)')
    ax.plot(stock_prices, payoff_call, 'g--', linewidth=1.5, label='Call Unutrašnja vrednost max(S-K, 0)')

    ax.axvline(K, color='gray', linestyle=':', label=f'Strike K={K}')
    ax.set_xlabel('Cena akcije $S_0$ ($)')
    ax.set_ylabel('Vrednost ($)')
    ax.set_title('Zavisnost cene opcije od trenutne cene akcije ($S_0$) i Unutrašnja vrednost')
    ax.grid(True, linestyle='--', alpha=0.7)
    ax.legend(frameon=True, facecolor='white', framealpha=0.9)

    plt.tight_layout()
    filepath = os.path.join(plots_dir, 'stock_price_analysis.png')
    fig.savefig(filepath, dpi=300)
    plt.close(fig)
    print(f"Sačuvan grafik: {os.path.abspath(filepath)}")


def generate_convergence_plot():
    """Grafik 4: Konvergencija binomnog modela sa povećanjem broja koraka N"""
    S0, K, T, r, sigma, q = 100, 100, 1.0, 0.05, 0.20, 0.02
    steps = np.arange(5, 301, 5)

    amer_put_prices = [binomial_option_pricing(S0, K, T, r, sigma, n, q, "put", "american") for n in steps]
    benchmark_price = binomial_option_pricing(S0, K, T, r, sigma, 1000, q, "put", "american")

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(steps, amer_put_prices, 'b-o', markersize=4, linewidth=1.5, label='Binomni model (CRR)')
    ax.axhline(benchmark_price, color='r', linestyle='--', linewidth=2, label=f'Referentna vrednost (N=1000): ${benchmark_price:.4f}')

    ax.set_xlabel('Broj vremenskih koraka N')
    ax.set_ylabel('Cena Američke Put opcije ($)')
    ax.set_title('Konvergencija Cox-Ross-Rubinstein (CRR) binomnog modela')
    ax.grid(True, linestyle='--', alpha=0.7)
    ax.legend(frameon=True, facecolor='white', framealpha=0.9)

    plt.tight_layout()
    filepath = os.path.join(plots_dir, 'convergence_analysis.png')
    fig.savefig(filepath, dpi=300)
    plt.close(fig)
    print(f"Sačuvan grafik: {os.path.abspath(filepath)}")


if __name__ == "__main__":
    print("=" * 60)
    print("GENERISANJE GRAFIKA ZA REPORTE")
    print("=" * 60)
    generate_volatility_plot()
    generate_maturity_plot()
    generate_stock_price_plot()
    generate_convergence_plot()
    print("Generisanje grafika završeno!")
