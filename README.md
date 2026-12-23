# Anti-Slop Prompt Transformer v0.1.0

Plugin per Claude Code. Trasforma una richiesta vaga («sito super moderno e
accogliente») in un prompt preciso in 6 parti: dominio riconosciuto, termini
professionali al posto delle parole vuote, ogni effetto legato a un solo
elemento, divieti espliciti e controllo finale. Se la richiesta chiede di
inventare o nascondere dati si ferma e non produce alcun prompt.

Gira in locale, solo libreria standard di Python, senza rete né chiavi API.

## Requisiti

- Claude Code (provato con la 2.1.356 su Windows 11).
- Python 3. Su Windows la skill usa il comando `py`; su macOS e Linux `python3`.

## Installazione su Windows (PowerShell)

Esegui un comando alla volta. I comandi presumono che lo zip sia in
`Downloads`: se è altrove, cambia il primo percorso.

**1. Estrai lo zip**

```powershell
Expand-Archive -LiteralPath "$HOME\Downloads\anti-slop-prompt-transformer-v0.1.0.zip" -DestinationPath "$HOME\claude-plugins"
```

**2. Controlla che il plugin sia valido** (deve finire con `Validation passed`)

```powershell
claude plugin validate "$HOME\claude-plugins\anti-slop-prompt-transformer"
```

### Uso immediato, per una sola sessione

```powershell
claude --plugin-dir "$HOME\claude-plugins\anti-slop-prompt-transformer"
```

### Installazione permanente

**1. Registra la cartella come marketplace locale**

```powershell
claude plugin marketplace add "$HOME\claude-plugins\anti-slop-prompt-transformer"
```

**2. Installa il plugin**

```powershell
claude plugin install anti-slop@anti-slop-local
```

**3. Controlla che risulti installato**

```powershell
claude plugin list
```

Poi apri una nuova sessione di Claude Code. Non spostare né cancellare la
cartella estratta: il marketplace locale punta lì.

### Disinstallazione

```powershell
claude plugin uninstall anti-slop@anti-slop-local
```

```powershell
claude plugin marketplace remove anti-slop-local
```

### Installazione da GitHub

Non disponibile per questa versione: il repository pubblico è fermo alla
v0.0.2. Servirebbe prima pubblicare la v0.1.0.

## Uso

Dentro Claude Code:

```text
/anti-slop:anti-slop crea un sito super moderno e accogliente per la caffetteria Velvet Roast
```

La prima volta Claude Code può chiedere il permesso di eseguire il comando
`py -3 ... prompt_builder.py`: serve per far funzionare la skill.

Claude può anche attivare la skill da solo quando la richiesta è piena di
aggettivi generici.

Esiti possibili:

| Esito | Codice di uscita | Che cosa succede |
|---|---|---|
| `PASS` | 0 | Viene prodotto il prompt in 6 parti. |
| `PASS_WITH_WARNINGS` | 0 | Prompt prodotto; i conflitti estetici corretti sono segnalati. |
| `FAIL_CLOSED` | 2 | Nessun prompt: dati inventati o nascosti, oppure impossibilità tecnica. Viene stampato l'elenco dei conflitti con le correzioni suggerite. |

### Uso diretto da terminale

Dalla cartella estratta, su Windows (su macOS e Linux usa `python3` al posto
di `py -3`):

```powershell
py -3 -X utf8 prompt_builder.py "sito super moderno per la caffetteria Velvet Roast"
```

```powershell
py -3 -X utf8 prompt_builder.py --domain dashboard --json "professional cluster dashboard real-time"
```

```powershell
py -3 -X utf8 tools.py search "sleek" --domain web
```

`-X utf8` serve su Windows: senza, l'output rediretto fallisce sui caratteri
fuori da cp1252 (per esempio `→`).

## Test

```powershell
py -3 -m unittest discover -s tests
```

Sono 57 test e richiedono circa un minuto.

## Contenuto

- `.claude-plugin/plugin.json`: manifest del plugin.
- `.claude-plugin/marketplace.json`: permette l'installazione permanente da cartella locale.
- `skills/anti-slop/SKILL.md`: istruzioni che Claude segue; chiamano la CLI tramite `${CLAUDE_PLUGIN_ROOT}`.
- `prompt_builder.py`: CLI e libreria che compilano il prompt.
- `conflict_gate.py`: controllo dei conflitti prima della compilazione.
- `index.py`: riconoscimento del dominio (italiano e inglese), negazioni e ricerca.
- `slop_bank.json`: 122 voci, da parola vaga a termini precisi.
- `templates.json`: ruolo, contratto e controllo finale per dominio (game, web, dashboard, local-inference, rendering, universal).
- `tools_bank.json`, `tools.py`: catalogo di 15 strumenti consultabile da terminale.
- `examples/`, `generate_examples.py`: esempi di output e script che li rigenera.
- `tests/`: suite di test.

Per aggiungere un dominio basta una nuova chiave in `templates.json` e le voci
corrispondenti in `slop_bank.json`.

## Limiti

- Il riconoscimento si basa su regole ed elenchi di parole, non su un modello:
  richieste insolite possono finire nel dominio `universal`.
  In quel caso indica il dominio con `--domain`.
- Il lavoro successivo sul «structured brief» (cartella `references/`, script di
  validazione e instradamento, detector) non è incluso: la sua valutazione
  non è conclusa.
- Compatibilità con PyPy verificata solo staticamente, non eseguita.

## Licenza

MIT, vedi [LICENSE](LICENSE).
