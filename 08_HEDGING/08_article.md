## <b>Premi, ombrelli e Blackscholes</b>

Mi è sempre piaciuta <b>l’idea alla base dell’hedging</b>: vendere una scommessa, incassare una somma e investirla in modo che, _quando se ne conosce e a prescindere dall’esito,_ il valore dell’investimento corrisponda esattamente all’importo da pagare allo scommettitore.

_Se vediamo l'hedging in questo modo..._ lo stesso concetto si può applicare a molteplici aspetti della vita, <b>ben oltre il mercato azionario</b>, le schedine o le assicurazioni: l'idea alla base resta di stimare gli estiti futuri e agire di conseguenza in modo da essere<"coperti" (hedged) in qualsiasi scenario possibile.

_Al contrario,_ possiamo vedere il "premio" pagato dallo scommettitore come il <b>costo della copertura</b> in cui... _in assenza di arbitraggio e mercati efficienti,_ al netto di un eventuale premio per il rischio, entrambe le parti hanno valore atteso nullo.

Secondo questo ragionamento e con tali assunzioni, qualsiasi forma di protezione, _parziale o totale che sia,_ può essere vista come hedging: il prezzo di un ombrello riflette il costo per il venditore di "costruire" la protezione seguendo la stessa logica per cui un'azienda accetta un costo oggi per coprire il rischio di cambio valuta di una vendita futura.

Tuttavia, insorgono _almeno_ due problemi:
- non viviamo in mercati pienamente efficienti e arbitrage-free
- per il venditore, stimare che cosa/quando/come fare per proteggersi è tutt'altro che semplice, a prescindere dal fatto che si tratti di scommesse, European call o prodotti assicurativi.

_Sui mercati finanziari,_ entrambi i problemi sono stati <s>quasi</s> risolti in modo elegante da <a href="https://www.nobelprize.org/prizes/economic-sciences/1997/summary/" target="_blank" rel="noopener noreferrer">Black e Scholes</a> che nel 1973, con il paper <a href="https://doi.org/10.1086/260062" target="_blank" rel="noopener noreferrer">"The Pricing of Options and Corporate Liabilities"</a> _(nonostante inizialmente rifuutato da numerose riviste)_, tagliarono la testa al toro proponendo un modello di pricing con assunzioni abbastanza rigide, irrealistiche che però <b>funziona sorprendentemente bene</b>

_<s>S</s>fortunatamente..._ la letteratura si è evoluta: <a href="https://doi.org/10.1093/rfs/6.2.327" target="_blank" rel="noopener noreferrer">Heston</a>, _ad esempio,_ propone un modello in cui la volatilità del sottostante non è costante e include componenti stocastiche e, _sebbene resti ancora incompleto e limitato,_ da questa formulazione nasce il confronto proposto.

_A parità di teoria matematica sottostante dunque,_ come si comportano e dove differiscono il <b>delta hedging teorico</b> di Heston, il <b>deep hedging</b> e una <b>strategia lineare basata sulle signature </b>di una European call, simulata sia su dati puramente sintetici che sui prezzi storici di SPY?


### <b>Covid crash</b>

Per capirlo, iniziamo con una breve storia.

Il 4 marzo 2020 un trader<b> emette una call </b> _(sintetica, ATM a 21 giorni)_ su <a href="https://www.ssga.com/us/en/individual/etfs/state-street-spdr-sp-500-etf-trust-spy" target="_blank" rel="noopener noreferrer">SPY</a> e incassa un premio di modello di 3,63 per ogni 100 del prezzo aggiustato iniziale. Il 2 aprile il prezzo aggiustato, normalizzato a 100 all'inizio, chiude a 80,97, la call scade senza valore e il trader non deve pagare nulla al compratore. _Ciò nonostante,_ incorre in una perdita rispetto al valore iniziale del sottostante: 2,051% con la signature, 5,409% con Heston e 6,304% con la rete.

![Contratto SPY dal 4 marzo al 2 aprile 2020: prezzo, posizioni e valore delle coperture](./OUTPUT/images/article-spy-march-2020-en.png)

Mentre il payoff pagato dipende solo dal prezzo finale, il risultato della copertura è infatti <b>path dependent</b> _i.e._ dipende dalle quote $h_t$ del sottostante per ogni trading day $t$.

Per la sfortunata <a href="https://en.wikipedia.org/wiki/Option_style" target="_blank" rel="noopener noreferrer">call europea</a>: inizialmente le tre strategie acquistano SPY prendendo a prestito liquidità ma, quando il prezzo scende ulteriormente, tali posizioni scendono di valore oltre il premio incassato, risultando in una <b>perdita</b> anche se la call finisce out of the money.

---

## <b>Mr. Steven L. Heston</b>


_Covid a parte,_ breve intro non troppo tecnica ma necessaria: tutto il confronto si basa sul <b>modello di Heston</b> per modellare il prezzo e la varianza di un azione come <b>processi stocastici</b>, dati $S_0$ prezzo iniziale, $\mu$ drift di lungo periodo, $v_t$ varianza, $\theta$ varianza attesa di lungo periodo e $\kappa$ "forza" con cui la varianza torna al suo livello atteso.

$$
\begin{aligned}
\frac{dS_t}{S_t} &= \mu\,dt + \sqrt{v_t}\,dW_t^S, \\
dv_t &= \kappa(\theta-v_t)\,dt + \xi\sqrt{v_t}\,dW_t^v, \\
dW_t^S\,dW_t^v &= \rho\,dt.
\end{aligned}
$$


![Percorsi Heston e stime della varianza](./OUTPUT/images/article-heston-paths.png)
<small><i>25 percorsi simulati. Varianza stimata sui 21 rendimenti precedenti $\neq$ varianza istantanea latente del modello </i></small>

Un'<b>opzione call europea</b> viene invece definita come il diritto _(ma non l'obbligo)_ di comprare a scadenza $T$ un sottostante _(in questo caso l'azione!)_ a un prezzo fissato $K$. _Di conseguenza,_ il payoff dell'opzione a scadenza è:

$$
H = \max(S_T-K, 0).
$$



Consideriamo ora il punto di vista di un soggetto che vende _(emette)_ una call, ossia riceve una somma in denaro <b>(premio)</b> dal compratore e si impegna, a scadenza $T$, a pagargli la differenza $S_T - K$ quando positiva.<br/>
Con la somma ricevuta, il venditore deve tuttavia coprirsi: ossia investire i soldi nel sottostante in modo da avere, _in valore atteso,_ i fondi necessari per pagare la differenza di prezzo.

_Again,_ la parte difficile resta stimare <b>quanto e quando comprare</b> per coprirsi, _i.e._ calcolare, _a ogni trading day $t$ tra l'emissione e la scadenza,_ il numero di quote _(shares/holdings)_ del sottostante affinché l'hedging error a scadenza $E_T$ sia nullo:

$$
E_T=p+\sum_{t=0}^{T-1}h_t(S_{t+1}-S_t)-\max(S_T-K,0),
\qquad e_T=\frac{E_T}{S_0}.
$$

Dove $p$ è il premio iniziale, $h_t$ è la posizione detenuta da $t$ a $t+1$ ed $e_T$ l'errore normalizzato, assumendo tasso e costi nulli.

_Entrando un minimo nei dettagli..._ ciascuna strategia è stata utilizzata per fare hedging di una call Europa, inizialmente <b>at-the-money</b> con scadenza 21 giorni, nei seguenti scenari:
- simulando in modo puramente sintetico i prezzi di un'azione tramite il modello di Heston
- applicando ai prezzi SPY dal 2020 in avanti le regole apprese su simulazioni calibrate fino al 2019.

Dettagli tecnici ed implementazione disponibili alla <a href="https://github.com/giacomomaggiore/financial-analyses/tree/main/08_HEDGING" target="_blank" rel="noopener noreferrer">repo Github del progetto</a>

## <b>Delta hedging</b>

Il delta hedging di Heston dal punto di vista teorico non fa altro che calcolare la <b>sensibilità del prezzo</b> della call rispetto a una variazione di prezzo del sottostante, _i.e._ $\Delta_t = \partial V_t / \partial S_t$ mantenendo costante la varianza stimata.

_Non avendo però una formula analitica,_ tale sensibilità si approssima bene con simulazioni Monte Carlo:


$$
\widehat\Delta_t = \frac{1}{M}\sum_{j=1}^{M}
\mathbf{1}_{\{S_T^{(j)}>K\}}\frac{S_T^{(j)}}{S_t}.
$$

Dove $S_T^{(j)}$ è il prezzo a scadenza nella simulazione $j$.

Si noti tuttavia che assumere volatilità stocastica <b>non garantisce un hedging perfetto</b>: _al contrario di Black-Scholes,_ infatti, azioni e liquidità non sono sufficienti a eliminare del tutto il rischio.

_Si noti inoltre_ che esistono numerose formule, anche semi-analitiche, per stimare $\widehat\Delta_t$. Partendo <b>funzione caratteristica</b> del log-prezzo per esempio, si può _"facilmente"_ ricavare il prezzo della call e la sua sensibilità come:

$$
C=S_t e^{-q\tau}P_1-Ke^{-r\tau}P_2,\qquad \Delta=e^{-q(T-t)}P_1.
$$

in cui $P_1 = \mathbb{P}[S_T > K]$, $P_2 = \mathbb{Q}[S_T > K]$ _(risk neutral)_ si calcolano tramite <b>integrali numerici</b>. 

_Nel nostro caso,_ avendo $r = q = 0$, la formula si semplifica in $C = S_t P_1 - KP_2$ e $\Delta = P_1$ ma, per l'analisi sottostante, preferiamo comunque un approccio Montecarlo _(nonostante l'errore di campionamento e di discretizzazione!)_.

## <b>Deep Hedging</b>

La strategia basata su deep hedging complica leggermente le cose: il modello è infatti "trainato" su prezzi sintetici calibrati su dati storici in modo da ritornare, _per ogni trading day,_ il numero di shares.

$h_n=f_\theta(n/21,S_n/S_0-1,\widehat v_n/0{,}04)$

Una "piccola" <a href="https://github.com/karpathy/nn-zero-to-hero" target="_blank" rel="noopener noreferrer">rete neurale feed-forward</a> impara infatti <b>relazioni non lineari</b> e state-dependent tramite due layer nascosti di $K$ neuroni e un'uscita scalare: il primo layer ha $4K$ parametri, il secondo $K^2+K$ e l'output $K+1$.

A ogni training step, tramite l'<a href="https://arxiv.org/abs/1412.6980" target="_blank" rel="noopener noreferrer">Adam optimizer</a>, la rete produce una posizione per ogni giorno $t$ usando le informazioni disponibili fino a $t$, calcola l'hedging error a $T$ e aggiorna i $K^2+6K+1$ parametri in base al learning rate.

_(Per SPY: $K = 16$ neuroni $\implies$ 353 parametri e checkpoint selezionato a 4.950 step; per Tesla: $K = 32$ $\implies$ 1.217 parametri e checkpoint a 3.680 step. Il training prevede 5.000 step per candidato e learning rate $0{,}003$.)_

## <b>Regressionen lineare sulla Signature Transform</b>

_Finally,_ l'idea alla base della <a href="https://arxiv.org/abs/2508.02759" target="_blank" rel="noopener noreferrer">signature transform</a> è, _dato un processo,_ catturare le <b>interazioni tra gli stati del processo</b> tramite integrali concatenati.

$$
\operatorname{Sig}(X)_{0,t}
= \left(1,\; \int_0^t dX_{u_1},\;
\int_{0<u_1<u_2<t} dX_{u_1}\otimes dX_{u_2},\;\ldots\right).
$$

Dove $X$ rappresenta il percorso osservato e $\otimes$ il <a href="https://it.wikipedia.org/wiki/Prodotto_tensoriale"prodotto tensoriale.</a>

La matematica e i teoremi alla non sono così complessi ma, _per lo scopo del progetto,_ l'intuizione secondo cui la signature tiene conto del prezzo corrente e di <b>come</b> si è arrivati al prezzo corrente è sufficiente: per ogni trading day, il modello calcola le holdings tramite <b>regressione</b>, come combinazione lineare della varianza corrente e delle componenti della signature del percorso osservato fino a $t$ di tempo, prezzo normalizzato e varianza stimata.

La regressione è dunque fittata su un training set di percorsi simulati; un validation set separato seleziona la profondità della signature e la <b>penalizzazione ridge.</b>

## <b>Welcome to Montecarlo!</b>

In un primo test sintetico con i prezzi simulati tramite Heston, la rete neurale selezionata ottiene un RMSE inferiore rispetto a delta hedging e signature.

| Strategia | RMSE / prezzo iniziale | Errore assoluto mediano / prezzo iniziale |
|---|---:|---:|
| Heston delta | 0,927% | 0,533% |
| Deep hedging | 0,817% | 0,384% |
| Signature lineare | 1,102% | 0,603% |


_Non sorprendentemente,_ la performance della rete dipende fortemente dal <b>numero di iterazioni</b> della rete: considerando scala logaritmica, si nota infatti come la rete faccia un un primo progresso dopo circa 150–200 step e successivamente migliori più lentamente e con oscillazioni, _senza poer identificare una legge lineare o logaritmica,_ sia in fase di training che validazione.


![MSE della rete neurale durante il training](./OUTPUT/images/article-neural-learning.png)

Considerando invece la <b>sensibilità </b>dei vari modelli rispetto alla varianza del sottostante, si nota come la "distanza" in performance tra le strategie cambi molto in base al regime.

_In particolare,_ l'errore della <b>signature aumenta</b> rapidamente all'aumentare della varianza di lungo periodo del sottostante, anche per via di pochi estremi che producono errori grandi. _In questo caso,_ le strategie non vengono riaddestrate e gli "stress test" sulla varianza verificano la loro capacità di <b>extrapolare</b> oltre il regime di training. A varianza annualizzata di lungo periodo pari a 1, _ad esempio,_ i 5 percorsi peggiori contribuiscono per l'86% alla somma degli errori quadratici: _escludendoli,_ l'RMSE scende dal 47% al 17%.

L'idea è che la signature, _essendo "addestrata" su un regime di varianza stimato dai dati storici,_ utilizza caratteristiche di secondo grado che, _in scenari "esplosivi",_ possono portare a <b>posizioni estreme</b> nonostante la presenza di Ridge a regolarizzare e penalizzare i coefficienti della regressione.

![Sensibilità dell'errore alla varianza di lungo periodo](./OUTPUT/images/article-variance-sensitivity.png)

---

## <b>80 call e un cigno nero</b>

Considerando invece i prezzi storici di SPY e 80 contratti, la signature riporta il RMSE minore e la rete neurale l'errore assoluto mediano più basso.

| Strategia | RMSE / prezzo iniziale | Errore assoluto mediano / prezzo iniziale |
|---|---:|---:|
| Heston delta | 1,180% | 0,464% |
| Deep hedging | 1,233% | 0,310% |
| Signature lineare | 1,053% | 0,600% |

La storia di <a href="https://www.theguardian.com/business/2020/mar/09/global-stock-markets-post-biggest-falls-since-2008-financial-crisis" target="_blank" rel="noopener noreferrer">marzo 2020 </a> incide tuttavia notevolmente sul confronto: _escludendolo,_ il RMSE sui 79 contratti rimanenti diventa circa 1,020% per Heston, 1,018% per la rete e 1,034% per la signature, riportando la rete a performare meglio rispetto alle tre.

Le strategie differiscono anche nei volumi in cui tradano a mercato: il <b>turnover medio</b> _($\approx$ controvalore totale scambiato normalizzato per $S_0$)_ varia molto per strategia _(Heston: 1,97, rete: 1,76, signature: 1,00)_. In presenza di costi di transazione _(o altri "attriti" dei mercati)_ potrebbe influenzare anche l'hedging error e di conseguenza modificare le performance relative.

La signature in particolare ribilancia ogni giorno come tutte le altre strategie, ma scambia <b>meno controvalore</b>: _da un lato,_ questo riduce i potenziali costi di transazione, _dall'altro_ comporta un approccio meno reattivo e più "conservativo": nel gruppo SPY con maggiore varianza iniziale ad esempio, la signature ha il miglior RMSE (1,377%), ma il <b>peggior errore assoluto mediano</b> (0,935%).

![Prezzo normalizzato e posizioni giornaliere nel primo contratto storico sintetico su SPY](./OUTPUT/images/article-spy-first-contract-holdings.png)


## <b>Elon contro tutti</b>

Considerando infatti un sottostante più volatile (pick one: <a href="https://www.tesla.com/" target="_blank" rel="noopener noreferrer">TESLA</a>), ricalibrando sia la rete che la regressione, <b>l'hedging error peggiora per tutte le strategie</b>.


| Strategia (80 contratti Tesla) | RMSE / prezzo iniziale | Errore assoluto mediano / prezzo iniziale |
|---|---:|---:|
| Heston | 2,316% | 1,346% |
| Rete Tesla | 2,419% | 1,223% |
| Signature Tesla | 3,371% | 2,376% |
| Rete SPY trasferita | 3,749% | 1,735% |

_Non sorprendentemente,_ riaddestrare la rete cambia il confronto: il modello SPY trasferito direttamente su Tesla è ultimo per RMSE, ma ri-eseguendo il training la rete Tesla supera la signature per tutti i cluster di varianza e si avvicina a Heston.

Il beneficio proviene principalmente dal fatto che riaddestrare la rete riduce alcuni errori molto grandi _(eventi di coda)_ che restano comunque "gestiti" meglio da Heston _(RMSE 10 punti base più ridotto)._ Rispetto al confronto su SPY, su Tesla il confronto tra rete e signature è più netto: se per SPY la signature aveva miglior RMSE soprattutto grazie ad alcuni episodi estremi, nel secondo caso la rete presenta sia RMSE sia errore assoluto mediano migliori.

![RMSE dei contratti SPY e Tesla per gruppo di varianza iniziale](./OUTPUT/images/historical_variance_groups.png)

![Errore assoluto mediano dei contratti SPY e Tesla per gruppo di varianza iniziale](./OUTPUT/images/historical_variance_median_absolute_error.png)


---

## <b>All models are wrong but some are useful</b>

Partendo da un ombrello e delle schedine, attraversando il Covid e tirando in ballo <a href="https://x.com/elonmusk" target="_blank" rel="noopener noreferrer">Musk... </a>ancora non possiamo trarre conclusioni _(e perché dovremmo?)_

L'idea alla base è quella di presentare tre strategie diverse, con parametri e assunzioni diversi piuttosto che decretare una <b>Pareto-superiority</b>: modelli diversi performano diversamente in base al regime di mercato e mostrano comportamenti diversi in risposta a movimenti estremi del sottostante. 

Ciascuna delle strategie potrebbe essere infatti ulteriormente raffinata, soprattutto nel caso della rete e della signature, in modo da modellizzare <b>loss function più affini alla realtà</b> _(i.e. considerando errore mediano, ottimizzando per il VaR o introducendo un costo di turnover nel modello)_, allargando il training data set e soprattutto rendendolo più granulare: _per chiari limiti nei dati infatti,_ nessun modello considera i movimenti intraday del sottostante, risultando in una oversimplificazione irrealistica.

Resta comunque che:

- lo studio è <b>interessante quanto inutile</b> _(ma questo vale per la maggior parte della ricerca!)_ e ho qualche dubbio sul fatto che <b>over-complicare</b> i modelli possa portare a risultati più "realistici" e funzionali
- non ho idea di come venga fatto hedging in un vero trading desk
- sicuramente mi sarà sfuggito qualcosa, _in quanto né matematico, né quant, né ML expert._

Cheers!

![RMSE dei contratti SPY e Tesla per gruppo di varianza iniziale](./OUTPUT/images/ombrello-wall-street.png)


---
<br>



<b>Some <s>not so</s> technical resources and references</b>:

- <a href="https://github.com/giacomomaggiore/financial-analyses/tree/main/08_HEDGING" target="_blank" rel="noopener noreferrer">Project notebook and methodology on GitHub</a>
- <a href="https://giacomomaggiore.com/notes/19-machine-learning-finance-insurance" target="_blank" rel="noopener noreferrer">Notes on machine learning, neural networks and deep hedging</a>
- <a href="https://giacomomaggiore.com/notes/21-seminar-computational-finance" target="_blank" rel="noopener noreferrer">Notes on the signature transform in computational finance</a>
- <a href="https://doi.org/10.1093/rfs/6.2.327" target="_blank" rel="noopener noreferrer">Heston (1993): option pricing with stochastic volatility</a>
- <a href="https://arxiv.org/abs/1802.03042" target="_blank" rel="noopener noreferrer">Bühler et al.: Deep Hedging</a> - neural hedging with market frictions.
- <a href="https://arxiv.org/abs/2004.08891" target="_blank" rel="noopener noreferrer">Ruf and Wang: Hedging with Linear Regressions and Neural Networks</a> - comparing neural and simpler hedging rules.
- <a href="https://arxiv.org/abs/2508.02759" target="_blank" rel="noopener noreferrer">Abi Jaber and Gérard: Hedging with memory</a> - signatures for path-dependent hedging.

