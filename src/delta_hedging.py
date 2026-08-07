import os
import sys
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Dodajemo src u python path
sys.path.append(os.path.dirname(__file__))

from binomial import binomial_option_pricing, calculate_greeks

# Osiguravamo UTF-8 ispis na Windows terminalu
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

# Putanje
data_dir = os.path.join(os.path.dirname(__file__), "..", "data")
reports_dir = os.path.join(os.path.dirname(__file__), "..", "reports")
plots_dir = os.path.join(reports_dir, "plots")

os.makedirs(plots_dir, exist_ok=True)

input_csv = os.path.join(data_dir, "validation_data.csv")
output_csv = os.path.join(data_dir, "delta_hedging_results.csv")


def run_delta_hedging_analysis():
    if not os.path.exists(input_csv):
        print(f"Greška: {input_csv} ne postoji! Prvo pokrenite market_data1.py.")
        return

    df = pd.read_csv(input_csv)
    
    # Biramo AAPL Call opciju (ATM/blizu ATM sa dospećem 27 dana)
    call_opts = df[(df["option_type"] == "call") & (df["strike"] == 310.0)]
    if call_opts.empty:
        call_opts = df[df["option_type"] == "call"]

    target_opt = call_opts.iloc[-1] # Uzimamo duže dospeće

    S0 = float(target_opt["S0"])
    K = float(target_opt["strike"])
    T = float(target_opt["T"])
    r = float(target_opt["risk_free_rate"])
    sigma = float(target_opt["volatility"])
    q = float(target_opt["dividend_yield"])
    N = 200

    # 1. Određivanje Delte i Gamma-e opcije
    greeks = calculate_greeks(S0, K, T, r, sigma, N, q, option_type="call", style="american")
    V0 = greeks["price"]
    delta = greeks["delta"]
    gamma = greeks["gamma"]

    print("=" * 80)
    print("1. PARAMETRI IZABRANE CALL OPCIJE I GRČKA SLOVA")
    print("=" * 80)
    print(f"Ticker: {target_opt['ticker']} | Tip: CALL | Strike K: ${K:.2f} | Dospeće: {target_opt['expiration']} (T={T:.4f} god / {int(T*365.25)} dana)")
    print(f"Spot cena S0: ${S0:.2f}")
    print(f"Cena opcije (V0): ${V0:.2f}")
    print(f"Delta opcije (Δ): {delta:.4f}  (Za 1$ promene akcije, cena opcije se promeni za ${delta:.4f})")
    print(f"Gamma opcije (Γ): {gamma:.6f} (Za 1$ promene akcije, Delta se promeni za {gamma:.6f})")
    print()

    # 2. Formiranje Delta-hedžovane pozicije
    # Prodajemo 1 Call opciju (-1 Call) i kupujemo Δ akcija (+Δ S)
    # Vrednost portfelja Π0 = -V0 + Δ * S0
    pi_0 = -V0 + delta * S0

    print("=" * 80)
    print("2. FORMIRANJE DELTA-HEDŽOVANE POZICIJE")
    print("=" * 80)
    print(f"Nehedžovana pozicija (Short 1 Call):  Vrednost = -${V0:.2f}")
    print(f"Kupljene akcije (+{delta:.4f} akcija):    Vrednost = ${delta * S0:.2f}")
    print(f"Ukupna početna vrednost portfelja (Π0): ${pi_0:.2f}")
    print()

    # 3. Simulacija promene cene akcije (Šokovi od -10% do +10%)
    shocks_pct = [-0.10, -0.05, -0.02, -0.01, 0.0, 0.01, 0.02, 0.05, 0.10]
    simulation_results = []

    for pct in shocks_pct:
        S_new = S0 * (1 + pct)
        dS = S_new - S0

        # Nova cena opcije po binomnom modelu
        V_new = binomial_option_pricing(S_new, K, T, r, sigma, N, q, option_type="call", style="american")
        
        # Promena cene opcije
        dV_actual = V_new - V0
        
        # Taylor aproksimacija 1. i 2. reda
        dV_approx_delta = delta * dS
        dV_approx_delta_gamma = delta * dS + 0.5 * gamma * (dS ** 2)

        # Promena vrednosti NEHEDŽOVANE pozicije (Short 1 Call)
        # Prodavac opcije gubi ako cena opcije raste -> ΔΠ_unhedged = -(V_new - V0)
        d_pi_unhedged = -dV_actual

        # Promena vrednosti HEDŽOVANE pozicije (Short 1 Call + Δ Akcija)
        # ΔΠ_hedged = -dV_actual + Δ * dS
        d_pi_hedged = -dV_actual + delta * dS

        simulation_results.append({
            "shock_pct": pct * 100,
            "S_new": S_new,
            "dS": dS,
            "V_new": V_new,
            "dV_actual": dV_actual,
            "dV_approx_delta": dV_approx_delta,
            "d_pi_unhedged": d_pi_unhedged,
            "d_pi_hedged": d_pi_hedged,
            "hedge_efficiency_pct": (1 - abs(d_pi_hedged) / (abs(d_pi_unhedged) + 1e-6)) * 100 if pct != 0 else 100.0
        })

    sim_df = pd.DataFrame(simulation_results)
    sim_df.to_csv(output_csv, index=False)

    print("=" * 80)
    print("3. REZULTATI SIMULACIJE PROMENE CENE AKCIJE I DELTA HEDŽINGA")
    print("=" * 80)
    
    display_df = sim_df.copy()
    display_df["shock_pct"] = display_df["shock_pct"].map("{:+.1f}%".format)
    display_df["S_new"] = display_df["S_new"].map("${:.2f}".format)
    display_df["V_new"] = display_df["V_new"].map("${:.2f}".format)
    display_df["d_pi_unhedged"] = display_df["d_pi_unhedged"].map("${:+.2f}".format)
    display_df["d_pi_hedged"] = display_df["d_pi_hedged"].map("${:+.2f}".format)
    display_df["hedge_efficiency_pct"] = display_df["hedge_efficiency_pct"].map("{:.1f}%".format)

    print(display_df[[
        "shock_pct", "S_new", "V_new", "d_pi_unhedged", "d_pi_hedged", "hedge_efficiency_pct"
    ]].to_string(index=False))

    print("\n" + "-" * 60)
    print(f"Rezultati su sačuvani u: {os.path.abspath(output_csv)}")

    # Generisanje grafikona
    plot_delta_hedging(sim_df, S0, V0, delta)


def plot_delta_hedging(sim_df, S0, V0, delta):
    plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

    # Grafik 1: Promena vrednosti pozicija pri promeni cene akcije
    ax1.plot(sim_df["shock_pct"], sim_df["d_pi_unhedged"], 'r-o', linewidth=2, label='Nehedžovana pozicija (Short Call)')
    ax1.plot(sim_df["shock_pct"], sim_df["d_pi_hedged"], 'g-s', linewidth=2.5, label='Delta-Hedžovani portfelj (Short Call + Δ Akcija)')
    ax1.axhline(0, color='black', linestyle='--', alpha=0.7)
    ax1.axvline(0, color='gray', linestyle=':', alpha=0.7)

    ax1.set_xlabel('Promena cene akcije (%)')
    ax1.set_ylabel('Promena vrednosti pozicije ($)')
    ax1.set_title('Poređenje Nehedžovane i Delta-Hedžovane Pozicije')
    ax1.grid(True, linestyle='--', alpha=0.7)
    ax1.legend(frameon=True, facecolor='white', framealpha=0.9)

    # Grafik 2: Efikasnost zaštite od rizika (Hedge Efficiency)
    ax2.plot(sim_df["shock_pct"], sim_df["hedge_efficiency_pct"], 'b-d', linewidth=2, color='#2b5c8f')
    ax2.axhline(100, color='green', linestyle='--', alpha=0.7, label='100% Savršena zaštita')
    ax2.set_xlabel('Promena cene akcije (%)')
    ax2.set_ylabel('Efikasnost Delta Hedžinga (%)')
    ax2.set_title('Efikasnost zaštite u zavisnosti od veličine promena cene')
    ax2.set_ylim(-10, 105)
    ax2.grid(True, linestyle='--', alpha=0.7)
    ax2.legend(frameon=True, facecolor='white', framealpha=0.9)

    plt.tight_layout()
    plot_path = os.path.join(plots_dir, "delta_hedging.png")
    fig.savefig(plot_path, dpi=300)
    plt.close(fig)
    print(f"Sačuvan grafik delta hedžinga: {os.path.abspath(plot_path)}")


if __name__ == "__main__":
    run_delta_hedging_analysis()
