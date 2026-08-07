# Implementacija i analiza modela za vrednovanje američkih opcija na akcije
**Autor:** Compfin Projekat 2026  
**Model:** Cox-Ross-Rubinstein (CRR) Binomni Model  
**Tržišni podaci:** Apple Inc. (ticker: `AAPL`)  

---

## 1. Implementacija modela i poređenje pristupa

Za vrednovanje američkih opcija razmatrana su dva numerička pristupa: **Binomni model (Cox-Ross-Rubinstein - CRR)** i **Black-Scholes-Merton model sa metodom konačnih razlika (Finite Difference Method - FDM)**.

### Poređenje pristupa

| Kriterijum | Binomni model (CRR) | Metoda konačnih razlika (FDM) |
| :--- | :--- | :--- |
| **Konceptualna jednostavnost** | Visoka – diskretno stablo cena akcije i unazadna indukcija. | Srednja/Niska – diskretizacija parcijalnih diferencijalnih jednačina (PDE). |
| **Rano izvršenje (Američke opcije)** | Prirodno i jednostavno: $V_{i,j} = \max(V_{hold}, V_{exercise})$ u svakom čvoru. | Zahteva rešavanje problema slobodne granice (npr. SOR algoritam kod implicitne šeme). |
| **Brzina i složenost** | $O(N^2)$ u vremenu i $O(N)$ u memoriji. | $O(N_t \cdot N_S)$ za prostorno-vremensku mrežu. |
| **Numerička stabilnost** | Uvek stabilan ako je risk-neutralna verovatnoća $0 < p < 1$. | Eksplicitna šema može biti nestabilna ako nivo diskretizacije ne zadovoljava Courant-Friedrichs-Lewy (CFL) uslov. |

**Obrazloženje izbora:** Za ovaj projekat odabran je **Binomni CRR model** jer pruža vrhunsku numeričku preciznost, intuitivno i tačno modelira rano izvršenje američkih opcija (Early Exercise) i garantuje stabilnost pri proračunu.

---

## 2. Analiza ponašanja modela (Osetljivost i konvergencija)

![Volatilnost](plots/volatility_analysis.png)
![Dospeće](plots/maturity_analysis.png)
![Cena akcije](plots/stock_price_analysis.png)
![Konvergencija](plots/convergence_analysis.png)

### Objašnjenje uočenih trendova

1. **Uticaj volatilnosti ($\sigma$):**
   - **Trend:** Povećanje volatilnosti dovodi do monotona i izražena rasta cene i Call i Put opcija (pozitivna **Vega** $\frac{\partial V}{\partial \sigma} > 0$).
   - **Finansijsko/Matematičko objašnjenje:** Veća volatilnost povećava verovatnoću ekstremnih pomeranja cene akcije. Pošto je rizik kupca opcije ograničen na uplaćenu premiju (gubitak ne može biti manji od 0), a potencijalni dobitak je neograničen (kod Call-a) ili velik (kod Put-a), matematički očekivana vrednost po Jensenovoj nejednakosti $E[\max(Payoff, 0)] \ge \max(E[Payoff], 0)$ raste sa širinom raspodele cene akcije.

2. **Uticaj vremena do dospeća ($T$):**
   - **Trend:** Cena američkih opcija raste sa povećanjem vremena do dospeća (negativan vremenski raspad po kupca opcije, odnosno pozitivna vremenska premija).
   - **Finansijsko/Matematičko objašnjenje:** Duže vreme do dospeća daje akciji više vremena za povoljno kretanje cene. Kod američkih opcija, cena nikada ne opada sa povećanjem $T$ jer imalac opcije ima pravo da je izvrši u bilo kom trenutku, pa duže dospeće uključuje sve opcije ranijeg dospeća kao podskup mogućnosti.

3. **Uticaj cene akcije ($S_0$):**
   - **Trend:** Za Call opcije cena raste sa porastom $S_0$ (pozitivna **Delta** $\Delta > 0$), dok za Put opcije cena opada (negativna Delta $\Delta < 0$).
   - **Finansijsko/Matematičko objašnjenje:** Kada je opcija duboko u dobitku (ITM), njena cena konvergira ka unutrašnjoj vrednosti (Intrinsic Value: $S-K$ za Call, $K-S$ za Put). Kada je opcija blizu cene izvršenja (ATM), vremenska vrednost (Time Value = Cena opcije - Intrinsic Value) dostiže svoj maksimum jer je tu najteža procena konačnog ishoda.

4. **Konvergencija ($N$):**
   - **Trend:** Sa povećanjem broja koraka $N$, cena binomnog modela osciluje i konvergira ka kontinuiranoj teoretskoj ceni (po Black-Scholes-Merton formuli).
   - **Finansijsko/Matematičko objašnjenje:** Oscilacije nastaju usled diskretne prirode stabla — u zavisnosti od toga da li je $N$ paran ili neparan broj, čvorovi stabla na dospeću se postavljaju simetrično ili asimetrično u odnosu na cenu izvršenja $K$ (tzv. "even/odd node effect"). Već za $N \ge 100$, oscilacije postaju zanemarljive ($< 0.001\$$).

---

## 3. Validacija modela sa realnim tržišnim podacima (Apple Inc. - `AAPL`)

Podaci su preuzeti sa Yahoo Finance na dan 07.08.2026. za cenu akcije Apple-a $S_0 = \$312.41$, uz bezrizičnu kamatnu stopu $r = 4.5\%$ i godišnju volatilnost $\sigma = 25.39\%$.

![Model vs Market](plots/model_vs_market.png)

### Tabela poređenja cena modela i tržišta

| Tip Opcije | Strike ($K$) | Dospeće | Vreme $T$ (dana) | Tržišna cena ($) | Cena modela (Američka) | Apsolutna greška ($) | Relativna greška (%) | Premija rano-izvršenja ($) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **CALL** | 312.5 | 2026-08-12 | 4 | $3.75 | $3.54 | $0.21 | 5.7% | $0.000 |
| **CALL** | 310.0 | 2026-08-12 | 4 | $5.10 | $4.92 | $0.18 | 3.5% | $0.000 |
| **PUT** | 312.5 | 2026-08-12 | 4 | $3.85 | $3.48 | $0.37 | 9.7% | $0.009 |
| **PUT** | 310.0 | 2026-08-12 | 4 | $2.75 | $2.36 | $0.39 | 14.2% | $0.006 |
| **CALL** | 310.0 | 2026-09-04 | 27 | $10.29 | $10.42 | $0.13 | 1.3% | $0.000 |
| **CALL** | 315.0 | 2026-09-04 | 27 | $7.93 | $7.92 | $0.01 | **0.2%** | $0.000 |
| **PUT** | 310.0 | 2026-09-04 | 27 | $7.34 | $7.10 | $0.24 | 3.2% | $0.055 |
| **PUT** | 315.0 | 2026-09-04 | 27 | $9.80 | $9.61 | $0.19 | 2.0% | $0.082 |

### Statističke mere odstupanja

* **Mean Absolute Error (MAE):** **$0.22** (Model odstupa u proseku za samo 22 centa od tržišne cene)
* **Root Mean Squared Error (RMSE):** **$0.24**
* **Mean Absolute Percentage Error (MAPE):** **4.96%** (Prosečna greška je ispod 5%)

---

## 4. Diskusija rezultata

### 1. Da li postoje razlike između cene modela i tržišne cene?
Da, postoje minimalna odstupanja (u proseku $0.22\$$, odnosno ispod 5%). Za opcije sa dužim dospećem (27 dana), poklapanje modela i tržišta je izuzetno visoko (greške iznose svega 0.2% do 3.2%).

### 2. Koji su mogući razlozi odstupanja?
Odstupanja proizilaze iz sledećih faktora:
- **Pretpostavka konstantne volatilnosti (Implied Volatility Smile):** Black-Scholes i CRR model pretpostavljaju da je volatilnost konstantna za sve strike-ove i dospeća. Na realnom tržištu postoji "volatility smile/skew", gde opcije koje su dalje od cene (OTM/ITM) imaju višu impliciranu volatilnost.
- **Tržišni raspon (Bid-Ask Spread):** Tržišna cena predstavlja srednju cenu (Mid Price). Kod kratkoročnih opcija spread može činiti značajan procenat cene opcije.
- **Diskretnost dividendi:** Model pretpostavlja kontinualni dividend yield ($q$), dok kompanije isplaćuju dividende u diskretnim vremenskim trenucima (kvartalno).

### 3. Kada je optimalno rano izvršenje (Early Exercise) i kako se odražava na vrednost?
- **Američka Put opcija:** Premija ranog izvršenja ($V_{american} - V_{european}$) je **pozitivna** ($0.01\$ - 0.08\$$). Rano izvršenje Put opcije je optimalno kada je opcija duboko u dobitku (ITM), jer imalac opcije ranijim izvršenjem dobija novac u gotovini odmah i može ga investirati po bezrizičnoj stopi $r$.
- **Američka Call opcija:** Za opcije bez dividende (ili sa malom dividendom), premija ranog izvršenja je **$0.000**. Nikada nije optimalno rano izvršiti američku Call opciju pre samog dospeća jer time vlasnik gubi vremensku vrednost opcije (Time Value) i odlaže plaćanje cene izvršenja $K$.

### 4. Šta je važnije za slaganje sa tržišnom cenom: numerički ili ulazni finansijski parametri?
**Ulazni finansijski parametri ($\sigma, r, q$) su daleko važniji.**
Povećanje numeričkog parametra $N$ sa 100 na 1000 menja cenu opcije za manje od $0.005\$$. Međutim, promena ulazne volatilnosti $\sigma$ za samo 2% menja cenu opcije za preko $0.50\$$. Stoga je precizna kalibracija finansijskih parametara (posebno volatilnosti) ključna za tačnost na tržištu.

### 5. Predlozi unapređenja za profesionalnu primenu
Za profesionalno trgovanje i upravljanje rizikom predlažu se sledeća unapređenja:
1. **Implied Volatility Surface (Površina volatilnosti):** Korišćenje različite volatilnosti $\sigma(K, T)$ za svaki strike i dospeće umesto jedinstvene konstante.
2. **Modeli sa stohastičkom volatilnošću:** Primena **Heston modela** ili **Sabr modela** koji modeliraju volatilnost kao stohastički proces.
3. **Modeli sa skokovima (Jump-Diffusion):** Inkorporiranje Mertonovih skokova cena radi boljeg objašnjenja naglih tržišnih šokova.
4. **Trinomial Trees / Leisen-Reimer stabla:** Korišćenje trogranih stabala radi brže konvergencije i smanjenja oscilacija parnih/neparnih koraka.
