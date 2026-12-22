Mi ha sempre affascinato l’idea alla base dell’hedging: vendere una scommessa, incassare una somma e investirla in modo che, quando se ne conosce l’esito, il valore dell’investimento corrisponda esattamente all’importo da pagare allo scommettitore.

Se vediamo l'hedging in questo modo... lo stesso concetto si può applicare a molteplici aspetti della vita, ben oltre il mercato azionario, le schedine o le assicurazioni: l'idea alla base resta quella di compiere una scelta, stimare gli estiti futuri e agire di conseguenza in modo da essere "coperti" (hedged) in qualsiasi scenario possibile.

_Al contrario,_ possiamo vedere il "premio" pagato dallo scommettitore come il costo di tale strategia di copertura e... in un mercato efficiente, al netto di un eventuale premio per il rischio, entrambe le parti hanno valore atteso nullo.

Secondo questo ragionamento e con tali assunzioni, qualsiasi forma di protezione, parziale o totale che sia, può essere vista come hedging: il prezzo di un ombrello riflette il costo per il venditore di "costruire" l'oggetto.

Tuttavia, insorgono almeno due problemi:

- non viviamo in mercati pienamente efficienti
- per il venditore, stimare che cosa fare, con che modalità e con che tempismo è tutt'altro che semplice, a prescindere dal fatto che si parli di scommesse, European call o prodotti assicurativi.

Sui mercati finanziari, entrambi i problemi sono stati risolti in modo elegante da Black e Scholes che nel 1973, con il paper "The Pricing of Options and Corporate Liabilities" _(inizialmente poco di successo)_, tagliarono la testa al toro proponendo un modello con assunzioni abbastanza rigide e irrealistiche.

Fortunatamente... la letteratura si è evoluta: Heston, ad esempio, propone un modello in cui la volatilità delle azioni non è costante ma include delle componenti stocastiche e, da questo cambiamento radicale, nasce il confronto proposto in seguito.

A parità di modello matematico sottostante, come si comportano e dove differiscono il delta hedging teorico di Heston, il deep hedging e una strategia lineare basata sulle signature di una European call, simulata sia su dati puramente sintetici che sui prezzi storici di SPY?

---

Breve intro non troppo tecnica ma necessaria: Heston modella congiuntamente il prezzo di un'azione e la sua varianza come processi stocastici, dati $S_0$ prezzo iniziale, $\mu$ drift di lungo periodo, $v_t$ varianza, $\theta$ varianza attesa di lungo periodo e $\kappa$ "forza" con cui la varianza torna al suo livello atteso.

$$
\begin{aligned}
\frac{dS_t}{S_t} &= \mu\,dt + \sqrt{v_t}\,dW_t^S, \\
dv_t &= \kappa(\theta-v_t)\,dt + \xi\sqrt{v_t}\,dW_t^v, \\
dW_t^S\,dW_t^v &= \rho\,dt.
\end{aligned}
$$

Dove $\xi$ controlla la variabilità della varianza e $\rho$ la correlazione tra gli shock dei due processi.

![Percorsi Heston e stime della varianza](./OUTPUT/images/article-heston-paths.png)

**I pannelli mostrano 25 percorsi simulati: lo stesso colore collega il prezzo alla rispettiva stima di varianza. La varianza a destra è stimata sui 21 rendimenti precedenti, inclusi quelli prima dell'inizio del contratto; è quindi un'approssimazione rumorosa, non la varianza istantanea latente del modello.**

Una call europea viene invece definita come il diritto (ma non l'obbligo) di comprare a scadenza $T$ un sottostante (in questo caso l'azione!) a un prezzo fissato $K$. _Di conseguenza,_ il payoff dell'opzione a scadenza è:

$$
H = \max(S_T-K, 0).
$$

Consideriamo ora il punto di vista di un soggetto che vende _(emette)_ una call, ossia riceve una somma in denaro (premio) dal compratore e si impegna, a scadenza $T$, a pagargli la differenza $S_T - K$ quando positiva.
Con la somma ricevuta, il venditore deve tuttavia coprirsi: ossia investire i soldi nel sottostante in modo da avere, in valore atteso, i fondi necessari per pagare la differenza di prezzo.

_Di conseguenza,_ la domanda iniziale si traduce in un problema ben più complesso: come fa il venditore a stimare quanto e quando investire per coprirsi?

Nonostante esistano molteplici approcci... il paragone si limita a:
- **delta hedging seguendo il modello di Heston, in cui le shares da acquistare o vendere sono stimate ogni giorno $t$ tramite simulazioni Monte Carlo**
- **deep hedging, in cui le shares vengono determinate da una rete neurale allenata su percorsi sintetici generati da un modello calibrato sui prezzi storici**
- regressione lineare sulla signature transform, in cui le shares da comprare non sono altro che il risultato di un problema di minimizzazione dell'errore _(hedging error)_ a scadenza.

_Entrando un minimo nei dettagli..._ ciascuna strategia è stata paragonata in due scenari diversi:
- simulando in modo puramente sintetico i prezzi dell'azione tramite il modello di Heston
- **applicando ai prezzi SPY dal 2020 in avanti le regole apprese su simulazioni calibrate fino al 2019 e il delta del modello Heston calibrato sullo stesso periodo.**

**In tutti i casi, l'hedging error è il premio iniziale più i guadagni o le perdite derivanti dalle posizioni sul sottostante, meno il payoff della call a scadenza.**

## <b>Subtitle: breve spiegazione del delta hedging teorico</b>

Per il delta hedging di Heston, la strategia è tutto sommato simile: date $M$ simulazioni, le shares delle azioni si approssimano facilmente con la seguente

$$
\widehat\Delta_t = \frac{1}{M}\sum_{j=1}^{M}
\mathbf{1}_{\{S_T^{(j)}>K\}}\frac{S_T^{(j)}}{S_t}.
$$

Qui $S_T^{(j)}$ è il prezzo a scadenza nella simulazione $j$; la formula usa un tasso privo di rischio pari a zero.

Si noti tuttavia che assumere volatilità stocastica non garantisce un hedging perfetto: al contrario di Black-Scholes, infatti, azioni e liquidità non sono sufficienti a eliminare del tutto il rischio.

## <b>Subtitle: breve spiegazione della rete neurale</b>

_Well,_... per la rete neurale, le cose si complicano ovviamente.


**$h_n=f_\theta(t_n,S_n/S_0,\widehat v_n)$**

Una piccola rete neurale feed-forward impara infatti relazioni non lineari e state-dependent tramite 3 layer: uno di input (3 input x 16 neuroni + 16 biases = 64 parametri), uno intermedio non lineare (16 x 16 + 16 parametri) e uno di output (16 x 1 + 1 = 17 parametri); di conseguenza la rete aggiorna 353 a ogni training step.

**La rete usa gli stessi premi iniziali della signature e minimizza il MSE dell'errore normalizzato a scadenza; l'RMSE riportato nei risultati è la sua radice quadrata.**

**A ogni training step, tramite l'Adam optimizer, la rete produce una posizione per ogni giorno $t$ usando le informazioni disponibili fino a $t$, calcola l'hedging error a $T$ e aggiorna i pesi.**


## <b>Subtitle: breve spiegazione della signature</b>

Prima di parlare di hedging e opzioni in questo caso... occorre definire la signature transform, la cui idea alla base è, dato un processo, catturare le interazioni di  tra gli stati del processo tramite degli integrali concatenati.

$$
\operatorname{Sig}(X)_{0,t}
= \left(1,\; \int_0^t dX_{u_1},\;
\int_{0<u_1<u_2<t} dX_{u_1}\otimes dX_{u_2},\;\ldots\right).
$$

Qui $X$ rappresenta il percorso osservato e $\otimes$ il prodotto tensoriale.

La matematica e i teoremi alla non sono così complessi ma, per lo scopo del progetto, l'intuizione è sufficiente: data la signature per ogni trading day, il modello calcola le holdings come una combinazione lineare dei valori precedenti $S_t$ tramite regressione lineare e minimizzando l'hedging error a $T$.

**La regressione è fittata su un training set di percorsi simulati; un validation set separato seleziona la profondità della signature e la penalizzazione ridge.**

## <b>Risultati su sintetico</b>

**Nel test sintetico riportato, la rete neurale selezionata ottiene un RMSE inferiore rispetto a delta hedging e signature. Questo risultato riguarda i percorsi e le impostazioni del modello considerati, non dimostra una superiorità generale.**

**Il grafico seguente mostra come cambia il MSE durante l'addestramento. Gli assi sono logaritmici: questa scelta di visualizzazione non dimostra che l'errore decada secondo una legge logaritmica.**

![MSE della rete neurale durante il training](./OUTPUT/images/article-neural-learning.png)

**Le curve mostrano il MSE della rete su training e validation, non sul test finale; le linee orizzontali rappresentano invece la signature selezionata, fittata una volta per ciascun candidato. La linea verticale indica lo step selezionato sulla validation: il grafico non garantisce che l'ottimizzazione sia convergente.**

| **Strategia** | **RMSE / prezzo iniziale** | **Errore assoluto mediano / prezzo iniziale** |
|---|---:|---:|
| **Heston delta** | **0,9271%** | **0,5339%** |
| **Deep hedging** | **0,8170%** | **0,3840%** |
| **Signature lineare** | **1,1022%** | **0,6025%** |

**Su 256 contratti sintetici di 21 sessioni, la rete ha il RMSE e l'errore assoluto mediano più bassi dei tre. Il delta di prezzo non è ottimizzato per minimizzare direttamente l'errore terminale, quindi una regola addestrata su tale obiettivo può ottenere un risultato migliore senza eliminare tutto il rischio.**

**La sensibilità alla varianza mostra invece che la distanza tra le strategie può cambiare molto al variare dello scenario.**

![Sensibilità dell'errore alla varianza di lungo periodo](./OUTPUT/images/article-variance-sensitivity.png)

**L'asse orizzontale indica la varianza annualizzata di lungo periodo del modello, non quella realizzata da ogni percorso; sull'asse verticale c'è il RMSE normalizzato. Con varianza pari a 1, il RMSE è circa 46,9% per la signature, 5,6% per la rete e 4,0% per il delta. Le regole apprese restano congelate mentre variano simulazione, premio e delta: agli estremi il grafico è uno stress test fuori dal regime di training, non una valutazione di strategie riaddestrate.**

**Nel replay storico SPY, la signature ha il RMSE più basso dei tre. Poiché il RMSE pesa molto gli errori più grandi, questo risultato può riflettere la gestione di pochi episodi estremi e non dimostra che la regressione sia generalmente migliore.**

| **Strategia** | **RMSE / prezzo iniziale** | **Errore assoluto mediano / prezzo iniziale** |
|---|---:|---:|
| **Heston delta** | **1,1804%** | **0,4638%** |
| **Deep hedging** | **1,2328%** | **0,3096%** |
| **Signature lineare** | **1,0533%** | **0,5996%** |

**Sugli 80 contratti SPY, la signature ha il RMSE più basso, mentre la rete ha l'errore assoluto mediano più basso: errore tipico e sensibilità agli estremi raccontano aspetti diversi. Il replay usa prezzi aggiustati e premi di modello, senza costi di transazione: non rappresenta il P&L di opzioni effettivamente negoziate.**

**Le strategie negoziano il sottostante con turnover diversi.**

**Il turnover medio normalizzato è circa 1,97 per Heston, 1,76 per la rete e 1,00 per la signature: in questo campione, quest'ultima modifica complessivamente meno il valore delle posizioni. La misura include l'ingresso iniziale ma esclude la liquidazione finale; non è una stima dei costi e non implica che la signature reagisca sempre più lentamente.**

**Resta interessante osservare cosa accade su un sottostante più volatile: nel replay Tesla la rete resta quella addestrata su SPY e il pricing resta SPY-based, mentre la signature viene fittata separatamente su simulazioni calibrate su Tesla. Il confronto non riguarda quindi strategie adattate allo stesso modo al nuovo sottostante.**

