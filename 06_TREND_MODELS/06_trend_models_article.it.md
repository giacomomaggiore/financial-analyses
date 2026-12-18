# Sei modi per seguire un trend

Qualche settimana fa ho sostenuto che, in pratica, il trend following sembra semplice: andare long sugli asset che hanno fatto bene e short su quelli che hanno fatto male. Ma non esiste un'unica definizione di trend, e i risultati dipendono dal modello, dalle ipotesi e dai parametri.

Nei backtest precedenti ho provato una semplice strategia di trend following basata su medie mobili esponenziali e breakout di prezzo, liberamente ispirata a *Following the Trend: Diversified Managed Futures Trading* di Andreas Clenow. I risultati erano sensibili ai periodi di osservazione, alle stime dei costi e alla frequenza di ribilanciamento. Per fortuna il trend following non è così noioso: si può applicare la stessa intuizione con strumenti matematici molto diversi.

Questa volta testo sei segnali sugli stessi dieci mercati futures, prima come strategie autonome e poi come componente del 20% che sostituisce metà delle obbligazioni in un portafoglio 60/40. Un indice azionario dei mercati sviluppati al 100% è un secondo termine di confronto. La domanda non è solo se un segnale ottiene un buon rapporto di Sharpe da solo, ma anche che cosa aggiunge a un portafoglio.

Il [notebook](06_main.ipynb) utilizza 266 rendimenti mensili in USD, da febbraio 2002 a marzo 2024. Le azioni sono rappresentate dall'indice MSCI World USD net total return; le obbligazioni dall'indice FTSE WGBI Developed Markets USD-unhedged total return. Entrambi sono indici non direttamente investibili. I rendimenti trend sono simulati su un paniere di futures selezionato a posteriori, la cui liquidità non è stata verificata in modo indipendente. Le date di valutazione di azioni e futures differiscono in 13 rilevazioni, influenzando 25 intervalli di rendimento mensili. Per dati e limiti, rimando alla [scheda del progetto](06_readme.md).

---

I sei segnali esprimono la stessa intuizione, ma seguono regole diverse. Indichiamo con $P_t$ il prezzo di chiusura aggiustato con il metodo Panama e con $s_t\in\{-1,0,+1\}$ una posizione short, flat o long. I segnali si aggiornano nelle date di osservazione comuni; le posizioni obiettivo settimanali sono eseguite alla chiusura comune successiva. Il dimensionamento usa l'inverso della volatilità del P&L in USD per variazione di prezzo all'interno di ciascuna classe di attivi, e punta a contributi al rischio uguali tra le classi attive, tenendo conto delle covarianze e usando le ultime 63 variazioni nelle date comuni. L'obiettivo di rischio annuale è la volatilità azionaria dell'anno solare precedente, escluso il giorno della decisione. L'arrotondamento a contratti interi e i limiti, al momento della decisione, di 2 volte il NAV per mercato e 5 volte il NAV di esposizione lorda possono modificare le quote di rischio stimate, che possono a loro volta differire dal rischio realizzato. Valutazioni o esecuzioni successive possono superare questi limiti: il nozionale lordo delle singole strategie ha raggiunto picchi tra 5.22 e 5.30 volte il NAV.

Ogni simulazione autonoma parte da USD 10 milioni, riceve sul NAV interessi al tasso Fed funds e paga 5 punti base per lato sul nozionale negoziato, più uno 0.20% annuo di costo di roll sul nozionale lordo dei futures. Sono stime dei costi, non costi di esecuzione osservati; margini e spread di finanziamento non sono modellati. I portafogli 60/20/20 scalano i rendimenti delle strategie trend autonome, senza negoziare un insieme separato di contratti. La componente del 20% è un'allocazione di capitale, non un'allocazione del 20% del rischio. Al ribilanciamento, il nozionale lordo di mercato del portafoglio è circa $0.8+0.2G$, dove $G$ è il rapporto tra nozionale lordo dei futures e NAV della strategia autonoma. Il calcolo esclude il collaterale e non compensa le esposizioni sovrapposte; non è una misura del rischio. I portafogli diversificati sono riportati ai pesi iniziali a fine febbraio, maggio, agosto e novembre, senza costi aggiuntivi di ribilanciamento.

### Time-series momentum

Prendiamo posizione nella direzione della variazione netta di prezzo delle ultime 252 sedute. È una differenza di prezzo, non un rendimento percentuale calcolato su una serie futures aggiustata.

$$
s_t=\operatorname{sgn}(P_t-P_{t-252}).
$$

### Incrocio di EMA

Andiamo long quando la media mobile esponenziale veloce è sopra quella lenta e short quando è sotto. I periodi sono di 32 e 128 sedute. Entrambe le medie partono dalla prima chiusura, ma il segnale attende il completamento del periodo iniziale della media lenta.

$$
E_t^{(n)}=\alpha_nP_t+(1-\alpha_n)E_{t-1}^{(n)},\qquad
\alpha_n=\frac{2}{n+1},\qquad
s_t=\operatorname{sgn}(E_t^{(32)}-E_t^{(128)}).
$$

### Breakout di Donchian

La regola è semplice: si entra alla rottura del canale delle 100 sedute precedenti e si esce alla rottura del lato opposto del canale a 50 sedute. Nessuno dei due canali include la chiusura corrente. Si parte flat e le entrate hanno la precedenza, quindi il segnale può invertirsi direttamente.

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

### Regressione rolling

Adattiamo una retta alle ultime 126 chiusure e prendiamo posizione nella direzione della pendenza solo se il valore assoluto della statistica $t$ supera 2. Un periodo di osservazione più lungo reagisce generalmente più lentamente, mentre una soglia più alta filtra più segnali. La statistica è un filtro sulla forza del trend, non un test di significatività sui livelli di prezzo.

$$
P_{t-125+j}=a_t+b_tj+\varepsilon_j,\qquad j=0,\ldots,125.
$$

$$
T_t=\frac{\hat b_t}{\widehat{\operatorname{SE}}(\hat b_t)},\qquad
s_t=\operatorname{sgn}(T_t)\,\mathbf{1}\{|T_t|>2\}.
$$

### Filtro di Kalman

Stimiamo un livello $\ell_t$ e una pendenza $b_t$ variabili e non osservati direttamente. Il modello considera la chiusura un'osservazione del livello con rumore e prende posizione usando solo il segno della pendenza filtrata, senza guardare alle chiusure future.

$$
P_t=\ell_t+\epsilon_t,\qquad
\ell_t=\ell_{t-1}+b_{t-1}+\eta_t,\qquad b_t=b_{t-1}+\zeta_t.
$$

$$
s_t=\operatorname{sgn}\!\left(\mathbb{E}[b_t\mid P_1,\ldots,P_t]\right).
$$

*Curiosamente, se hai studiato ingegneria, informatica o previsioni macroeconomiche, probabilmente hai già incontrato un filtro di Kalman.*

### Directional change aggiustato per la volatilità

Rimaniamo nella direzione del trend finché il prezzo non inverte abbastanza rispetto alla chiusura più favorevole da quando è iniziata la direzione corrente. A differenza di Donchian, questo estremo non scade dopo un intervallo fisso. La soglia di inversione è pari al doppio della deviazione standard delle 63 **variazioni giornaliere in punti** precedenti, non dei rendimenti percentuali. A parità di altre condizioni, una volatilità misurata più alta richiede quindi un'inversione più ampia.

$$
\Delta P_u=P_u-P_{u-1},\qquad h_t=2\,\operatorname{SD}(\Delta P_{t-63},\ldots,\Delta P_{t-1}).
$$

Indicando con $H_{t-1}$ il massimo progressivo mentre siamo long e con $L_{t-1}$ il minimo progressivo mentre siamo short, la regola quando la posizione è attiva è:

$$
s_t=\begin{cases}
-1 & s_{t-1}=+1\ \text{and}\ H_{t-1}-P_t\ge h_t,\\
+1 & s_{t-1}=-1\ \text{and}\ P_t-L_{t-1}\ge h_t,\\
s_{t-1} & \text{otherwise}.
\end{cases}
$$

Il modello parte flat alla prima chiusura disponibile con una soglia positiva, entra dopo un movimento di almeno $h_t$ rispetto a quel punto di partenza e azzera il proprio estremo all'entrata o all'inversione. Sarebbe interessante variare i parametri di ciascun segnale e testare altri mercati, ma questa è un'altra storia.

---

## Strategie autonome

Per cominciare, ecco la crescita di USD 1 in ciascuna strategia autonoma. Pur partendo dalla stessa intuizione, i risultati sono piuttosto diversi: momentum è primo con un CAGR del 9.78%, Kalman ha reso lo 0.97% annualizzato e directional change è ultimo con −4.57%.

![Crescita di USD 1 nelle sei strategie trend autonome, nel portafoglio 100% azionario e nel 60/40](OUTPUT/images/standalone-growth.png)

Le performance si basano sui rendimenti mensili in USD; il peggior anno solare esclude gli anni incompleti e i drawdown sono rilevati mensilmente. Sharpe e Sortino usano i rendimenti Fed funds ritardati e allineati, mentre l'information ratio usa come benchmark il portafoglio 100% azionario.

| Segnale | Rendimento cumulato | Peggior anno | CAGR | Volatilità ann. | Drawdown max | Sharpe | Sortino | Information ratio | Calmar |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Momentum | 691.12% | −18.51% | 9.78% | 16.06% | −36.41% | 0.5663 | 0.9426 | 0.0785 | 0.2686 |
| EMA | 350.95% | −20.12% | 7.03% | 15.89% | −34.76% | 0.4091 | 0.6802 | −0.0331 | 0.2023 |
| Donchian | 431.78% | −9.14% | 7.83% | 16.80% | −26.35% | 0.4395 | 0.7455 | 0.0048 | 0.2971 |
| Regressione | 603.93% | −14.32% | 9.20% | 15.75% | −37.09% | 0.5398 | 0.8919 | 0.0536 | 0.2481 |
| Kalman | 23.82% | −25.80% | 0.97% | 14.48% | −63.25% | 0.0309 | 0.0464 | −0.3156 | 0.0153 |
| Directional change | −64.56% | −26.25% | −4.57% | 13.42% | −78.80% | −0.3972 | −0.5088 | −0.6046 | −0.0580 |

## Cosa cambia in un portafoglio 60/20/20?

Consideriamo ora sei versioni del 60/20/20, ciascuna con un diverso segnale trend.

![Crescita di USD 1 nei sei portafogli 60/20/20, nel portafoglio 100% azionario e nel 60/40](OUTPUT/images/portfolio-growth.png)

Valgono le stesse convenzioni sui rendimenti mensili in USD; l'information ratio non è disponibile per il benchmark azionario stesso.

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

Momentum, EMA, Donchian e regressione hanno avuto rapporti di Sharpe e Sortino più alti di entrambi i benchmark. Tutte e sei le componenti hanno avuto drawdown mensili meno profondi e peggiori anni solari meno negativi rispetto al 60/40, ma Kalman e directional change hanno ridotto il CAGR rispetto al 60/40.

E se invece sostituissimo quelle obbligazioni con liquidità? Un portafoglio di controllo con 60% azioni, 20% obbligazioni e 20% liquidità, ribilanciato trimestralmente, ha ottenuto un CAGR del 5.99%, uno Sharpe di 0.491 e un drawdown massimo mensile del −34.49%. Il portafoglio con momentum ha ottenuto rispettivamente 8.00%, 0.662 e −27.98%. Il suo vantaggio di Sharpe rispetto al portafoglio con liquidità è stato di 0.1718, con un $p$-value unilaterale corretto di 0.0716. La liquidità aiuta a distinguere l'effetto dell'aggiunta di trend da quello della semplice rimozione di obbligazioni, ma non è un confronto a parità di rischio e il miglioramento dello Sharpe non è conclusivo al livello familiare del 5%.

I miglioramenti di Sharpe osservati non sono conclusivi. Il [bootstrap appaiato](NOTES/paired_sharpe.md) ricampiona con reinserimento blocchi di sei mesi di rendimenti in eccesso allineati, usando gli stessi blocchi per tutte le strategie e i benchmark. Ciascuno dei 10,000 ricampionamenti ha la stessa lunghezza del campione originale. Gli intervalli sono individuali e bilaterali al 95%; i $p$-value unilaterali corretti coprono tutti i 18 confronti, compresi i 12 non mostrati. Momentum ha avuto il $p$-value corretto più basso tra i sei confronti mostrati (0.0940). Nessuno dei 18 ha portato a un rigetto al livello familiare del 5%.

| Segnale 60/20/20 vs. 60/40 | Differenza di Sharpe annualizzato | Intervallo individuale al 95% | $p$ unilaterale corretto |
|---|---:|---:|---:|
| Momentum | +0.1646 | [0.0203, 0.3317] | 0.0940 |
| EMA | +0.1260 | [−0.0252, 0.3054] | 0.2011 |
| Donchian | +0.1333 | [−0.0224, 0.3240] | 0.2011 |
| Regressione | +0.1535 | [−0.0009, 0.3313] | 0.1456 |
| Kalman | −0.0107 | [−0.1614, 0.1545] | 0.7895 |
| Directional change | −0.1220 | [−0.2684, 0.0406] | 0.9544 |

## Diversificazione

La ragione per sostituire una parte delle obbligazioni con il trend non deve necessariamente essere un rendimento assoluto più alto o una pretesa di alpha. Può essere la diversificazione. In questo campione, le sei strategie autonome hanno avuto correlazioni mensili di Pearson con le azioni tra circa −0.12 e −0.03. La matrice confronta il trend con le azioni e con il **portafoglio 60/40**, non con le sole obbligazioni.

![Correlazioni di Pearson dei rendimenti mensili in USD tra strategie trend autonome, azioni e 60/40](OUTPUT/images/monthly-correlation-matrix.png)

Correlazioni basse sull'intero campione non significano che la relazione sia stabile. Le correlazioni con le azioni sui 12 mesi precedenti si muovono sopra e sotto lo zero, e i segnali non si muovono sempre insieme. Gli eventi indicati danno contesto, non provano un rapporto di causa-effetto.

![Correlazioni sui 12 mesi precedenti tra i rendimenti delle strategie trend autonome e le azioni dei mercati sviluppati](OUTPUT/images/rolling-equity-correlation.png)

Un altro modo di guardare alla diversificazione è sottrarre il rendimento per anno solare del 60/40 da quello di ciascun 60/20/20. Prima della sottrazione, ciascun rendimento è calcolato componendo le proprie osservazioni mensili. Le barre mostrano le differenze in punti percentuali per i 21 anni completi dal 2003 al 2023, non la sovraperformance cumulata. Il divario può aumentare negli anni difficili, ma non tutti i segnali aiutano negli stessi anni. In particolare, Kalman e directional change hanno avuto rendimenti sull'intero campione inferiori al 60/40, nonostante alcune differenze annuali positive. Gli eventi indicati non spiegano le barre.

![Rendimenti annui 60/20/20 meno i rendimenti 60/40 dal 2003 al 2023, in punti percentuali](OUTPUT/images/annual-return-differences.png)

## Attività di trading e attribuzione dei rendimenti

Come si traducono questi segnali diversi in attività di trading? La tabella riporta le esecuzioni simulate delle strategie autonome. Una modifica della posizione in un mercato include un ridimensionamento; un'inversione conta come una modifica e come un'entrata nella nuova direzione, ma negozia entrambe le gambe ai fini del turnover, espresso in multipli annui del NAV. Il numero di contratti non è una misura di esposizione confrontabile tra mercati.

| Segnale | Entrate long | Entrate short | Modifiche delle posizioni per mercato | Turnover annuo / NAV | Mediana contratti long | Mediana contratti short |
|---|---:|---:|---:|---:|---:|---:|
| Momentum | 275 | 274 | 15,696 | 43.02 | 891 | 725 |
| EMA | 227 | 225 | 14,798 | 39.33 | 606 | 442 |
| Donchian | 246 | 207 | 10,164 | 39.82 | 511 | 339 |
| Regressione | 201 | 192 | 13,245 | 36.86 | 689 | 478 |
| Kalman | 1,234 | 1,232 | 13,683 | 134.10 | 278 | 234 |
| Directional change | 2,018 | 2,017 | 12,466 | 193.17 | 136 | 110 |

Kalman e directional change hanno avuto un turnover annuo rispettivamente di circa 134 e 193 volte il NAV, contro 37–43 per gli altri segnali. Hanno anche avuto i rendimenti autonomi più deboli. Questo non dimostra che il solo turnover abbia causato il divario: anche il P&L lordo delle posizioni long e short è variato, e i costi di trading sono modellati, non osservati.

I contributi long e short sono il P&L dei futures raggruppato in base alla posizione detenuta. La liquidità rappresenta gli interessi sull'intero NAV trend, non un'allocazione separata quando il segnale è flat. Tutti i contributi qui sotto sono espressi in percentuale del NAV di fine gennaio 2002, il punto di partenza dei rendimenti riportati, e la loro somma dà il rendimento cumulato netto prima degli arrotondamenti. Le ultime due colonne dividono per il rendimento netto con il suo segno, quindi non devono necessariamente sommare al 100% e possono superarlo o avere segno opposto.

| Segnale | Long | Short | Liquidità | Costo di trading | Costo di roll | Totale | Long / rendimento netto | Short / rendimento netto |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Momentum | 672.23% | 165.09% | 131.19% | −197.09% | −80.31% | 691.12% | 97.27% | 23.89% |
| EMA | 453.58% | −22.80% | 88.49% | −116.45% | −51.88% | 350.95% | 129.24% | −6.50% |
| Donchian | 397.62% | 105.29% | 93.27% | −119.82% | −44.58% | 431.78% | 92.09% | 24.39% |
| Regressione | 583.53% | 105.78% | 112.14% | −136.90% | −60.62% | 603.93% | 96.62% | 17.52% |
| Kalman | 317.42% | −103.87% | 43.96% | −207.31% | −26.39% | 23.82% | 1,332.75% | −436.11% |
| Directional change | 172.19% | −95.91% | 24.37% | −151.66% | −13.55% | −64.56% | −266.70% | 148.56% |

### Perché i segnali si comportano in modo diverso?

Ogni modello decide in modo diverso quando un movimento è abbastanza grande o persistente da aprire, chiudere o invertire una posizione. Momentum somma 252 variazioni in punti, quindi spesso una piccola inversione non basta a cambiarne la direzione. EMA assegna pesi diversi ai movimenti recenti e a quelli più vecchi; Donchian attende la rottura dei canali e può uscire dalla posizione; anche la regressione può restare flat quando il suo filtro sulla forza del trend non è soddisfatto. I segnali flat possono ridurre l'esposizione, anche se il ridimensionamento delle posizioni genera comunque turnover.

Kalman stima una pendenza variabile, ma questa versione prende posizione in base al suo segno senza una fascia neutrale: anche un piccolo cambiamento intorno allo zero può far passare una posizione da long a short o viceversa. Directional change si inverte dopo un arretramento dall'estremo progressivo pari al doppio della volatilità recente delle variazioni giornaliere in punti. L'aggiustamento per la volatilità rende la soglia più ampia quando i movimenti recenti sono più volatili, ma anche un normale ritracciamento può provocare un'inversione. Una reazione più rapida può cogliere prima un vero cambio di direzione, ma può anche comportare più operazioni e costi quando i prezzi oscillano avanti e indietro.

In questo caso, Kalman e directional change hanno avuto molte più entrate long e short e un turnover molto più alto delle altre regole. Pur avendo come obiettivo la stessa volatilità azionaria passata, le loro volatilità realizzate autonome sono state inferiori: 14.48% e 13.42%, contro il 16.06% di momentum. L'obiettivo è una stima, non una garanzia; posizioni, costi, limiti e movimenti di mercato successivi influenzano tutti i risultati realizzati. Questi risultati descrivono i parametri scelti, non le famiglie di modelli in generale.

### Perché potrebbe vincere una regola semplice?

Immaginiamo che ogni variazione giornaliera in punti abbia una componente di tendenza costante e una componente casuale:

$$
\Delta P_i=\mu+\varepsilon_i.
$$

Se le componenti casuali sono indipendenti, hanno media zero e deviazione standard $\sigma$, la tendenza attesa su $n$ giorni cresce come $n\mu$, mentre il rumore cresce come $\sqrt{n}\sigma$. Aggiungere osservazioni può quindi rendere più facile distinguere un trend persistente dal rumore. Ma se il trend cambia direzione, un periodo di osservazione più lungo può reagire troppo lentamente; un segnale più rapido è utile solo se i benefici della reazione superano i maggiori costi di trading.

In questo campione, momentum ha ottenuto un P&L sui futures più alto prima dei costi e ha negoziato meno rispetto alle versioni di Kalman e directional change. Eliminare il costo di trading per lato ipotizzato ha ridotto circa della metà i loro divari di CAGR rispetto a momentum, senza però cancellarli. Rallentare queste due regole ne ha migliorato i risultati, mentre accorciare il periodo di osservazione di momentum li ha peggiorati. Questo suggerisce che qui l'orizzonte di trading e i costi abbiano avuto un ruolo, non che una formula più semplice vincerà sempre. I dettagli sono nell'[analisi dei modelli](06_AUDIT_01.md).

## Conclusione

Dire "trend following" è un po' come andare al ristorante e ordinare "cibo": l'intuizione generale è chiara, ma le scelte che seguono contano. In questo backtest tutte e sei le componenti trend hanno attenuato i drawdown mensili rispetto al 60/40, ma solo quattro hanno aumentato il CAGR e i test di Sharpe non ne dimostrano la superiorità. La classifica descrive questi segnali, parametri, costi e mercati in questo campione, non ciò che un investitore otterrebbe necessariamente.

Il prossimo passo sarebbe verificare valutazioni sincronizzate, costi realistici e un campione non ancora utilizzato, prima di confrontare queste regole con ETF trend investibili. Dove le informazioni disponibili lo consentono, le posizioni detenute o regressioni sui rendimenti potrebbero suggerire a quali segnali assomiglia un ETF, senza identificarne le regole. Testare altri parametri, combinare i segnali o cambiarne le allocazioni sarebbe un altro esercizio.

## Appendice: mercati futures

Tutti e dieci i contratti hanno P&L per punto in USD. La data di inizio della serie è la prima osservazione nel file locale del fornitore, non la data di lancio del contratto. Tutte e dieci le serie terminano il 28 marzo 2024. Per provenienza e limiti, rimando al [manifesto delle fonti](../data/trend_following_futures/sources_manifest.json).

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

## Appendice: riferimenti sui segnali

- **Momentum:** [Moskowitz, Ooi e Pedersen, *Time Series Momentum*](https://www.aqr.com/Insights/Research/Journal-Article/Time-Series-Momentum). La regola basata sulle differenze in punti è un adattamento, non una replica del loro segnale sui rendimenti futures in eccesso.
- **EMA:** [Levine e Pedersen, *Which Trend Is Your Friend?*](https://www.aqr.com/Insights/Research/Journal-Article/Which-Trend-Is-Your-Friend), sui filtri basati sulle medie mobili. I periodi usati qui sono illustrativi.
- **Donchian:** [IG, *A Trader's Guide to Donchian Channels*](https://www.ig.com/en/trading-strategies/a-trader-s-guide-to-donchian-channels-200218). Questa versione usa le chiusure e intervalli propri per entrata e uscita.
- **Regressione:** [statsmodels, *RollingOLS*](https://www.statsmodels.org/stable/generated/statsmodels.regression.rolling.RollingOLS.html). La soglia di trading è specifica di questo backtest.
- **Kalman:** [statsmodels, *State Space Modeling: Local Linear Trends*](https://www.statsmodels.org/stable/examples/notebooks/generated/statespace_local_linear_trend.html). Prendere posizione sulla pendenza è un'applicazione separata del modello.
- **Directional change:** [Petrov, Golub e Olsen, *Instantaneous Volatility Seasonality of High-Frequency Markets in Directional-Change Intrinsic Time*](https://doi.org/10.3390/jrfm12020054). I loro eventi basati sui prezzi relativi non corrispondono a questa regola futures aggiustata per la volatilità.
