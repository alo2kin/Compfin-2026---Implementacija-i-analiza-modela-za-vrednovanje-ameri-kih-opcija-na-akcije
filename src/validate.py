import os
import sys
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Dodajemo src u python path
sys.path.append(os.path.dirname(__file__))

from binomial import binomial_option_pricing

# Osiguravamo UTF-8 ispis na Windows terminalu
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

# Putanje do fajlova
data_dir = os.path.join(os.path.dirname(__file__), "..", "data")
reports_dir = os.path.join(os.path.dirname(__file__), "..", "reports")
plots_dir = os.path.join(reports_dir, "plots")

os.makedirs(plots_dir, exist_ok=True)

input_csv = os.path.join(data_dir, "validation_data.csv")
output_csv = os.path.join(data_dir, "validation_results.csv")


def run_validation():
    if not os.path.exists(input_csv):
        print(f"Greška: Fajl {input_csv} ne postoji! Prvo pokrenite market_data1.py.")
        return

    df = pd.read_csv(input_csv)
    results = []

    N_steps = 200 # Broj koraka za visoku preciznost CRR modela

    for idx, row in df.iterrows():
        S0 = float(row["S0"])
        K = float(row["strike"])
        T = float(row["T"])
        r = float(row["risk_free_rate"])
        sigma = float(row["volatility"])
        q = float(row["dividend_yield"])
        opt_type = str(row["option_type"]).lower()
        market_price = float(row["market_price"])

        # Računanje cene pomoću Binomnog modela (Američka opcija)
        model_amer = binomial_option_pricing(
            S0=S0, K=K, T=T, r=r, sigma=sigma, N=N_steps, q=q,
            option_type=opt_type, style="american"
        )

        # Računanje cene pomoću Binomnog modela (Evropska opcija)
        model_euro = binomial_option_pricing(
            S0=S0, K=K, T=T, r=r, sigma=sigma, N=N_steps, q=q,
            option_type=opt_type, style="european"
        )

        abs_err = abs(model_amer - market_price)
        pct_err = (abs_err / market_price) * 100.0 if market_price > 0 else 0.0
        early_ex_premium = model_amer - model_euro

        results.append({
            "ticker": row["ticker"],
            "option_type": opt_type.upper(),
            "strike": K,
            "expiration": row["expiration"],
            "T_days": int(T * 365.25),
            "market_price": market_price,
            "model_american": model_amer,
            "model_european": model_euro,
            "abs_error": abs_err,
            "pct_error": pct_err,
            "early_ex_premium": early_ex_premium
        })

    res_df = pd.DataFrame(results)

    # Čuvanje rezultata
    res_df.to_csv(output_csv, index=False)

    print("=" * 80)
    print("REZULTATI VALIDACIJE: BINOMNI MODEL VS TRŽIŠNE CENE (AAPL)")
    print("=" * 80)
    
    formatted_df = res_df.copy()
    formatted_df["market_price"] = formatted_df["market_price"].map("${:.2f}".format)
    formatted_df["model_american"] = formatted_df["model_american"].map("${:.2f}".format)
    formatted_df["abs_error"] = formatted_df["abs_error"].map("${:.2f}".format)
    formatted_df["pct_error"] = formatted_df["pct_error"].map("{:.1f}%".format)
    formatted_df["early_ex_premium"] = formatted_df["early_ex_premium"].map("${:.3f}".format)

    print(formatted_df[[
        "option_type", "strike", "expiration", "T_days", 
        "market_price", "model_american", "abs_error", "pct_error", "early_ex_premium"
    ]].to_string(index=False))

    mae = res_df["abs_error"].mean()
    rmse = np.sqrt((res_df["abs_error"] ** 2).mean())
    mape = res_df["pct_error"].mean()

    print("\n" + "-" * 50)
    print("STATISTIKA GREŠKE VREDNOVANJA:")
    print(f"Mean Absolute Error (MAE):     ${mae:.2f}")
    print(f"Root Mean Squared Error (RMSE): ${rmse:.2f}")
    print(f"Mean Absolute Percentage Error (MAPE): {mape:.2f}%")
    print("-" * 50)
    print(f"Rezultati su sačuvani u: {os.path.abspath(output_csv)}")

    # Generisanje grafikona poređenja
    plot_comparison(res_df)


def plot_comparison(res_df):
    plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
    fig, ax = plt.subplots(figsize=(12, 6))

    labels = [f"{row['option_type']} K={row['strike']:.0f}\n({row['expiration'][-5:]})" for _, row in res_df.iterrows()]
    x = np.arange(len(labels))
    width = 0.35

    rects1 = ax.bar(x - width/2, res_df["market_price"], width, label='Tržišna cena (Mid Price)', color='#2b5c8f')
    rects2 = ax.bar(x + width/2, res_df["model_american"], width, label='Binomni Model (CRR)', color='#e07a5f')

    ax.set_ylabel('Cena opcije ($)')
    ax.set_title('Poređenje Tržišnih cena i Cena Binomnog modela za AAPL opcije')
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9)
    ax.legend()
    ax.grid(True, linestyle='--', alpha=0.5)

    # Dodavanje vrednosti iznad stubaca
    for bar in rects1:
        height = bar.get_height()
        ax.annotate(f'${height:.2f}', xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3), textcoords="offset points", ha='center', va='bottom', fontsize=8)

    for bar in rects2:
        height = bar.get_height()
        ax.annotate(f'${height:.2f}', xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3), textcoords="offset points", ha='center', va='bottom', fontsize=8, color='#9e2a2b')

    plt.tight_layout()
    plot_path = os.path.join(plots_dir, "model_vs_market.png")
    fig.savefig(plot_path, dpi=300)
    plt.close(fig)
    print(f"Sačuvan grafik poređenja: {os.path.abspath(plot_path)}")


if __name__ == "__main__":
    run_validation()
