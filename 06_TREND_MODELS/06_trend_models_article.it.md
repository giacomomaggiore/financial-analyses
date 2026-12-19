

## <b>Sei modi per seguire un trend</b>

_Again_: il trend following è molto semplice sulla carta: posizione long sugli asset che hanno fatto bene e short altrimenti. 

In realtà, la situazione si complica notevolmente in quanto <b>1)</b> non esiste un'unica definizione di trend <b>2)</b> i risultati dipendono notevolmente dal modello e dai parametri scelti.

<a href="https://giacomomaggiore.com/blog/23-trend-following" target="_blank">In uno scorso backtest </a>su una semplice strategia di trend basata su medie mobili esponenziali e break di prezzo, i risultati si sono infatti dimostrati <b>fortemente sensibili </b>a periodi di osservazione, stime dei costi e frequenza di ribilanciamento.

_Purtroppo/per fortuna tuttavia..._clo studio non può esaurirsi qua: il trend following non è così noioso e, partendo dalla stessa intuizione long/short in base alla performance passata, è possibile implementare la strategia con approcci totalmente diversi.

Studiando infatti <b>6 diversi modelli</b> di trend, prima come strategie <b>standalone</b> e successivamente come<b> "terza gamba"</b> in un portafoglio azioni/obbligazioni, _i.e._ sostituendo il 20% della componente obbligazionaria con trend following, si notano profonde differenze, come <b>1)</b> diversi modelli tradano a mercato con frequenze e reattività diverse <b> 2)</b> contribuiscono in modo diverso all'asset allocation.

---

## <b>Subtitle</b>

Come anticipato, i sei modelli cercano di catturare, con funzioni diverse, la performance passata di uno strumento. _In particolare,_ indichiamo con $P_t$ il prezzo di chiusura di una serie <a href="https://qoppac.blogspot.com/2015/05/systems-building-futures-rolling.html" target="_blank">Panama-adjusted</a> e con $s_t\in\{-1,0,+1\}$ una posizione short, flat o long, funzione di $P_t$ e dei parametri specifici di ogni modello.

Una volta determinato il segnale $s_t$, tutte le strategie allocano il rischio _(capitale)_ seguendo lo stesso algoritmo, in modo che ogni asset class <b>contribuisca egualmente </b>alla volatilità del portafoglio e che, _all'interno di ogni asset class,_ ogni singolo contratto riceva <b> peso inversamente proporzionale</b> alla propria volatilità.

<b>>Time-series momentum</b>

Nella sua versione più primitiva, il modello prende posizione nella direzione della variazione netta di prezzo delle ultime 252 sedute _(un anno solare)_.
$$
s_t=\operatorname{sgn}(P_t-P_{t-252}).
$$

<b>>EMA</b>

Attribuendo invece importanza ridotta alle osservazioni nel passato, il modello prende posizione long quando la media mobile esponenziale veloce è sopra quella lenta e short quando è sotto.

$$
E_t^{(n)}=\alpha_nP_t+(1-\alpha_n)E_{t-1}^{(n)},\qquad
\alpha_n=\frac{2}{n+1},\qquad
s_t=\operatorname{sgn}(E_t^{(32)}-E_t^{(128)}).
$$

<b>>Donchian Breakout</b> 

_Nonostante_ il nome possa sembrare complesso, la regola alla base della strategia è semplice: si entra alla rottura del canale delle 100 sedute precedenti e si esce alla rottura del lato opposto del canale a 50 sedute, considerando che nessuno dei due canali include la chiusura corrente.

$$
H_{n,t}=\max_{1\le j\le n}P_{t-j},\qquad L_{n,t}=\min_{1\le j\le n}P_{t-j}.
$$
$$
s_t=\begin{cases}
+1 & P_t>H_{100,t},\\
-1 & P_t<L_{100,t},\\
0 & (s_{t-1}=+1\ \text{and}\ P_t<L_{50,t})\ \text{or}\\
  & (s_{t-1}=-1\ \text{and}\ P_t>H_{50,t}),\\
s_{t-1} & \text{otherwise}.
\end{cases}
$$

<b>>Rolling regression</b>

_Complicando un po' le cose..._ il modello esegue una regressione lineare sulle ultime chiusure e assume posizione nella direzione della pendenza se il valore assoluto del $t$-stat supera una soglia, fungendo da filtro sulla forza del trend. Si noti come un periodo di osservazione più esteso reagisce generalmente più lentamente, mentre una soglia più alta filtra più segnali.

$$
P_{t-125+j}=a_t+b_tj+\varepsilon_j,\qquad j=0,\ldots,125.
$$
$$
T_t=\frac{\hat b_t}{\widehat{\operatorname{SE}}(\hat b_t)},\qquad
s_t=\operatorname{sgn}(T_t)\,\mathbf{1}\{|T_t|>2\}.
$$


<b>Kalman filter </b> 

Il modello stima un livello $\ell_t$ e una pendenza $b_t$ variabili e non osservati direttamente, considerando quindi il prezzo di chiusura un'osservazione rumorosa del livello e, di conseguenza, prende posizione usando solo il segno della pendenza latente.
$$
P_t=\ell_t+\epsilon_t,\qquad
\ell_t=\ell_{t-1}+b_{t-1}+\eta_t,\qquad b_t=b_{t-1}+\zeta_t.
$$
$$
s_t=\operatorname{sgn}\!\left(\mathbb{E}[b_t\mid P_1,\ldots,P_t]\right).
$$

<b>> Directional change aggiustato per la volatilità</b>

La strategia mantiene la direzione del trend finché il prezzo non inverte abbastanza rispetto alla chiusura più favorevole da quando è iniziata la direzione corrente. _A differenza di Donchian,_ però, l' estremo "non scade" dopo un intervallo fisso, _bensì_ la soglia di inversione è proporzionale alla deviazione standard delle variazioni di prezzo precedenti. <br/>_A parità di altre condizioni,_ volatilità piu alta richiede quindi un'inversione di prezzo più ampia.

$$
\Delta P_u=P_u-P_{u-1},\qquad h_t=2\,\operatorname{SD}(\Delta P_{t-63},\ldots,\Delta P_{t-1}).
$$

Indicando con $H_{t-1}$ il massimo progressivo  con $L_{t-1}$ il minimo progressivo:

$$
s_t=\begin{cases}
-1 & s_{t-1}=+1\ \text{and}\ H_{t-1}-P_t\ge h_t,\\
+1 & s_{t-1}=-1\ \text{and}\ P_t-L_{t-1}\ge h_t,\\
s_{t-1} & \text{otherwise}.
\end{cases}
$$

_Come emerge chiaramente dalle  definizioni,_ ogni versione del trend contiene numerosi parametri di riferimento, spesso non omologabili tra di loro, motivo per cui <b>1)</b> il confronto resta comunque _"in-equo"_ in quanto performance diverse potrebbero dipendere da scelte non paragonabili nei parametri <b>2)</b> sarebbe interessante testare ogni strategia in uno spazio multidimensionale considerando ogni possibile combinazione.

---

## <b>Sei terze gambe</b>

Pur partendo dalla stessa intuizione, i risultati sono piuttosto diversi: <b>momentum performa bene</b> con un CAGR del 9.78%, _al contrario_ Kalman rende lo 0.97% annualizzato e, _"peggio ancora"_ directional change chiude con −4.57%.

![Crescita di USD 1 nelle sei strategie trend autonome, nel portafoglio 100% azionario e nel 60/40](OUTPUT/images/standalone-growth.png)

| Segnale | Rendimento cumulato | Peggior anno | CAGR | Volatilità ann. | Drawdown max | Sharpe | Sortino | Information ratio | Calmar |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Momentum | 691.12% | −18.51% | 9.78% | 16.06% | −36.41% | 0.5663 | 0.9426 | 0.0785 | 0.2686 |
| EMA | 350.95% | −20.12% | 7.03% | 15.89% | −34.76% | 0.4091 | 0.6802 | −0.0331 | 0.2023 |
| Donchian | 431.78% | −9.14% | 7.83% | 16.80% | −26.35% | 0.4395 | 0.7455 | 0.0048 | 0.2971 |
| Regressione | 603.93% | −14.32% | 9.20% | 15.75% | −37.09% | 0.5398 | 0.8919 | 0.0536 | 0.2481 |
| Kalman | 23.82% | −25.80% | 0.97% | 14.48% | −63.25% | 0.0309 | 0.0464 | −0.3156 | 0.0153 |
| Directional change | −64.56% | −26.25% | −4.57% | 13.42% | −78.80% | −0.3972 | −0.5088 | −0.6046 | −0.0580 |


Consideriamo invece sei variazioni del <b>60/20/20</b>, ciascuna con un diverso segnale trend.

![Crescita di USD 1 nei sei portafogli 60/20/20, nel portafoglio 100% azionario e nel 60/40](OUTPUT/images/portfolio-growth.png)

| Portafoglio | Rendimento cumulato | Peggior anno | CAGR | Volatilità ann. | Drawdown max | Sharpe | Sortino | Information ratio | Calmar |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 100% azionario | 436.50% | −40.71% | 7.87% | 15.57% | −54.03% | 0.4673 | 0.6713 | — | 0.1457 |
| 60/40 | 288.80% | −21.98% | 6.32% | 10.28% | −34.13% | 0.4978 | 0.7329 | −0.3416 | 0.1851 |
| 60/20/20 momentum | 450.52% | −16.12% | 8.00% | 10.08% | −27.98% | 0.6624 | 1.0148 | −0.0827 | 0.2858 |
| 60/20/20 EMA | 393.48% | −17.00% | 7.47% | 9.87% | −27.99% | 0.6238 | 0.9502 | −0.1523 | 0.2668 |
| 60/20/20 Donchian | 407.63% | −15.66% | 7.60% | 9.96% | −27.50% | 0.6311 | 0.9768 | −0.1318 | 0.2765 |
| 60/20/20 regressione | 432.66% | −17.96% | 7.84% | 10.00% | −28.86% | 0.6513 | 0.9942 | −0.1051 | 0.2716 |
| 60/20/20 Kalman | 271.22% | −18.14% | 6.10% | 10.02% | −27.49% | 0.4872 | 0.7445 | −0.3419 | 0.2218 |
| 60/20/20 directional change | 189.63% | −14.84% | 4.91% | 10.00% | −29.29% | 0.3759 | 0.5546 | −0.5136 | 0.1678 |

Si nota subito come aggiungendo Momentum, EMA, Donchian e regressione <b>migliorino  Sharpe e Sortino </b> rispetto al benchmark e, _per tutte le strategie trend_  drawdown mensili sono meno profondi e i peggiori anni solari in termini di rendimento risultano meno negativi _(a discapito di un ridotto CAGR nel caso di Kalman e directional change)._

Sostituendo invece il 20% di obbligazioni con <b>liquidità</b> _(con ritorno $\approx$ FED rate)_, il portafoglio di controllo <b>60-20-cash</b> ribilanciato trimestralmente dimostra un CAGR del 5.99%, uno Sharpe di 0.491 e un drawdown massimo mensile del −34.49%, ottenendo comunque un profilo rischio-rendimento superiore a full-azionario e molto simile al 60-40.

Gli Sharpe osservati tuttavia lasciano il tempo che trovano... considerando la <b>differenza di Sharpe annualizzata</b> rispetto al benchmark, gli intervalli di confidenza non comprendono sempre valori positivi e la media resta abbastanza <b>insignificante statisticamente</b>, registrando un <b>p-value minimo</b> pari a "solo" 0.0940 _(momentum)_: nessuno riporta infatti un livello di confidenza superiore al 95%.

| Segnale 60/20/20 vs. 60/40 | Differenza di Sharpe annualizzato | Intervallo individuale al 95% | $p$ unilaterale corretto |
|---|---:|---:|---:|
| Momentum | +0.1646 | [0.0203, 0.3317] | 0.0940 |
| EMA | +0.1260 | [−0.0252, 0.3054] | 0.2011 |
| Donchian | +0.1333 | [−0.0224, 0.3240] | 0.2011 |
| Regressione | +0.1535 | [−0.0009, 0.3313] | 0.1456 |
| Kalman | −0.0107 | [−0.1614, 0.1545] | 0.7895 |
| Directional change | −0.1220 | [−0.2684, 0.0406] | 0.9544 |

## <b>Diversificazione</b>

Tornando però al ruolo del trend nell'asset allocation _(almeno per l'investitore retail)_, la ratio per sostituire una parte delle obbligazioni con il trend non deve necessariamente essere un rendimento assoluto maggiore <s>o una pretesa di alpha</s>, bensì l'idea di aggiungere la famosa "terza gamba" e <b>diversificare </b> maggiormente il portafoglio quando azioni e obbligazioni fanno schifo.

Analizzando infatti il legame tra le strategie di trend standalone e i portafogli di mercato, le <b>correlazioni mensili</b> sono tutto sommato simili e vicine allo zero.<br/>Si noti anche che, _coerentemente con i rispettivi Sharpe e CAGR ottenuti,_ momentum, EMA, Donchian breakout e regression correlano molto bene tra loro, a significare che, nonostante il modello possa sembrare diverso sulla carta, a mercato adottano posizioni e <b>catturano segnali tutto sommato simili.</b>

![Correlazioni di Pearson dei rendimenti mensili in USD tra strategie trend autonome, azioni e 60/40](OUTPUT/images/monthly-correlation-matrix.png)

Anche considerando le correlazioni rolling, esse oscillano attorno allo zero, attestandosi su minimi locali in presenza di eventi macroeconomici/finanziari/politici durante cui i benchmark soffrono.

![Correlazioni sui 12 mesi precedenti tra i rendimenti delle strategie trend autonome e le azioni dei mercati sviluppati](OUTPUT/images/rolling-equity-correlation.png)

Considerando invece il rendimento in eccesso tra il 60-20-20 e il 60-40, si nota come l'aggiunta di trend _(almeno per i 4 modelli "top-performer"),_ nella maggior parte degli anni, sia prossima/poco sopra lo zero con <b>valore atteso positivo</b> e mostri  spike positivi _(i.e. maggior beneficio sostituendo il 20% di bond con trend)_ in momenti difficili per i portafogli di mercato.

![Rendimenti annui 60/20/20 meno i rendimenti 60/40 dal 2003 al 2023, in punti percentuali](OUTPUT/images/annual-return-differences.png)

## <b>Attività di trading e attribuzione dei rendimenti</b>

Modelli matematici diversi, :oltre che tradurre i dati di mercato in segnali di investimento in modo diverso,_ mostrano anche comportamenti a mercato abbastanza differenti che tuttavia, con una buona dose di approssimazione, possono essere divisi in 2 categorie: momentum, EMA, Donchian e regression presentnao <b>numero ridotto di entrate</b> long/short e <b>turnover più ridotto.</b> Al contrario, Kalman e directional change entrano a mercato piu frequentemente con turnover più elevato. 

| Segnale | Entrate long | Entrate short | Modifiche delle posizioni per mercato | Turnover annuo / NAV | Mediana contratti long | Mediana contratti short |
|---|---:|---:|---:|---:|---:|---:|
| Momentum | 275 | 274 | 15,696 | 43.02 | 891 | 725 |
| EMA | 227 | 225 | 14,798 | 39.33 | 606 | 442 |
| Donchian | 246 | 207 | 10,164 | 39.82 | 511 | 339 |
| Regressione | 201 | 192 | 13,245 | 36.86 | 689 | 478 |
| Kalman | 1,234 | 1,232 | 13,683 | 134.10 | 278 | 234 |
| Directional change | 2,018 | 2,017 | 12,466 | 193.17 | 136 | 110 |

Allo stesso modo, le strategie differiscono nella contribuzione long/short relativa sul rendimento totale, calcolata come percentuale sul rendimento totale dall'inizio della performance _(si noti quindi che le % non devono sommare a 100...)_.

| Segnale | Long | Short | Liquidità | Costo di trading | Costo di roll | Totale | Long / rendimento netto | Short / rendimento netto |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Momentum | 672.23% | 165.09% | 131.19% | −197.09% | −80.31% | 691.12% | 97.27% | 23.89% |
| EMA | 453.58% | −22.80% | 88.49% | −116.45% | −51.88% | 350.95% | 129.24% | −6.50% |
| Donchian | 397.62% | 105.29% | 93.27% | −119.82% | −44.58% | 431.78% | 92.09% | 24.39% |
| Regressione | 583.53% | 105.78% | 112.14% | −136.90% | −60.62% | 603.93% | 96.62% | 17.52% |
| Kalman | 317.42% | −103.87% | 43.96% | −207.31% | −26.39% | 23.82% | 1,332.75% | −436.11% |
| Directional change | 172.19% | −95.91% | 24.37% | −151.66% | −13.55% | −64.56% | −266.70% | 148.56% |


## <b>Perché i segnali si comportano in modo diverso?</b>

_Al di là dei numeri,_ resta interessante come scelte modellistiche diverse impattino l'attività a mercato e come <b>"interpretazioni diverse"</b> dei prezzi influenzino performance, volatilità e reattività della strategia.

Momentum, _ad esempio,_ "somma" 252 data point _(1 anno di dati)_ per dedurre un segnale di trading: motivo per cui una singola inversione non basta a cambiarne la direzione, evento che Donchian, tramite i canali di rottura, modellizza e traduce in posizione long/short diversamente.

EMA, _al contrario,_ attribuisce maggiore rilevanza a dati più recenti, catturando quindi in modo più veloce movimenti che potrebbero essere trascurati da un semplice momentum o da Donchian quando tali movimenti non si manifestano con prezzi abbastanza forti.

Kalman. stimando ripetutamente una pendenza variabile, prende posizione in base al suo segno senza una fascia neutrale: di conseguenza anche un piccolo cambiamento intorno allo zero può far passare una posizione da long a short o viceversa.

L'aggiustamento per la volatilità adottato da directional change lega invece la dinamica/reattività alle dinamiche dei prezzi, _senza però_ un vantaggio unidirezionale predefinito: una reazione più rapida può cogliere prima un vero cambio di direzione, ma può anche comportare più operazioni e costi quando i prezzi oscillano avanti e indietro.

Resta comunque sorprendente che momentum, <b>nonostante la sua intuitività e semplicità</b>, resti, _in questo specifico setting,_ il modello "migliore".

Assumendo infatti che ogni variazione di prezzo giornaliera abbia una componente di tendenza <b>(drift)</b> di lungo periodo costante e una <b>stocastica</b>, possiamo scrivere:

$$
\Delta P_i=\mu+\varepsilon_i.
$$

Inoltre, assumendo $\varepsilon \sim N(0, \sigma^2)$, le componenti stocastiche hanno valore atteso nullo e di conseguenza il drift atteso su $n$ giorni cresce come $n\mu$, mentre il rumore cresce come $\sqrt{n}\sigma$.

_Di conseguenza,_ aggiungere osservazioni rende più facile distinguere un trend persistente dal rumore, ma, _al contrario,_ periodo di osservazione più lungo può reagire troppo lentamente e non catturare in tempo il reversal, motivo per cui un segnale più rapido è utile solo se i benefici della reazione superano i maggiori costi di trading e l'apparente "supremazia" di momentum dipende in realtà dalle finestre di osservazione e dalle condizioni di trading a mercato.


## <b>Subtitle</b>

Dire "trend following" è un po' come andare al ristorante e ordinare "cibo": l'intuizione generale è chiara, ma il risultato finale dipende fortemente da <b>che cosa decidiamo di mettere sul piatto</b>. 

Nonostante infatti tutte e sei le componenti trend abbiano attenuato i drawdown rispetto a un 60/40, solo quattro hanno aumentato il CAGR, i test sullo Sharpe divergono parecchio e <b>non sono significativi.</b>

Il fattore limitante è che, _per l'investitore retail,_ implementare strategie simili è quasi sempre impraticabile, per via dei margini elevati richiesti, dell'utilizzo della leva e di una gestione del portafoglio _(e del rischio)_ tutt'altro che passiva.

_Fortunatamente tuttavia,_ ciò non è necessario: sacrificare una percentuale di bonds in favore di trend following resta comunque fattibile tramite l'utilizzo di ETF come <a href="https://www.imgp.com/us/dbmf/" target="_blank">DBMF</a>, la cui disponibilità dipende dal paese e dal broker.

Ciò nonostante... resterebbe interessante <b>1) combinare più segnali </b> di trend in un'unica strategia <b>2)testare ogni strategia con diversi parametri </b> e contratti investibili <b>3)</b> analizzare nel dettaglio gli ETF trend investibili e fare <b>reverse engineering </b> della strategia, considerando lo storico delle holdings, la metodologia pubblica ed eseguendo regressioni sui rendimenti delle strategie simulate... _ma questa è un'altra storia!_

Cheers!

![Come mi immagino un portafoglio trend!](OUTPUT/images/wind-boat.png)


## <b>Appendice tecnica</b>


| Contratto | Mercato | ID fornitore | Inizio serie | Unità di quotazione | USD per punto |
|---|---|---|---|---|---:|
| ES | E-mini S&P 500 | `SP500` | 1982-09-14 | Punti indice | 50 |
| ZT | US 2-year Treasury note | `US2` | 2000-03-02 | % del valore nominale | 2,000 |
| ZN | US 10-year Treasury note | `US10` | 1982-08-30 | % del valore nominale | 1,000 |
| 6J | Japanese yen | `JPY` | 1977-06-14 | USD per JPY | 12,500,000 |
| 6B | British pound | `GBP` | 1975-12-16 | USD per GBP | 62,500 |
| CL | WTI crude oil | `CRUDE_W` | 1990-10-16 | USD per barile | 1,000 |
| NG | Henry Hub natural gas | `GAS_US` | 1990-07-26 | USD per MMBtu | 10,000 |
| GC | Gold | `GOLD` | 1975-04-01 | USD per oncia troy | 100 |
| HG | Copper | `COPPER` | 1995-09-01 | USD per libbra | 25,000 |
| ZS | Soybeans | `SOYBEAN` | 1985-09-20 | Centesimi USD per bushel | 50 |



- **Momentum:** [Moskowitz, Ooi e Pedersen, *Time Series Momentum*](https://www.aqr.com/Insights/Research/Journal-Article/Time-Series-Momentum). La regola basata sulle differenze in punti è un adattamento, non una replica del loro segnale sui rendimenti futures in eccesso.
- **EMA:** [Levine e Pedersen, *Which Trend Is Your Friend?*](https://www.aqr.com/Insights/Research/Journal-Article/Which-Trend-Is-Your-Friend), sui filtri basati sulle medie mobili. I periodi usati qui sono illustrativi.
- **Donchian:** [IG, *A Trader's Guide to Donchian Channels*](https://www.ig.com/en/trading-strategies/a-trader-s-guide-to-donchian-channels-200218). Questa versione usa le chiusure e intervalli propri per entrata e uscita.
- **Regressione:** [statsmodels, *RollingOLS*](https://www.statsmodels.org/stable/generated/statsmodels.regression.rolling.RollingOLS.html). La soglia di trading è specifica di questo backtest.
- **Kalman:** [statsmodels, *State Space Modeling: Local Linear Trends*](https://www.statsmodels.org/stable/examples/notebooks/generated/statespace_local_linear_trend.html). Prendere posizione sulla pendenza è un'applicazione separata del modello.
- **Directional change:** [Petrov, Golub e Olsen, *Instantaneous Volatility Seasonality of High-Frequency Markets in Directional-Change Intrinsic Time*](https://doi.org/10.3390/jrfm12020054). I loro eventi basati sui prezzi relativi non corrispondono a questa regola futures aggiustata per la volatilità.
