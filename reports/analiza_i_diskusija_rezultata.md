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

---

## 5. Delta Hedžing na konkretnom primeru

Za analizu primene i efikasnosti Delta hedžinga u praksi, izabrana je **Američka Call opcija na akciju Apple Inc. (`AAPL`)** sa sledećim finansijskim parametrima:
* **Trenutna cena akcije ($S_0$):** $\$311.92$
* **Cena izvršenja ($K$):** $\$310.00$ (At-The-Money / blago ITM)
* **Vreme do dospeća ($T$):** $0.0748$ godina ($27$ dana, datum dospeća 04.09.2026.)
* **Volatilnost ($\sigma$):** $25.39\%$ | **Bezrizična stopa ($r$):** $4.5\%$ | **Dividenda ($q$):** $0.35\%$

### A) Određivanje Grčkih slova (Delta $\Delta$ i Gamma $\Gamma$)

Pomoću metoda centralnih konačnih razlika u binomnom modelu dobijene su vrednosti:
* **Cena Call opcije ($V_0$):** **$\$10.85$**
* **Delta ($\Delta = \frac{\partial V}{\partial S_0}$):** **$0.5636$**  
  *Finansijsko značenje:* Za svaki porast cene akcije za $1\$$, cena Call opcije se poveća za oko $0.5636\$$.
* **Gamma ($\Gamma = \frac{\partial^2 V}{\partial S_0^2}$):** **$0.016619$**  
  *Finansijsko značenje:* Meri stopu promene same Delte pri pomeranju cene akcije (konveksnost cene opcije).

### B) Formiranje Delta-hedžovane pozicije

Pretpostavimo da je investitor izdat (prodao / kratka pozicija) **1 Call opciju** (Short 1 Call).  
Da bi u potpunosti eliminisao rizik kretanja cene akcije, investitor kupuje $\Delta = 0.5636$ jedinica osnovne akcije (Long $\Delta$ akcija).

Ukupna početna vrednost hedžovanog portfelja $\Pi_0$ iznosi:
$$\Pi_0 = -V_{call} + \Delta \cdot S_0 = -\$10.85 + (0.5636 \times \$311.92) = \$164.93$$

![Delta Hedging](plots/delta_hedging.png)

### C) Analiza promene vrednosti pri rastu i padu cene akcije

Simulirani su cenovni šokovi akcije u rasponu od $-10\%$ do $+10\%$ u odnosu na početnu cenu $S_0 = \$311.92$:

| Promena $S_0$ (%) | Nova cena $S'$ ($) | Nova cena Call $V'$ ($) | Promena Nehedžovane Pozicije ($\Delta \Pi_{unhedged}$) | Promena Hedžovanog Portfelja ($\Delta \Pi_{hedged}$) | Efikasnost Hedžinga (%) |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **-10.0%** | $280.72 | $1.07 | +$9.79 | -$7.79 | 20.4% |
| **-5.0%** | $296.32 | $4.12 | +$6.73 | -$2.06 | 69.4% |
| **-2.0%** | $305.68 | $7.67 | +$3.19 | -$0.33 | **89.7%** |
| **-1.0%** | $308.80 | $9.18 | +$1.68 | -$0.08 | **95.2%** |
| **0.0%** | $311.92 | $10.85 | $0.00 | $0.00 | **100.0%** |
| **+1.0%** | $315.03 | $12.69 | -$1.84 | -$0.08 | **95.6%** |
| **+2.0%** | $318.15 | $14.69 | -$3.83 | -$0.32 | **91.7%** |
| **+5.0%** | $327.51 | $21.50 | -$10.65 | -$1.86 | 82.5% |
| **+10.0%** | $343.11 | $34.99 | -$24.13 | -$6.55 | 72.8% |

### D) Tumačenje dobijenih rezultata i efikasnost zaštite od rizika

1. **Visoka efikasnost kod malih promena cene ($\pm 1\%$ do $\pm 2\%$):**
   * Kod nehedžovane pozicije (Short Call), pri promeni cene akcije za $+1\%$, prodavac trpi gubitak od $-\$1.84$.
   * Kod Delta-hedžovanog portfelja, dobitak na kupljenim akcijama ($+0.5636 \times \$3.12 = +\$1.76$) skoro u potpunosti neutrališe gubitak na opciji ($-\$1.84$), tako da je neto promena portfelja **samo $-\$0.08$** (efikasnost zaštite **95.6%**).

2. **Pojava Gamma rizika kod većih pomaka cene ($\pm 5\%$ do $\pm 10\%$):**
   * Zašto Delta hedžing nije 100% savršen za velike promene cene?
   * Odgovor leži u **konveksnosti cene opcije (Gamma risk)**. Taylor-ov razvoj cene opcije drugog reda glasi:
     $$\Delta V_{call} \approx \Delta \cdot \Delta S + \frac{1}{2} \Gamma (\Delta S)^2$$
     Kod velikih skokova ili padova cene akcije, Delta ($\Delta$) se sama menja za $\Gamma \cdot \Delta S$. Pošto je portfolio formiran sa statičkim koeficijentom $\Delta_0 = 0.5636$, stvara se nehedžovani ostatak srazmeran $\frac{1}{2} \Gamma (\Delta S)^2$.

3. **Kako i šta promeniti u kodu/sistemu za potpunu zaštitu (Dinamički Delta Hedžing):**
   * **Dinamičko rebalansiranje (Dynamic Hedging):** U kodu bi trebalo dodati vremensku petlju kroz trgovačke dane ($t_1, t_2, \dots$) koja u svakom vremenskom koraku ponovo izračunava novu Deltu $\Delta(S_t, t)$ i dokupuljuje/prodaje razliku akcija $\Delta_{new} - \Delta_{old}$.
   * **Gamma-Delta Hedžing:** Uvođenje druge opcije u portfelj kako bi se neutralisala i Delta ($\Delta=0$) i Gamma ($\Gamma=0$), čime bi portfelj postao potpuniji i imuniji na veće cenovne šokove.

