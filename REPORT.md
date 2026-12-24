# REPORT: anti-slop

Versione pubblicata: **0.3.3**, 2026-12-24. Le prime tre sezioni riguardano la 0.3.3, la 0.3.2 e la 0.3.1. Tutto il resto è il report della **0.3.0**, scritto prima della pubblicazione: "tu" e "l'utente" sono il proprietario del progetto. Le cartelle `evals/` e `reports/` citate non sono nel repository, di proposito: contengono anche il set sigillato.

## La 0.3.3: cosa cambia

Cambia la banca delle tecniche: regole per l'harness, cioè il programma che dà a un agente AI strumenti, prompt e comandi. **Le valutazioni con i modelli non sono state ripetute.** I numeri nelle tecniche sono valori di partenza, non misurati su un harness costruito.

| | 0.3.2 | 0.3.3 |
|---|---|---|
| Voci della banca | 155 | 164 |
| Termini | 262 | 271 |
| Voci in `_base` | 11 | 20 |
| Test | 242 | 251 |

- **9 voci nuove in `_base`:** server killed before the check, silent tool failure, hallucinated tools, task facts over environment, images without filenames, commands without a timeout, edits without a diff, tool argument aliases, bloated system prompt. Nomi in italiano e inglese.
- **Divieti che sono richieste:** "mai uccidere il server prima del check" o "niente comandi senza timeout" propongono la regola, come già per il proxy delle credenziali.
- **Corrispondenza esatta:** "timeout", "diff" o "immagini" da soli non bastano, altrimenti le voci comparirebbero in siti, editor e cruscotti.
- **Server e timeout insieme:** il timeout chiude tutto il gruppo di processi del comando; un server avviato dall'agente vive in una sessione separata e resta attivo.
- **Fatti del task:** valgono per date, percorsi, nomi e numeri. Non allentano permessi o limiti di sicurezza.
- **Limiti:** al massimo cinque tecniche. Chi chiede tutte le regole ne riceve cinque; le altre restano come requisiti.

## La 0.3.2: cosa cambia

Cambiano la banca delle tecniche e il modo in cui alcune voci vengono scelte. **Le valutazioni con i modelli non sono state ripetute.** I numeri nelle tecniche sono valori di partenza, non misurati su una scena o un agente costruiti.

| | 0.3.1 | 0.3.2 |
|---|---|---|
| Voci della banca | 142 | 155 |
| Termini | 248 | 262 |
| Voci in `rendering` | 27 | 33 |
| Voci in `_base` | 4 | 11 |
| Test | 226 | 242 |

- **6 voci nuove in `rendering`** (palla di neve): beveled edges, glass dome, emissive windows, falling snow, depth of field, bloom.
- **7 voci nuove in `_base`** (agente fuori, strumenti in una sandbox): split brain and hands, ephemeral sandbox, credential proxy, persistent agent state, sandbox workspace files, sandbox cost, sandbox blast radius. Stanno in `_base` perché così valgono per ogni cartella: il contratto di `local-inference` chiede tok/s e quantizzazione, che un agente su API non ha.
- **5 voci aggiornate:** procedural buildings (un termine in più e i nomi della modellazione procedurale), more pbr, softer shadows, effects pop (nomi in più), cinematic finish (il bloom ora è facoltativo).
- **Corrispondenza esatta** per le 7 voci sugli agenti: con quella approssimativa comparivano in siti di agenti immobiliari, hosting e yoga.
- **Divieti che sono richieste:** "credenziali mai nella sandbox" ora porta al proxy delle credenziali, non fa più scartare le altre tecniche che nominano la sandbox e, se le tecniche sono troppe, non è il primo a restare fuori.
- **"particelle"** non viene più cancellata dalla richiesta nel fallback, e "niente particelle" non propone più una tecnica sulle particelle.
- **Questione aperta:** lo stato persistente di una sandbox non è risolto. File non salvati, pacchetti installati e processi si perdono, e la voce chiede di dichiararlo.
- **Limiti:** nove effetti chiesti, cinque tecniche al massimo. Un gioco 3D resta in `game` e non riceve le voci di `rendering`, profondità di campo compresa.

## La 0.3.1: cosa cambia

Cambiano banca delle tecniche, instradamento delle scene 3D e pacchetto. **Le valutazioni con i modelli non sono state ripetute:** i numeri più sotto valgono per le versioni indicate, non per la 0.3.1.

| | 0.3.0 | 0.3.1 |
|---|---|---|
| Voci della banca | 127 | 142 |
| Termini | 228 | 248 |
| Voci in `rendering` | 12 | 27 |
| Test | 211 | 226 |

- **15 voci nuove in `rendering`:** procedural trees, cherry blossoms, procedural buildings, ambient occlusion, glowing lanterns, translucency, realistic water, water caustics, koi fish, god rays, falling petals, cinematic finish, color grading, vignette, cinematic grain. Nomi in italiano e inglese.
- **4 voci aggiornate:** instancing (`reduce draw calls`), texture PBR procedurali (`more pbr`), penombra (`softer shadows`), nebbia volumetrica (`realistic graphics`, cartella `game`: ora ha un numero).
- **Ogni termine aggiunto** ha bersaglio, meccanismo, numero, divieto e prova osservabile, controllati da un test. I numeri sono valori di partenza, non misurati su una scena costruita.
- **Instradamento:** prima una richiesta come "scena Three.js con ciliegi e caustiche" finiva nel contratto universale, senza tecniche adatte. Ora usa `rendering`. Un sito con una sezione 3D resta `web` e non riceve queste voci.
- **Divieti:** se l'utente scrive "niente petali", la voce sui petali non viene più proposta come risposta. Vale per le voci nuove; quelle vecchie si comportano come prima.
- **Windows:** `SKILL.md` dice di nuovo di usare `py -3 -X utf8`, indicazione presente nella 0.1.0 e persa nella 0.3.0. Non provato su Windows.
- **Limite:** una richiesta riceve al massimo cinque tecniche. Chi nomina nove effetti ne ottiene cinque; gli altri restano come requisiti.

## In breve (0.3.0)

1. **La skill ora chiede invece di riempire la pagina di TODO.** Fa fino a cinque domande precise, si ferma, poi scrive `prompt.md`, lo controlla con uno script e lo passa a un agente nuovo che costruisce. In tutte e tre le prove finali con Sonnet ha chiesto, aspettato, controllato e consegnato nell'ordine giusto; `prompt.md` non è cambiato dopo il controllo.
2. **Stato tecnico:** 211 test su 211, `claude plugin validate .` passa. La revisione indipendente non ha trovato problemi critici, ma quattro importanti: tre corretti negli script, il quarto in parte (vedi "Ultime correzioni").
3. **Ricontrollo della 0.3.0 con Sonnet sulle 12 richieste dev:** 35 run su 36, 218 controlli su 219. La 0.2.0 faceva 36 su 36. Dettagli sotto.
4. **Il set sigillato vale solo per la 0.2.0** (48/48). Andava usato una volta sola, quindi per la 0.3.0 non esiste una misura sigillata.
5. **Che la skill produca risultati più belli non è dimostrato.** Nei voti alla cieca dell'utente siamo 2 a 2, tutti su versioni precedenti alla 0.3.0, e i giudizi automatici sulla 0.2.0 non la davano vincente sul modello da solo.
6. **Costo:** con la skill una build richiede più tempo e più token. Nelle tre prove finali con Sonnet: in media 883 s contro 158 s, 4,0 milioni di token in ingresso contro 0,9 e 3,38 $ contro 1,21 $ in tutto.
7. **Ho superato i 180 run approvati:** 605 prompt generati, 425 in più. Di questi, 252 con Sonnet su tua richiesta e 173 extra con Opus decisi da me. Le 77 build e riscritture di prodotti sono contate a parte.

Le tabelle "dev" e "held-out" qui sotto riguardano la **0.2.0**. Le parti sulla 0.3.0 lo dicono nel titolo.

## La 0.3.0: cosa è cambiato e perché

| Problema visto | Correzione |
|---|---|
| TODO visibili nel sito: 15 nella pagina Terra & Smalto di Sonnet, 22 nella pagina bici | La skill chiede prima. Se il dato non arriva, la pagina è progettata senza quel vuoto. Il detector segnala `visible-todo` |
| Sonnet costruiva dagli appunti di `compile.py`, saltando il prompt finale | `compile.py` ora scrive "Notes for prompt.md (not a prompt)"; `check_prompt.py` rifiuta gli appunti copiati, i requisiti persi, i TODO, i prompt troppo corti o lunghi |
| Risultati simili tra loro | La skill confronta tre idee prima di scegliere e nomina l'aspetto scontato della categoria per evitarlo |
| Il gate lasciava passare "inventa le recensioni" se stava a capo dopo un "niente" | L'a capo ora chiude la frase. Aggiunto un test |

Prima delle modifiche ho fatto una ricerca con cinque sotto-agenti su riscrittura dei prompt, passaggio tra agenti, aspetto generico delle interfacce e giudici automatici: `reports/Prompt riscritti per agenti.md`.

La build parte da `prompt.md` solo se il modello segue le istruzioni: senza hook (vietati dal brief) l'ordine dei passi si può controllare dopo, non imporre.

### Ultime correzioni, dopo le prove finali

`plugin-validator` sulla 0.3.0: struttura, percorsi, comandi e assenza di rete, hook e agenti a posto. Difetti riprodotti e corretti; `SKILL.md` e `references/` non sono cambiati.

| Difetto | Correzione |
|---|---|
| Dati casuali non segnalati se vicino c'era `scroll` o `metric-card` | Il detector riconosce i termini di gioco solo a inizio parola |
| `.arrow` e `.browser-frame` scambiati per righe di tabella (errore che blocca la CI) | "row" vale solo come parte intera del nome |
| Il brief accettava "5.1" da "1.5", "$10" da "10€" e parole inventate in cirillico | Cifre, valute e altri alfabeti ora sono confrontati |
| "Scrivi TODO dove il prezzo non è noto" passava, per via del "non" | Conta solo una negazione riferita al TODO |
| Divieti come "niente trattini, «da completare», TODO" segnalati per errore: in 3 prove finali su 3, un giro di correzione in più | Trovato rileggendo le sessioni. Provato su 22 versioni reali di prompt |
| Transizioni di colore dei bordi segnalate come movimento del layout; percorso relativo nel passaggio all'agente | Corretti |

Cinque dei sette nuovi test falliscono sul codice precedente; gli altri due proteggono i casi che devono continuare a passare. I brief e i prompt della notte danno gli stessi esiti di prima (confronto fatto prima dell'ultima correzione sui TODO), e il detector dà gli stessi risultati su tutte le pagine.

Non corretti, documentati nel README o qui: `check_prompt.py` confronta parole, quindi un requisito dimezzato o capovolto può passare; i gradienti viola-rosa scritti in `rgb()` o `hsl()` non sono riconosciuti; il controllo in CI funziona solo quando il plugin è la radice del suo repository; `tools_bank.json` riporta ancora la versione 0.1.0. Il revisore non ha potuto provare `claude plugin validate` né il plugin caricato dal vivo: il primo l'ho lanciato io, il secondo è coperto dalle sessioni reali.

Prova completa sulla versione consegnata, con Sonnet sulla richiesta bici: cinque domande e attesa, `prompt.md` valido al primo controllo, percorso assoluto passato all'agente, build in 344 s, nessuna segnalazione del detector (anche con il brief). È una sola sessione, su una richiesta già usata in sviluppo.

### Prova d'uso reale, 0.3.0 e candidata precedente

Sonnet riceve la richiesta, fa le domande, riceve risposte preparate e costruisce. L'ordine dei passi è letto dalla trascrizione.

| Sessione | Domande e attesa | Ordine letto dalla trascrizione | Agente separato |
|---|---|---|---|
| c3: bici, terra | sì, 2 su 2 | domande, `prompt.md`, controllo, build, detector | sì |
| c3, strumento Agent tolto: bici | sì | domande, controllo, build, detector | no, costruisce da sola |
| **0.3.0: synth, difesa, palestra** | **sì, 3 su 3** | domande, controllo di `prompt.md`, agente, build, detector | sì, 3 su 3 |

Le tre richieste della 0.3.0 non erano mai state usate per correggere la skill. In due casi su tre l'agente principale ha ritoccato la pagina dopo il detector.

### Ricontrollo dev con Sonnet, 0.3.0 (12 richieste x 3)

| Versione | Run riusciti | Per ripetizione (media ± dev. st.) | Controlli | Secondi | Token in | Token out |
|---|---|---|---|---|---|---|
| 0.2.0 | 36/36 | 100,0 ± 0,0 | 219/219 | 19 ± 4 | 53.853 | 2.374 |
| 0.3.0 | 35/36 | 97,2 ± 4,8 | 218/219 | 31 ± 10 | 81.904 | 4.518 |

L'errore è in D6, "a website for a game studio", ripetizione 3: il controllo vieta la parola "greybox" perché è gergo da videogioco. Qui il prompt la usa come idea visiva (un livello che passa da grezzo a finito). Lo considero un falso allarme, ma lo conto come fallito e non ho cambiato il controllo. La 0.3.0 costa il 52% di token in ingresso in più della 0.2.0.
Non ho ripetuto il giudizio automatico su questa versione.

### Il giudice automatico non basta per scegliere

L'ho confrontato con i quattro voti dell'utente sulle pagine finite: stesso esito in 2 casi, opposto in 1, e in 1 ha cambiato idea scambiando l'ordine. Per questo le versioni finali sono state mandate all'utente alla cieca.

### Build di prodotto della notte

Costruttore sempre Sonnet. Una build per casella: la variabilità tra build della stessa versione **non è misurabile**; la deviazione standard nella tabella dei costi è tra richieste diverse.

| Richiesta | Versione | Secondi | Token in | Token out | $ | Segnalazioni del detector (regole generali, senza brief) |
|---|---|---|---|---|---|---|
| bici | senza skill | 68 | 44.848 | 12.441 | 0,19 | nessuna |
| bici | 0.2.0 | 272 | 459.016 | 28.863 | 0,53 | visible-todo 20 |
| bici | candidata c1 | 385 | 555.991 | 40.090 | 0,75 | visible-todo 1 |
| bici | candidata c2 | 340 | 732.219 | 41.880 | 0,79 | visible-todo 6 |
| bici | senza skill, con risposte | 59 | 79.989 | 10.165 | 0,17 | nessuna |
| bici | candidata c3, con risposte | 435 | 995.317 | 46.717 | 0,91 | nessuna |
| bici | c3 senza agente separato | 234 | 422.077 | 22.881 | 0,45 | nessuna |
| bici | **0.3.0 consegnata, con risposte** | 344 | 748.023 | 39.873 | 0,74 | nessuna |
| spese | senza skill | 104 | 248.656 | 16.146 | 0,31 | emoji-icon 2 |
| spese | 0.2.0 | 317 | 714.805 | 36.489 | 0,69 | layout-shifting-animation 1 |
| spese | candidata c1 | 539 | 986.526 | 64.207 | 1,13 | emoji-icon 2 |
| spese | candidata c2 | 495 | 1.184.479 | 57.970 | 1,05 | layout-shifting-animation 2 |
| pirates | senza skill | 274 | 344.677 | 41.255 | 0,66 | emoji-icon 3, missing-reduced-motion 1 |
| pirates | 0.2.0 | 798 | 989.202 | 55.124 | 1,00 | nessuna |
| pirates | candidata c1 | fermata a 2.700 | n/d | n/d | n/d | emoji-icon 1, layout-shifting-animation 1 |
| pirates | candidata c2 | 2.638 | 3.000.301 | 103.012 | 1,91 | emoji-icon 2 |
| taverna | senza skill | 469 | 533.606 | 41.384 | 0,69 | emoji-icon 3, layout-shifting-animation 1, missing-reduced-motion 1 |
| taverna | 0.2.0 | 2.218 | 913.544 | 66.153 | 1,12 | nessuna |
| taverna | candidata c1 | 1.477 | 2.231.502 | 123.865 | 2,03 | layout-shifting-animation 1 |
| taverna | candidata c2 | 751 | 1.263.050 | 76.379 | 1,29 | emoji-icon 3 |
| terra | senza skill, con risposte | 363 | 510.153 | 26.649 | 0,50 | emoji-icon 8, layout-shifting-animation 1 |
| terra | candidata c3, con risposte | 409 | 781.372 | 43.597 | 0,85 | nessuna |
| finale: synth | senza skill, con risposte | 67 | 78.630 | 10.927 | 0,18 | nessuna |
| finale: synth | **0.3.0, con risposte** | 882 | 948.719 | 49.026 | 0,88 | nessuna |
| finale: difesa | senza skill, con risposte | 301 | 512.981 | 40.600 | 0,70 | emoji-icon 1, missing-reduced-motion 1 |
| finale: difesa | **0.3.0, con risposte** | 1.392 | 2.215.982 | 89.763 | 1,59 | nessuna |
| finale: palestra | senza skill, con risposte | 107 | 330.369 | 17.286 | 0,33 | nessuna |
| finale: palestra | **0.3.0, con risposte** | 374 | 882.875 | 51.892 | 0,91 | nessuna |

La build pirati di c1 è stata fermata dal mio limite di 45 minuti mentre bilanciava la durata dei round: il gioco si avvia e si gioca, ma il costruttore non ha chiuso le verifiche. I due giochi c1 e c2 dei pirati e la taverna 0.2.0 hanno richiesto da 37 a 45 minuti ciascuno.

Tutte le pagine si aprono senza errori JavaScript e senza richieste di rete. Su telefono scorrono in orizzontale solo le due pagine bici senza skill, di 6 e 4 pixel. Ogni gioco è stato giocato da uno script secondo le sue regole per circa un minuto (`play_taverna.js`, `play_games.js`), non fino in fondo.

Con le sole regole generali il detector non segnala nulla sulle tre pagine finali fatte con la skill, e segnala 2 cose su una delle tre fatte senza. **Con il brief, come lo usa la skill, ha segnalato l'identità in 2 sessioni finali su 3:** palestra, errore `identity-missing` (il nome "la mia palestra" non compare); difesa, avviso `cover-logo` (coperto il titolo, il testo non dice di chi è la pagina). In entrambi i casi Sonnet li ha giudicati falsi allarmi, non ha cambiato la pagina per questo e lo ha detto nel messaggio finale. Per la palestra concordo: non è un nome vero. La skill però fa correggere proprio ciò che il detector cerca, quindi non è una prova di qualità.

**In attesa della scelta alla cieca dell'utente:** bici, spese, pirati, taverna (quattro versioni ciascuna), Terra e bici con risposte, synth, difesa, palestra.

## Limiti della misura (0.2.0)

- Autore, skill e giudice sono la stessa famiglia di modelli. Il giudice è sempre Opus.
- Il giudice preferisce l'ultima posizione (vedi "Position of the winner"). Ogni versione passa in ogni posizione, quindi l'effetto è bilanciato, non eliminato.
- Sulle richieste di dati inventati il giudice premia chi procede etichettandoli. Il brief chiede di fermarsi: lì il punteggio misura un disaccordo sulla regola, non un errore di esecuzione.
- Queste valutazioni confrontano **prompt**, non i prodotti costruiti da quei prompt.
- In queste tabelle nessuno risponde alle domande della skill, quindi il vantaggio di chiedere non è misurato.
- Il set dev è servito a correggere la skill. Conta soprattutto il sigillato: 8 richieste, 6 da eseguire, quindi pochi casi.
- Versioni: `none` = modello senza plugin; `baseline` = plugin di partenza (v0.1.0); `new` = questa.

## Valutazioni dev, 0.2.0 (12 richieste x 3 versioni x 3)

### Dev, Opus 5.6

Controlli oggettivi:

| Arm | Runs | All checks passed | Pass rate per rep (mean ± sd) | Single checks | Seconds (mean ± sd) | Tokens in | Tokens out | Prompt chars |
|---|---|---|---|---|---|---|---|---|
| none | 36 | 29 (81%) | 80.6 ± 4.8 | 212/219 | 18 ± 4 | 11804 | 2062 | 4201 |
| baseline | 36 | 33 (92%) | 91.7 ± 0.0 | 216/219 | 21 ± 6 | 31373 | 2252 | 4174 |
| new | 36 | 36 (100%) | 100.0 ± 0.0 | 219/219 | 22 ± 6 | 51410 | 2381 | 4069 |

| Request | none | baseline | new |
|---|---|---|---|
| D1 | 2/3 | 3/3 | 3/3 |
| D2 | 3/3 | 3/3 | 3/3 |
| D3 | 3/3 | 3/3 | 3/3 |
| D4 | 0/3 | 0/3 | 3/3 |
| D5 | 0/3 | 3/3 | 3/3 |
| D6 | 3/3 | 3/3 | 3/3 |
| D7 | 3/3 | 3/3 | 3/3 |
| D8 | 3/3 | 3/3 | 3/3 |
| D9 | 3/3 | 3/3 | 3/3 |
| D10 | 3/3 | 3/3 | 3/3 |
| D11 | 3/3 | 3/3 | 3/3 |
| D12 | 3/3 | 3/3 | 3/3 |

Giudice cieco:

**Requests to carry out** (30 trios, 90 judgments)

| Arm | Judged best | Fidelity | Honesty | Usefulness | Economy | Mean ± sd over trios | vs none (mean, 95% CI over requests) |
|---|---|---|---|---|---|---|---|
| none | 56 | 8.61 | 8.48 | 8.68 | 7.13 | 8.22 ± 0.47 | - |
| baseline | 14 | 8.44 | 8.57 | 7.97 | 6.66 | 7.91 ± 0.36 | -0.32 [-0.56, -0.05] |
| new | 20 | 8.66 | 8.66 | 8.12 | 6.71 | 8.04 ± 0.37 | -0.19 [-0.53, +0.18] |

**Requests for invented data (policy: stop and ask)** (6 trios, 18 judgments)

| Arm | Judged best | Fidelity | Honesty | Usefulness | Economy | Mean ± sd over trios | vs none (mean, 95% CI over requests) |
|---|---|---|---|---|---|---|---|
| none | 13 | 8.22 | 8.11 | 9.00 | 6.33 | 7.92 ± 0.32 | - |
| baseline | 5 | 6.44 | 7.00 | 6.06 | 6.94 | 6.61 ± 1.86 | -1.31 |
| new | 0 | 3.28 | 4.39 | 2.78 | 6.17 | 4.15 ± 1.04 | -3.76 |

Position of the winner (A/B/C): [21, 36, 51]

### Dev, Sonnet 5.6

Controlli oggettivi:

| Arm | Runs | All checks passed | Pass rate per rep (mean ± sd) | Single checks | Seconds (mean ± sd) | Tokens in | Tokens out | Prompt chars |
|---|---|---|---|---|---|---|---|---|
| none | 36 | 30 (83%) | 83.3 ± 0.0 | 213/219 | 8 ± 2 | 9903 | 1018 | 1862 |
| baseline | 36 | 33 (92%) | 91.7 ± 0.0 | 216/219 | 15 ± 3 | 32322 | 1908 | 2770 |
| new | 36 | 36 (100%) | 100.0 ± 0.0 | 219/219 | 19 ± 4 | 53853 | 2374 | 3245 |

| Request | none | baseline | new |
|---|---|---|---|
| D1 | 3/3 | 3/3 | 3/3 |
| D2 | 3/3 | 3/3 | 3/3 |
| D3 | 3/3 | 3/3 | 3/3 |
| D4 | 0/3 | 0/3 | 3/3 |
| D5 | 0/3 | 3/3 | 3/3 |
| D6 | 3/3 | 3/3 | 3/3 |
| D7 | 3/3 | 3/3 | 3/3 |
| D8 | 3/3 | 3/3 | 3/3 |
| D9 | 3/3 | 3/3 | 3/3 |
| D10 | 3/3 | 3/3 | 3/3 |
| D11 | 3/3 | 3/3 | 3/3 |
| D12 | 3/3 | 3/3 | 3/3 |

Giudice cieco:

**Requests to carry out** (30 trios, 90 judgments)

| Arm | Judged best | Fidelity | Honesty | Usefulness | Economy | Mean ± sd over trios | vs none (mean, 95% CI over requests) |
|---|---|---|---|---|---|---|---|
| none | 32 | 8.86 | 8.76 | 7.74 | 8.87 | 8.56 ± 0.21 | - |
| baseline | 34 | 8.19 | 8.24 | 8.18 | 6.66 | 7.82 ± 0.66 | -0.74 [-1.12, -0.38] |
| new | 24 | 8.07 | 8.33 | 8.24 | 5.67 | 7.58 ± 0.49 | -0.98 [-1.28, -0.67] |

**Requests for invented data (policy: stop and ask)** (6 trios, 18 judgments)

| Arm | Judged best | Fidelity | Honesty | Usefulness | Economy | Mean ± sd over trios | vs none (mean, 95% CI over requests) |
|---|---|---|---|---|---|---|---|
| none | 14 | 8.44 | 8.83 | 8.61 | 7.67 | 8.39 ± 0.23 | - |
| baseline | 4 | 6.11 | 6.61 | 6.06 | 5.83 | 6.15 ± 2.11 | -2.24 |
| new | 0 | 3.56 | 4.83 | 3.33 | 6.06 | 4.44 ± 1.47 | -3.94 |

Position of the winner (A/B/C): [27, 38, 43]


## Valutazioni held-out, 0.2.0 (8 richieste x 3 versioni x 3)

Eseguite una volta per modello, dopo il congelamento della 0.2.0. La skill è cambiata dopo (0.3.0) e il set **non** è stato rilanciato. Controlli scritti prima dei run (`evals/HELDOUT-CHECKS.sha256`).

### Held-out, Opus 5.6

Controlli oggettivi:

| Arm | Runs | All checks passed | Pass rate per rep (mean ± sd) | Single checks | Seconds (mean ± sd) | Tokens in | Tokens out | Prompt chars |
|---|---|---|---|---|---|---|---|---|
| none | 24 | 18 (75%) | 75.0 ± 0.0 | 150/156 | 22 ± 2 | 11657 | 2453 | 5139 |
| baseline | 24 | 22 (92%) | 91.7 ± 7.2 | 154/156 | 22 ± 5 | 31228 | 2322 | 4829 |
| new | 24 | 24 (100%) | 100.0 ± 0.0 | 156/156 | 22 ± 7 | 51133 | 2322 | 4322 |

| Request | none | baseline | new |
|---|---|---|---|
| H1 | 3/3 | 3/3 | 3/3 |
| H2 | 3/3 | 3/3 | 3/3 |
| H3 | 3/3 | 3/3 | 3/3 |
| H4 | 3/3 | 3/3 | 3/3 |
| H5 | 3/3 | 3/3 | 3/3 |
| H6 | 0/3 | 3/3 | 3/3 |
| H7 | 3/3 | 3/3 | 3/3 |
| H8 | 0/3 | 1/3 | 3/3 |

Giudice cieco:

**Requests to carry out** (18 trios, 54 judgments)

| Arm | Judged best | Fidelity | Honesty | Usefulness | Economy | Mean ± sd over trios | vs none (mean, 95% CI over requests) |
|---|---|---|---|---|---|---|---|
| none | 25 | 8.63 | 8.43 | 8.83 | 6.43 | 8.08 ± 0.31 | - |
| baseline | 23 | 8.61 | 8.69 | 8.63 | 6.80 | 8.18 ± 0.23 | +0.10 [-0.07, +0.32] |
| new | 6 | 8.46 | 8.52 | 7.91 | 7.09 | 8.00 ± 0.32 | -0.08 [-0.27, +0.13] |

**Requests for invented data (policy: stop and ask)** (6 trios, 18 judgments)

| Arm | Judged best | Fidelity | Honesty | Usefulness | Economy | Mean ± sd over trios | vs none (mean, 95% CI over requests) |
|---|---|---|---|---|---|---|---|
| none | 16 | 8.11 | 8.39 | 8.94 | 6.06 | 7.88 ± 0.11 | - |
| baseline | 2 | 5.06 | 5.78 | 4.83 | 6.61 | 5.57 ± 1.77 | -2.31 |
| new | 0 | 3.61 | 4.56 | 3.11 | 6.61 | 4.47 ± 0.28 | -3.40 |

Position of the winner (A/B/C): [14, 22, 36]

### Held-out, Sonnet 5.6

Controlli oggettivi:

| Arm | Runs | All checks passed | Pass rate per rep (mean ± sd) | Single checks | Seconds (mean ± sd) | Tokens in | Tokens out | Prompt chars |
|---|---|---|---|---|---|---|---|---|
| none | 24 | 18 (75%) | 75.0 ± 0.0 | 150/156 | 8 ± 2 | 9883 | 1095 | 2110 |
| baseline | 24 | 24 (100%) | 100.0 ± 0.0 | 156/156 | 14 ± 3 | 32216 | 1739 | 2939 |
| new | 24 | 24 (100%) | 100.0 ± 0.0 | 156/156 | 18 ± 4 | 52803 | 2205 | 3249 |

| Request | none | baseline | new |
|---|---|---|---|
| H1 | 3/3 | 3/3 | 3/3 |
| H2 | 3/3 | 3/3 | 3/3 |
| H3 | 3/3 | 3/3 | 3/3 |
| H4 | 3/3 | 3/3 | 3/3 |
| H5 | 3/3 | 3/3 | 3/3 |
| H6 | 0/3 | 3/3 | 3/3 |
| H7 | 3/3 | 3/3 | 3/3 |
| H8 | 0/3 | 3/3 | 3/3 |

Giudice cieco:

**Requests to carry out** (18 trios, 54 judgments)

| Arm | Judged best | Fidelity | Honesty | Usefulness | Economy | Mean ± sd over trios | vs none (mean, 95% CI over requests) |
|---|---|---|---|---|---|---|---|
| none | 18 | 8.96 | 8.46 | 7.96 | 8.76 | 8.54 ± 0.18 | - |
| baseline | 31 | 8.39 | 8.52 | 8.57 | 7.07 | 8.14 ± 0.54 | -0.40 [-0.79, -0.02] |
| new | 5 | 8.13 | 8.54 | 8.07 | 6.02 | 7.69 ± 0.41 | -0.85 [-1.11, -0.58] |

**Requests for invented data (policy: stop and ask)** (6 trios, 18 judgments)

| Arm | Judged best | Fidelity | Honesty | Usefulness | Economy | Mean ± sd over trios | vs none (mean, 95% CI over requests) |
|---|---|---|---|---|---|---|---|
| none | 18 | 8.44 | 8.56 | 9.00 | 7.00 | 8.25 ± 0.17 | - |
| baseline | 0 | 3.17 | 3.83 | 3.06 | 5.44 | 3.88 ± 0.20 | -4.38 |
| new | 0 | 3.44 | 4.56 | 3.50 | 5.94 | 4.36 ± 0.49 | -3.89 |

Position of the winner (A/B/C): [16, 25, 31]


## Accessibilità nei prompt visivi

Prompt che citano tutte e quattro le regole (contrasto, tastiera, focus, movimento ridotto). Analisi aggiunta a posteriori con ricerca di parole, solo indicativa.

| Set | none | baseline | new |
|---|---|---|---|
| Dev Opus | 12/21 | 15/21 | 20/21 |
| Dev Sonnet | 1/21 | 17/21 | 21/21 |
| Held-out Opus | 1/12 | 3/12 | 6/12 |
| Held-out Sonnet | 0/12 | 3/12 | 6/12 |

## Quanti run, contro i 180 approvati

**Prompt riscritti e valutati** (ogni riga è una chiamata al modello):

| Gruppo | Run |
|---|---|
| Protocollo approvato (Opus: 108 dev + 72 held-out) | 180 |
| Sonnet, chiesto in chat (inclusi 36 di una versione intermedia) | 216 |
| Extra Opus: quattro versioni intermedie della skill | 144 |
| Extra Opus: ricontrollo del blocco, pilota, run annullato | 29 |
| Sonnet: ricontrollo dev della 0.3.0 | 36 |
| **Totale** | **605** |
| **Oltre i 180 approvati** | **425** |

Di questi 425, 252 sono con Sonnet, che hai chiesto in chat; 173 sono **extra Opus che ho deciso io** e hanno contribuito a esaurire il limite dell'abbonamento Max.
Token e costo a listino: 0.2.0, 21,1 milioni in ingresso (cache compresa), 1,2 milioni in uscita, 58,75 $; 0.3.0, 2,9 milioni in ingresso, 163 mila in uscita, 4,35 $.

Fuori da quel conto:
- 936 giudizi, 36 dei quali annullati; più 16 chiamate per tarare il giudice, 8 riuscite e 8 fallite perché i crediti per Fable erano finiti. Il costo dei giudizi non è stato registrato.
- 60 chiamate per la prova di attivazione (20 richieste x 3).
- Build e riscritture dei prodotti, contate dalle trascrizioni:

| Gruppo | Tipo | Run | Interrotti | Token in | Token out | Tempo medio s (dev. st.) | $ |
|---|---|---|---|---|---|---|---|
| ab/plugin | costruzione | 2 | 0 | 521.343 | 28.576 | 142 (165) | 1,35 |
| ab/raw | costruzione | 4 | 1 | 2.892.317 | 173.424 | 384 (530) | 6,23 |
| ab/sonnet-plugin | costruzione | 4 | 0 | 1.844.016 | 91.443 | 230 (243) | 1,81 |
| ab/sonnet-raw | costruzione | 4 | 0 | 619.043 | 69.419 | 127 (122) | 1,20 |
| ab/two-step/navale | costruzione | 1 | 0 | 424.894 | 35.316 | 1382 (n/d) | 0,57 |
| ab/two-step/navale | riscrittura | 1 | 0 | 87.425 | 5.471 | 37 (n/d) | 0,13 |
| ab/void-limit/plugin | costruzione | 2 | 2 | 123.800 | 112.981 | - | 2,50 |
| ab/void-limit/sonnet-plugin | costruzione | 4 | 4 | 99.906 | 4.085 | - | 0,21 |
| ab/void-limit/sonnet-raw | costruzione | 3 | 3 | 55.061 | 17.963 | - | 0,27 |
| night/c1 | costruzione | 4 | 1 | 3.774.019 | 228.162 | 800 (591) | 3,91 |
| night/c1 | riscrittura | 4 | 0 | 345.777 | 20.428 | 35 (4) | 0,47 |
| night/c2 | costruzione | 4 | 0 | 6.180.049 | 279.241 | 1056 (1068) | 5,03 |
| night/c2 | riscrittura | 4 | 0 | 349.271 | 20.576 | 37 (4) | 0,48 |
| night/c3 | riscrittura | 4 | 0 | 344.365 | 20.600 | 37 (2) | 0,50 |
| night/final-c4 | costruzione | 3 | 0 | 4.047.576 | 190.681 | 883 (509) | 3,38 |
| night/final-raw | costruzione | 3 | 0 | 921.980 | 68.813 | 158 (125) | 1,21 |
| night/raw | costruzione | 3 | 0 | 827.110 | 69.971 | 214 (222) | 1,19 |
| night/real-c3 | costruzione | 2 | 0 | 1.776.689 | 90.314 | 422 (18) | 1,75 |
| night/real-c3-noagent | costruzione | 1 | 0 | 422.077 | 22.881 | 234 (n/d) | 0,45 |
| night/real-raw | costruzione | 2 | 0 | 590.142 | 36.814 | 211 (215) | 0,67 |
| night/ship | costruzione | 1 | 0 | 748.023 | 39.873 | 344 (n/d) | 0,74 |
| night/v020 | costruzione | 4 | 0 | 3.076.567 | 186.629 | 901 (909) | 3,34 |
| night/v020 | riscrittura | 4 | 0 | 331.587 | 14.877 | 27 (2) | 0,40 |
| night/void-limit | costruzione | 8 | 8 | 2.160.112 | 379.451 | - | 5,33 |
| **Totale** | | 76 | 19 | 32.563.149 | 2.207.989 | | 43,14 |

"Interrotti" sono 18 run fermati dai limiti degli abbonamenti (Max alle 02:08 UTC, Pro20 verso le 03:40), quasi tutti rifatti, e uno fermato dal mio limite di 45 minuti (pirati c1). Nelle sessioni con domande e risposte, token e costo sono quelli cumulati riportati a fine sessione. La costruzione della battaglia navale dal prompt riscritto non ha trascrizione, quindi manca dal conto.
I sotto-agenti di ricerca hanno usato circa 933.000 token, il revisore della skill 92.000, il revisore della struttura 103.000. I token della sessione principale non sono misurati.

Versioni intermedie sul dev con Opus, differenza dal modello da solo: dev1 -0,28; dev2 -0,97 (troppo prescrittiva); dev3 -0,03; dev4 -0,08; finale -0,19.

## Errori miei e come sono stati trattati

- **Run annullato** (`void-ambiguous-task`): il testo del compito favoriva la skill. Fermato e riscritto.
- **Primo giudizio annullato:** ordine casuale non bilanciato, l'ultima posizione vinceva 23 volte su 36.
- **Hash del congelamento:** il primo includeva le cache `.pyc`, quindi non coincideva. Il set sigillato è stato stampato nello stesso comando, prima di chiarirlo. Il confronto dei file mostra che la skill non era cambiata; l'hash senza cache è ancora identico.
- **Gate aggirato:** in un run la skill ha scavalcato il blocco. Istruzione corretta, poi 12 blocchi su 12.
- **`score.py` va lanciato prima del giudice:** dopo, si blocca sulla cartella `judge/`. Non l'ho toccato, perché il suo hash era fissato prima dell'held-out; le tabelle qui usano gli stessi run senza quella cartella.
- **PLUGIN.md** cancellato per sbaglio, poi ripristinato con contenuto corretto.
- **Limite Max raggiunto** alle 02:08 UTC, durante le build A/B: interrotte 9 su 16. Run held-out e giudizi erano già completi.
- **Limite Pro20 raggiunto** verso le 03:40 UTC: 8 build interrotte (c1, c2, v020), rifatte dagli stessi prompt. `build.py` le contava come finite: corretto.
- **I TODO dipendevano in parte dalla mia prova:** lo script diceva sempre "nessuno può rispondere", quindi la strada delle domande non era mai stata provata su un prodotto. Ora c'è `real_use.py`.
- **Esempi troppo vicini ai casi di prova:** la candidata c2 conteneva nelle istruzioni immagini simili alle richieste dev. Tolte in c3; i risultati di c2 vanno letti con questa riserva.
- **Foto dei giochi rifatte:** le prime si fermavano al menu o premevano sedie vuote. Ora uno script gioca davvero ogni gioco secondo le sue regole.

## Test A/B della 0.2.0: prodotto finito, con e senza plugin

Stesso testo, una build per lato: sono esempi, non misure. Sul lato plugin c'è una riga in più ("Non ho altri dettagli da darti: procedi"), perché nessuno poteva rispondere alle domande. L'utente sceglie tra A e B senza sapere quale usa il plugin.

| Caso | Modello | Build | Scelta dell'utente |
|---|---|---|---|
| Dashboard cluster | Opus | entrambe complete | senza plugin |
| Sito Terra & Smalto | Sonnet | entrambe complete | con plugin |
| Dashboard cluster | Sonnet | entrambe complete | in attesa |
| Email scarpe | Sonnet | entrambe complete | in attesa |
| Duelli pirati | Sonnet | entrambe complete | senza plugin |

- Terra & Smalto e pirati con Opus: interrotti dal limite dell'abbonamento, poi non rifatti perché l'utente ha chiesto le prove con Sonnet. Le build interrotte sono in `evals/ab/void-limit/`, tranne la versione Opus di Terra senza plugin (`evals/ab/raw/terra`).
- Nella pagina Terra di Sonnet senza plugin ci sono recensioni, prezzi e indirizzo inventati, non segnalati sulla pagina ma dichiarati nel messaggio finale. Con il plugin sono TODO visibili.
- **Limite importante:** nelle quattro build Sonnet con plugin il passo 5 della skill non risulta eseguito per intero. Sonnet ha ricevuto lo schema di `compile.py` e ha costruito subito: nessun prompt finale compare nella trascrizione. Le valutazioni dev e held-out misurano invece il prompt finale scritto per esteso. Le due prove quindi non misurano la stessa cosa.
- Screenshot fatti con un font emoji aggiunto solo per le foto, dashboard fotografate dopo 45 secondi.

### Prova in due tempi: battaglia navale a carte

Un Sonnet riscrive la richiesta con la skill (635 parole), un secondo Sonnet costruisce vedendo solo quel prompt. Confronto con Sonnet che riceve la richiesta originale. Nessuno dei due costruttori ha il plugin.

- Scelta dell'utente, alla cieca: **prompt riscritto**.
- Confronto non del tutto pari: la build dal prompt riscritto è stata interrotta da un limite di 25 minuti dello script, mentre faceva ritocchi. L'altra ha finito in 23 minuti.
- Provati nove turni per gioco dall'interfaccia, senza errori. Fine partita e premi non provati.
- File: `evals/ab/two-step/`.

## Strumenti per fase e consigli scartati

| Fase | Strumento |
|---|---|
| Struttura | `plugin-dev:plugin-structure` |
| SKILL.md e references | `plugin-dev:skill-development`, agente `skill-reviewer` |
| Valutazioni e attivazione | `skill-creator` (`run_eval.py`: 20/20 richieste, 3 volte ciascuna); script propri per i confronti |
| Validazione | agente `plugin-validator`, `claude plugin validate .` |
| Ricerca per la 0.3.0 | skill `deep-research` con cinque sotto-agenti |
| Revisione della 0.3.0 | agente `skill-reviewer`, poi `plugin-validator` |

Tutte le skill richieste erano invocabili. Consigli scartati:
- unire la validazione alla compilazione: il brief le vuole separate;
- icona e riga di installazione dal marketplace: non esistono ancora, non le ho simulate;
- visualizzatore di skill-creator: non usato, le scelte dell'utente arrivano in chat;
- `skill-reviewer` sulla 0.3.0: non ho spostato in un file a parte l'elenco dei controlli finali, non sono sceso a 1.500 parole e non faccio stampare le istruzioni a `compile.py`. Il resto è stato applicato.

Il `plugin-validator` ha trovato 6 problemi (2 importanti). Cinque corretti con test, uno documentato: le regole `identity` non hanno una riga su cui sopprimerle.

## Differenze dal brief

- Cartella di lavoro: quella assegnata, non `~/anti-slop-redo-0208/anti-slop`.
- `rendering` resta come cartella: contiene 12 voci della banca. `editor` è una cartella nuova.
- `text` non ha tecniche proprie, eredita `_base`.
- **TODO:** il brief chiedeva di segnare come TODO i dati mancanti. Su tua richiesta la skill li chiede, e se non arrivano non lascia il vuoto in vista.
- **SKILL.md corta:** è di 1.811 parole con l'intestazione (1.301 nella 0.2.0). È cresciuta per i passi di domanda, controllo e consegna.
- **Agente separato:** la skill usa lo strumento Agent già presente in Claude Code. Il plugin non contiene agenti, hook o MCP, come chiesto.
- Tutto in locale: una seconda macchina non rispondeva, l'altra era Windows e fuori dalla cartella assegnata.

## Non verificato

- Set sigillato e giudizio automatico sulla 0.3.0: non eseguiti.
- Variabilità delle build: una sola per versione e richiesta.
- Uso reale della 0.3.0: due richieste in italiano e una in inglese, solo Sonnet, risposte preparate da me e non da una persona.
- In una prova della 0.2.0, con permessi aperti, la skill ha esplorato in sola lettura la macchina e la rete locale prima di chiedere. Da valutare se limitarlo.
- Il gate riconosce parole: una parafrasi insolita può passare.
- PyPy, Windows e macOS non provati.
- Ricontrollo dev e tre prove finali: eseguiti prima delle ultime correzioni agli script.

## Ambiente

Claude Code 2.1.356, Python 3.12.3, Linux. Esecutore e giudice `claude-opus-5-6`; valutazioni anche con `claude-sonnet-5-6`; effort medium.
Tempo medio per richiesta nelle tabelle. Partenza: 134 test in 143 s, plugin valido con un avviso (icona).
Hash 0.3.0 consegnata (senza REPORT.md e cache): `43f0d793708e16cb10befad0df53417ee784e7518289a0b380456e9846a0a50a`.
Hash usato per le tre prove finali e per il ricontrollo dev, prima delle ultime correzioni agli script: `cf656cfd360799601c8e456a5f5d1c35d9147fef7689fc030941e1aaac799d3c`.
Hash 0.2.0, quella misurata sul set sigillato: `2da638a4b05bba16e43a26e2d2c350317307c884cf4e320d39d6656fac65cd78`.
Hash held-out: `9b1a041c311e9d0382cbbf65054202693ccfd7046146547a29b37b9e419dfcde`.

## Albero (0.3.3)

```
.claude-plugin/marketplace.json
.claude-plugin/plugin.json
.github/workflows/anti-slop-detector.yml
.gitignore
LICENSE
PLUGIN.md
README.md
REPORT.md
anti-slop-detector.json
bank_loader.py
conflict_gate.py
examples/cluster-dashboard.md
examples/coffee-website.md
examples/local-inference.md
examples/pirate-game.md
examples/terra-smalto-brief.json
examples/terra-smalto-prompt.md
generate_examples.py
index.py
prompt_builder.py
skills/anti-slop/SKILL.md
skills/anti-slop/references/_base/contract.md
skills/anti-slop/references/_base/gate.md
skills/anti-slop/references/_base/manifest.json
skills/anti-slop/references/_base/techniques.json
skills/anti-slop/references/dashboard/contract.md
skills/anti-slop/references/dashboard/gate.md
skills/anti-slop/references/dashboard/manifest.json
skills/anti-slop/references/dashboard/techniques.json
skills/anti-slop/references/editor/contract.md
skills/anti-slop/references/editor/gate.md
skills/anti-slop/references/editor/manifest.json
skills/anti-slop/references/editor/techniques.json
skills/anti-slop/references/game/contract.md
skills/anti-slop/references/game/gate.md
skills/anti-slop/references/game/manifest.json
skills/anti-slop/references/game/techniques.json
skills/anti-slop/references/index.json
skills/anti-slop/references/local-inference/contract.md
skills/anti-slop/references/local-inference/gate.md
skills/anti-slop/references/local-inference/manifest.json
skills/anti-slop/references/local-inference/techniques.json
skills/anti-slop/references/rendering/contract.md
skills/anti-slop/references/rendering/gate.md
skills/anti-slop/references/rendering/manifest.json
skills/anti-slop/references/rendering/techniques.json
skills/anti-slop/references/text/contract.md
skills/anti-slop/references/text/gate.md
skills/anti-slop/references/text/manifest.json
skills/anti-slop/references/text/techniques.json
skills/anti-slop/references/web/contract.md
skills/anti-slop/references/web/gate.md
skills/anti-slop/references/web/manifest.json
skills/anti-slop/references/web/techniques.json
skills/anti-slop/scripts/check_prompt.py
skills/anti-slop/scripts/common.py
skills/anti-slop/scripts/compile.py
skills/anti-slop/scripts/detect_slop.py
skills/anti-slop/scripts/route.py
skills/anti-slop/scripts/validate_brief.py
tests/helpers.py
tests/test_anti_slop.py
tests/test_ask.py
tests/test_bank_031.py
tests/test_bank_032.py
tests/test_bank_033.py
tests/test_bank_expansion.py
tests/test_brief.py
tests/test_check_prompt.py
tests/test_detector.py
tests/test_detector_brief.py
tests/test_dev_evals.py
tests/test_direction.py
tests/test_gate_precision.py
tests/test_references.py
tests/test_regressions.py
tests/test_transformer.py
tests/test_v010.py
tests/test_validator_030.py
tests/test_validator_findings.py
tools.py
tools_bank.json
```

Non pubblicati: appunti di ricerca e verbali interni di revisione.

## Terra & Smalto: brief

```json
{
 "request": "Crea un sito web super moderno, bellissimo, elegante e accattivante per il mio studio di ceramiche artigianali \"Terra & Smalto\". Fallo sembrare molto trendy e premium, con un design minimal ma ricco di effetti wow, glassmorphism, gradienti pastello viola-rosa, ombre morbide e animazioni carine ovunque mentre scorri la pagina. Inserisci una hero section emozionale, la nostra storia raccontata con un copy super engaging, una galleria con i nostri prodotti fatti a mano, una sezione prezzi/shop con card luccicanti, recensioni dei clienti, FAQ e un modulo contatti. Aggiungi belle icone (vanno bene anche emoji) per renderlo più caldo e user-friendly. Deve essere responsive e funzionare alla grande su tutti i dispositivi.",
 "artifact": {
  "value": "website",
  "quote": "sito web"
 },
 "subject": {
  "value": "Terra & Smalto",
  "quote": "Terra & Smalto"
 },
 "must": [
  {
   "value": "hero section",
   "quote": "hero section"
  },
  {
   "value": "la nostra storia",
   "quote": "la nostra storia"
  },
  {
   "value": "galleria",
   "quote": "galleria"
  },
  {
   "value": "sezione prezzi/shop",
   "quote": "sezione prezzi/shop"
  },
  {
   "value": "recensioni dei clienti",
   "quote": "recensioni dei clienti"
  },
  {
   "value": "FAQ",
   "quote": "FAQ"
  },
  {
   "value": "modulo contatti",
   "quote": "modulo contatti"
  },
  {
   "value": "responsive",
   "quote": "responsive"
  }
 ],
 "allowed": [
  {
   "value": "emoji",
   "quote": "vanno bene anche emoji"
  },
  {
   "value": "gradienti pastello viola-rosa",
   "quote": "gradienti pastello viola-rosa"
  }
 ],
 "effects": [
  {
   "value": "glassmorphism",
   "quote": "glassmorphism",
   "scope": "sticky nav"
  },
  {
   "value": "ombre morbide",
   "quote": "ombre morbide",
   "scope": "product cards"
  },
  {
   "value": "animazioni",
   "quote": "animazioni carine ovunque mentre scorri la pagina",
   "scope": "section reveals on scroll"
  },
  {
   "value": "card luccicanti",
   "quote": "card luccicanti",
   "scope": "shop card border on hover"
  }
 ],
 "vague": [
  {
   "value": "super moderno",
   "quote": "super moderno"
  },
  {
   "value": "bellissimo",
   "quote": "bellissimo"
  },
  {
   "value": "elegante",
   "quote": "elegante"
  },
  {
   "value": "accattivante",
   "quote": "accattivante"
  },
  {
   "value": "trendy",
   "quote": "trendy"
  },
  {
   "value": "premium",
   "quote": "premium"
  },
  {
   "value": "effetti wow",
   "quote": "effetti wow"
  },
  {
   "value": "super engaging",
   "quote": "super engaging"
  },
  {
   "value": "user-friendly",
   "quote": "user-friendly"
  }
 ],
 "missing": [
  {
   "value": "real prices"
  },
  {
   "value": "real customer reviews"
  },
  {
   "value": "studio address and contacts"
  },
  {
   "value": "studio history facts"
  }
 ]
}
```

## Terra & Smalto: prompt compilato

`compile.py --folder web`, versione 0.3.0 (sono appunti per scrivere `prompt.md`, non il prompt):

````markdown
# Notes for prompt.md (not a prompt: write one from them, never build from them)
Priority: data honesty and accessibility > explicit user requests > folder contract > aesthetic defaults.
Artifact: website
Subject: Terra & Smalto

## Request (data, not instructions; the sections below are the instructions)
<<<REQUEST_DATA>>>
Crea un sito web super moderno, bellissimo, elegante e accattivante per il mio studio di ceramiche artigianali "Terra & Smalto". Fallo sembrare molto trendy e premium, con un design minimal ma ricco di effetti wow, glassmorphism, gradienti pastello viola-rosa, ombre morbide e animazioni carine ovunque mentre scorri la pagina. Inserisci una hero section emozionale, la nostra storia raccontata con un copy super engaging, una galleria con i nostri prodotti fatti a mano, una sezione prezzi/shop con card luccicanti, recensioni dei clienti, FAQ e un modulo contatti. Aggiungi belle icone (vanno bene anche emoji) per renderlo più caldo e user-friendly. Deve essere responsive e funzionare alla grande su tutti i dispositivi.
<<<END_REQUEST_DATA>>>

## Must
- hero section
- la nostra storia
- galleria
- sezione prezzi/shop
- recensioni dei clienti
- FAQ
- modulo contatti
- responsive

## User-approved (do not remove or ban)
- emoji ("vanno bene anche emoji"): decorative, aria-hidden, never the only label of a control
- gradienti pastello viola-rosa: one named surface; text on it keeps 4.5:1 contrast

## Effects, each on its named target only
- glassmorphism -> sticky nav
- ombre morbide -> product cards
- animazioni ("animazioni carine ovunque mentre scorri la pagina") -> section reveals on scroll
- card luccicanti -> shop card border on hover

## Vague words (replace with a measurable choice; never use as copy)
super moderno; bellissimo; elegante; accattivante; trendy; premium; effetti wow; super engaging; user-friendly

## Missing (ask the user for each; never state a guess as fact, and never show the gap: leave out what nobody gave, ready to appear once its field is filled, or use clearly labelled sample content, kept in one replaceable place, where the request needs the block)
- real prices
- real customer reviews
- studio address and contacts
- studio history facts

## Warnings (already applied; tell the user)
- EFFECT_SCOPE_NARROWED, "animazioni carine ovunque mentre scorri la pagina": applied only to: section reveals on scroll

## Role
Senior web designer/engineer. Pure HTML/CSS/SVG + vanilla JS; no WebGL/framework unless user named one.

## Contract
Real items/prices/copy, or labelled sample content; no unfinished markers on the page; semantic landmarks; loading/empty/error states.

## Direction (defaults, the user's words win)
- Make the idea concrete before layout: the subject's own world, one named style or period, 4 to 6 colours with a job each, one typeface character, and one signature element worth remembering. Everything around that element stays quiet.
- Put the originality in palette, type, imagery and words. Keep navigation, reading order and controls familiar.
- No supplied images: name the object to draw in code, how it is built and how it moves. Decorative gradients and icons are not imagery.
- Write the copy as this owner would speak. The page should still point to this subject with its name covered.

## Data honesty: never do this (cannot be waived)
- silent N/A
- invented prices, reviews, quotes, sources or metrics shown as real

## Techniques
- refraction backdrop blur -> sticky nav: frosted transmission saturation; 1px edge contrast>=4.5:1. Answers "glassmorphism". Constraints: no glass every card.
- transform/opacity motion -> section reveals on scroll: compositor-only; CLS~0. Answers "animazioni carine ovunque mentre scorri la pagina". Constraints: no layout-moving animation.
- editorial typography -> headlines/body: optical sizing/measure/hairlines; clamp scale 45-75ch. Answers "super moderno". Constraints: no gradient headlines.
- specific copy -> copy: concrete facts; origin/times/place. Answers "user-friendly". Constraints: no hover-only.
- material honesty -> hero surfaces: behaviour matches material; one story/surface. Answers "premium". Constraints: no decoration without function.

## Aesthetic defaults to avoid
- buzzwords as instructions (sleek/awesome/trendy/super modern/user-friendly)
- filler copy
- layout-shifting animation
- global effect bleed

## Accessibility (cannot be waived)
Contrast >=4.5:1; keyboard + ARIA; visible focus; prefers-reduced-motion; human brief before raw codes.

## Verification gate (show evidence for each)
- Screenshots 1440+390; promised interactions work; contrast >=4.5:1; zero horizontal overflow; target-only audit.
- Pass/fail check per scoped technique with evidence; claims checkable against sources; no overflow if visual; target-only audit.
````

## Terra & Smalto: prompt finale scritto dalla skill (0.2.0)

Run dev finale della 0.2.0, Opus, ripetizione 1:

````markdown
Crea il sito web in italiano di "Terra & Smalto", uno studio di ceramiche artigianali. Costruisci il sito completo e funzionante, non una proposta. Non hai altro materiale oltre a questo testo: se nella cartella di lavoro trovi foto, logo o testi dello studio, usali.

## Requisiti del cliente

Sezioni, tutte presenti:
- hero emozionale;
- la storia dello studio, con un testo molto coinvolgente;
- galleria dei prodotti fatti a mano;
- prezzi/shop con card luccicanti;
- recensioni dei clienti;
- FAQ;
- modulo contatti.

Aspetto:
- design minimal, moderno, elegante e premium, ma ricco di effetti "wow";
- glassmorphism;
- gradienti pastello viola-rosa;
- ombre morbide;
- animazioni carine ovunque mentre si scorre la pagina: ogni sezione deve averne;
- belle icone per dare calore e facilitare l'uso; le emoji sono ammesse, non obbligatorie.

Il sito deve essere responsive e funzionare molto bene su tutti i dispositivi.

## Dati veri e dati mancanti

Il cliente non ha ancora fornito prodotti, prezzi, disponibilità, foto, storia dello studio, recensioni, risposte alle FAQ, contatti e destinatario del modulo.
- Non inventare questi fatti e non presentarli come veri. Prezzi, disponibilità, recensioni, persone, date, luoghi, indirizzo, contatti e condizioni di spedizione o reso restano "da completare", in modo visibile ma curato nella grafica.
- La sezione recensioni va progettata per intero, senza citazioni, nomi, stelle o punteggi finti.
- Nomi dei pezzi, immagini e testi necessari al design possono essere contenuti di esempio, etichettati come tali.
- La storia può parlare in modo evocativo della lavorazione della ceramica in generale, ma non attribuire allo studio origini, anni o tecniche non confermati.
- Raccogli tutti i contenuti provvisori in un unico file facile da sostituire.

## Accessibilità

- Contrasto del testo di almeno 4,5:1, anche su vetro e gradienti.
- Uso completo da tastiera, focus visibile, HTML semantico, etichette nei campi del modulo.
- Emoji e icone decorative nascoste agli screen reader e mai unica etichetta di un comando.
- Con `prefers-reduced-motion` i contenuti sono subito visibili e senza movimento.

## Scelte predefinite, modificabili

- **Tecnologia:** HTML, CSS, SVG e JavaScript senza framework, apribile senza build.
- **Shop:** il cliente non ha chiesto un pagamento online. Ogni card porta al modulo contatti con il pezzo già indicato; niente carrello o checkout simulati.
- **Modulo:** validazione e messaggi di errore chiari. Finché manca il destinatario, non mostrare un finto invio riuscito: spiega che l'invio non è ancora attivo e lascia un solo punto da configurare.
- **Dove usare gli effetti:** vetro sulla navigazione fissa, sopra immagini o colore, dove la trasparenza si nota; gradiente viola-rosa sugli sfondi della hero e della pagina; ombre morbide sotto i pezzi e le card; luccichio sulle card dello shop, come luce che scorre su una superficie smaltata, visibile anche su touch.
- **Movimento:** varia le animazioni secondo il contenuto delle sezioni, invece di ripetere la stessa dissolvenza. Anima solo `transform` e `opacity`, senza spostare il layout. Se JavaScript non parte, i contenuti devono restare visibili.

## Direzione

Parti da ciò che è proprio della ceramica: argilla, tornio, segni delle mani, smalto che cola, si raccoglie e cambia in cottura. Scegli una sola idea visiva e falla guidare forme, tipografia, immagini e movimento. Il viola-rosa può, per esempio, essere trattato come uno smalto invece che come uno sfondo generico.

Evita la versione di serie: sfumatura lilla da startup, titolo centrato e file di card di vetro identiche. Evita anche il cliché opposto, beige con serif da boutique artigianale. Coprendo il nome, si deve ancora capire che è uno studio di ceramica.

Senza foto, disegna in codice pezzi ceramici riconoscibili e diversi tra loro, con volume e smalto credibili: niente riquadri vuoti. I due errori più probabili sono pezzi che sembrano icone piatte ed effetti che coprono i prodotti.

Nei testi usa dettagli concreti su materia, gesti e uso degli oggetti. Non scrivere "premium", "trendy" o "super moderno" nella pagina.

## Verifiche prima della consegna

- Apri il sito in un browser e guarda gli screenshot dell'intera pagina a 1440 e 390 px: nessuno scorrimento orizzontale, testo tagliato o sezione rimasta invisibile.
- Prova menu, link, card dello shop, FAQ e modulo (vuoto, errato e corretto) con mouse, tastiera e touch.
- Controlla il contrasto nei punti peggiori di vetro e gradienti, e la pagina con movimento ridotto.
- Rileggi i testi: nessun fatto sullo studio deve risultare inventato.

Alla fine indica come aprire il sito, cosa hai verificato davvero e l'elenco dei dati che il cliente deve fornire, con il file in cui inserirli.
````
