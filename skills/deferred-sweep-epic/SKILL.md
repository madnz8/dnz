---
name: deferred-sweep-epic
description: "Sweep dei rinvii di una sola epic BMAD chiusa (registro `### DW-<n>:` di bmad-loop): sceglie con l'utente le voci, risolve prima le decisioni e lancia un solo `bmad-loop sweep --only`. Usala a fine epic, con il numero, dopo /dnz:resolve-epic-retro. Non fa il triage di tutto il registro (è deferred-triage) e non serve a rinviare un finding."
---

# dnz:deferred-sweep-epic

`bmad-loop` non sa limitare uno sweep a un'epic: `[sweep] auto = "per-epic"` guarda **tutto** il
registro, e `bmad-loop sweep` sceglie solo per id (`--only`) o per gravità (`--min-severity`). Questa
skill fa la parte che manca: ricava gli id dell'epic, tiene quelli che valgono un giro, porta le
decisioni all'utente **prima** di costruire, e lancia un solo giro con `--only`. Le voci delle altre
epic non si toccano: il triage di tutto il registro è `/dnz:deferred-triage`.

Argomento: il numero dell'epic (`/dnz:deferred-sweep-epic 28`).

## 0 — Orientati

**Rileva, non presumere.** Se una di queste manca, fermati e dillo. Prima la versione di BMAD,
perché decide dove stanno le altre cose:

| | BMAD v6 | BMAD v7 |
|---|---|---|
| si riconosce da | `_bmad-output/implementation-artifacts/` con `sprint-status.yaml` | `_bmad-output/initiative-*/tickets/` e `tickets.py` (in `_bmad/*/scripts/` o fra le skill) |
| l'epic N | `epic-N` nella board | l'`[[epic]]` con `id = N` nel `tickets.toml` dell'initiative; da lì lo slug |
| l'elenco delle storie | la board, `sprint-status.yaml` | `tickets.py status <slug>` |
| il registro dei rinvii | `implementation-artifacts/deferred-work.md` | `<initiative>/deferred-work.md` |
| le azioni della retro nel registro | quelle con un `id` le copia `bmad-loop` dalla board, all'inizio di uno sweep; il resto lo porta `/dnz:resolve-epic-retro` | le porta `/dnz:resolve-epic-retro` |
| chi modifica epic e storie | `bmad-correct-course` (`epics.md`) | la PO, `bmad-agent-po` (Sofia) |

Se non riconosci nessuna delle due, **fermati e dillo**. In v7, con più cartelle `initiative-*`,
vale quella attiva (`[core] active_initiative` nella configurazione di BMAD, di solito
`_bmad/custom/config.user.toml`); se non è scritta, chiedi. Con una sola initiative, è quella. Se
il `CLAUDE.md` del repo o la configurazione di BMAD dicono altri percorsi, valgono quelli.

- **Il registro**, dalla tabella, **nel formato di `bmad-loop`.** Il registro può contenere byte NUL:
  mai `grep` semplice. Leggi anche la sua intestazione: può definire marcature del repo (per
  esempio una riga `non-work:` per il non-lavoro).

  ```bash
  grep -caE '^### DW-[0-9]+:' <registro>   # 0: non è il formato DW, qui non c'è sweep da fare
  command -v bmad-loop                      # assente: non c'è chi esegue lo sweep
  ```

- **Track con numeri di epic omonimi.** Se il registro copre due track che numerano le epic da
  capo, «epic N» è ambiguo. Il `CLAUDE.md` del repo dice quale track escludere: il suo testo
  nell'`origin:` diventa un `--exclude` al §2. Se il `CLAUDE.md` tace ma le righe `origin:`
  nominano più track, chiedi:

  ```bash
  grep -aoE 'track [^)",]*' <registro> | sort | uniq -c
  ```

- **Le regole del repo per lo sweep**, se il `CLAUDE.md` le dà: marcature che dicono quando una voce
  va fatta (per esempio «prima del rilascio», «prima del merge»), e **regole di dominio già decise**
  (cose che il prodotto fa o non fa per scelta). Servono al §3 e al §4. Se non ci sono, i default
  del §3 bastano e nessuna domanda si risolve da sola.
- **Il branch di default** (`git symbolic-ref --short refs/remotes/origin/HEAD`, senza `origin/`).

## 1 — Condizioni

Controlla tutto prima di lanciare; se una non regge, fermati e dillo.

- **L'epic è chiusa**: ogni sua storia è finita. In v6, nello `sprint-status.yaml` `epic-N` e ogni
  storia `N-*` sono `done`; se la retrospettiva è ancora `optional`, chiedi se procedere comunque.
  In v7, `tickets.py status <slug>`: ogni ticket `done` (o `dropped`); se nella cartella dell'epic
  non c'è ancora `<slug>-retrospective.md`, chiedi. Se non trovi l'elenco delle storie, dillo e
  chiedi.
- **`git status` pulito, e il branch non è quello di default**: lo sweep committa nel branch
  corrente.
- **Nessun run in corso.** `bmad-loop ls --project .`: la colonna STATUS deve dire `finished` o
  `stopped` per tutti. `running` o `paused`: chiedi. `crashed`, `interrupted` o `unknown`: fermati
  e dillo. Lo stesso vale, qui sotto, per capire se un giro lanciato dalla skill è finito: `paused`
  vuol dire che aspetta una persona (`bmad-loop resolve` o una ripresa), e lo dici all'utente.
- **`bmad-loop validate --project .` esce con 0.** Se fallisce con
  `.claude/skills/bmad-loop-sweep is incomplete`, i triage si bloccano. `bmad-loop init
  --force-skills` lo ripara ma **sovrascrive le modifiche locali a ogni skill `bmad-loop-*`** e
  lascia file modificati nel repo: chiedi il permesso, e dopo falli committare prima di continuare.

## 2 — Trova i rinvii dell'epic

```bash
# v6: la board di default è sprint-status.yaml accanto al registro
python3 -I "${CLAUDE_SKILL_DIR}/select_deferred.py" <N> --ledger <registro> [--board <sprint-status.yaml>] [--exclude "<testo>"]…
# v7: il registro di default è quello dell'initiative
python3 -I "${CLAUDE_SKILL_DIR}/select_deferred.py" <N> --tickets <initiative>/tickets/tickets.toml [--exclude "<testo>"]…
```

Su Windows, se `python3` non c'è, `py -3` o `python`. Lo script stampa:

- **certe**: voci aperte la cui `source_spec:` o `origin:` nomina l'epic o una sua storia (in v6
  `spec-N-…`, `N-M-slug`, `story N-M`, `epic-N`, `Epic N`, `epica N`; in v7 lo slug dell'epic nel
  percorso, `E<N>`, `epic N`), comprese le azioni della retrospettiva.
  `[via DW-24]`: la voce è nata da un altro rinvio e ne eredita l'epic.
- **`[anche epic M]`**: la voce nomina anche un'altra epic. Va detto al §3.
- **`[retro]`**: la voce viene dalla retrospettiva. Il §3 la tratta a parte.
- **`[decision: …]`** e **`[non-work: …]`**: su quella voce una persona ha già scelto (spesso
  `keep-open`, il non-lavoro segnato da uno sweep precedente al §3b o da `/dnz:deferred-triage`), o
  l'ha segnata come non-lavoro. Va detto al §3.
- **dubbie**: l'epic compare solo in `reason:` o `location:`. Restano fuori, a meno che l'utente le
  aggiunga.
- **Di nessuna epic**: quante voci aperte lo script non sa attribuire a nessuna epic, con gli id.
  Non sono di questo sweep: le prende `/dnz:deferred-triage` o uno sweep a mano con `--only`.
- **Escluse da --exclude**: quante voci ha tolto il filtro sui track.
- **Retro da copiare nel registro** (v6): azioni della retro che la board ha con un `id` e non
  `done`, e che nel registro non ci sono ancora. Se sono più di zero, il §2b viene prima del §3. Se
  al suo posto c'è «board non trovata», chiedi dove sta.
- **Retro senza id** (v6): azioni che `bmad-loop` non copia mai. Sono di `/dnz:resolve-epic-retro`.
- **Voci della retro dell'epic nel registro** (v7): quante voci dell'epic vengono dalla retro, di
  qualunque stato. Serve al §2b.

## 2b — Se la retro non è ancora nel registro

**In v7** `bmad-loop` non copia mai le azioni della retro: le porta `/dnz:resolve-epic-retro`. Se
la riga «Voci della retro dell'epic nel registro» dice 0 e il report della retro ha azioni o
finding rinviati, chiedi all'utente se lanciarla prima; non scrivere tu le voci.

**In v6** saltalo se la riga «Retro da copiare nel registro» dice 0. Altrimenti le voci da scegliere
al §3 sarebbero incomplete. `bmad-loop` copia le azioni solo all'inizio di un giro di sweep nuovo e non ha
un comando a parte: lancia un giro di sole domande su **un** id fra le certe (il triage di una voce
costa poco, e le azioni le copia comunque):

```bash
bmad-loop sweep --decisions-only --no-prompt --only DW-a
```

Finito il giro (`bmad-loop ls --project .`), rilancia lo script del §2: la riga deve dire 0, e le
azioni compaiono fra le certe. Se fra le certe non c'è nessun id da dare a `--only`, fermati e dillo.

## 3 — Scegli le voci che valgono un giro, e conferma

Un giro costa ore e milioni di token: non tutte le certe lo valgono. Leggi le certe (titolo,
`severity:`, `reason:`) e proponi tre liste. Default, che le regole del `CLAUDE.md` del repo
correggono:

- **dentro**: gravità `medium` o superiore; bug di correttezza (dati sbagliati, blocchi, operazioni
  che falliscono); voci marcate da fare prima del rilascio; voci su cui l'utente ha già deciso di
  costruire.
- **fuori**: rifiniture (log, commenti, rinomine, file da dividere), limiti rari, ottimizzazioni;
  voci che il repo fa al merge del branch e non in uno sweep; voci con una `decision:` `keep-open` o
  segnate come non-lavoro. Restano aperte senza segno, per uno sweep dopo.
- **non-lavoro**: le voci che non diventeranno mai codice, e che quindi non vanno solo rimandate: un
  limite che il prodotto accetta, un caso che una regola scritta del repo esclude (per esempio un
  criterio nel `CLAUDE.md` su cosa diventa lavoro), una voce che il repo dice di lasciare all'uso
  vero. Le proponi tu, ciascuna con il perché; dopo l'ok le segna il §3b, così lo sweep dopo non le
  ripropone.
- **le voci della retro** (`[retro]`). Quelle che copia `bmad-loop` in v6 (`origin: retro action
  item …`) nascono tutte `low`: non si scartano per la gravità. Quelle scritte da
  `/dnz:resolve-epic-retro` hanno una gravità scelta con l'utente, che vale. Per tutte **parti dal
  responsabile** che la voce porta nella `reason:` (`owner <chi>`), poi guarda cosa chiede:
  - **il ciclo di sviluppo** («dev loop», «ciclo di sviluppo»): lavoro sul codice, va dentro;
  - **una persona** (l'utente): non è codice da costruire. Se chiede una scelta va dentro, e la
    porta il §4; se è un suo passo (CI, impostazioni del loop, prove dopo il merge) va fuori,
    «resta a te»;
  - **misto** («decide Dani, poi dev loop»): dentro, e la decisione la porta il §4.

  Se il responsabile manca o contraddice il testo, decidi dal testo e dillo nella riga della voce.
- **le voci di una storia futura** («nella 37.1 fai attenzione a X») non sono lavoro da costruire
  ma una domanda: non entrano nel giro, e vanno al §4.

Mostra le tre liste, **una riga per voce** (id, gravità, titolo, perché), più quante dubbie e quante
di nessuna epic. Poi il **costo atteso**, dai giri precedenti dello stesso repo:

```bash
for r in .bmad-loop/runs/*/; do
  [ -f "$r/sweep.json" ] || continue    # solo gli sweep, non i giri delle storie
  echo "$(basename "$r") $(grep -h 'run finished' "$r/ATTENTION" 2>/dev/null | tail -1)"
done | tail -5
```

Il nome della cartella è l'inizio del giro (`AAAAMMGG-hhmmss`), la riga `run finished` ne dà la fine,
le unità finite (triage e gruppi, non voci) e i token pesati; quante voci aveva il giro lo dice `"only"` in `sweep.json`. Come
ordine di grandezza, da un repo con verifiche complete: un giro con una o due voci è costato circa 2
milioni di token pesati e 40 minuti; giri da 4 a 34 voci da 8 a 17 milioni, e da 2 a 5 ore. Se il
repo non ha giri precedenti, dillo.

**Non lanciare niente senza l'ok dell'utente**, che sposta voci fra le liste. Se dentro non resta
niente, dillo e fermati: **non fare uno sweep su tutto il registro come ripiego**. Il non-lavoro
approvato si segna lo stesso (§3b).

## 3b — Segna il non-lavoro

Saltalo se la lista del non-lavoro approvata è vuota. Altrimenti, nel registro, sotto lo `status:` di
ciascuna voce (e dopo le righe `decision:` che ha già) aggiungi **una riga sola**:

- la marcatura del non-lavoro che l'intestazione del registro definisce, se ne definisce una (per
  esempio `non-work: <perché>`);
- altrimenti `decision: <data di oggi> keep-open — non-lavoro: <perché, in una riga>`, la stessa forma
  di `/dnz:deferred-triage`.

La voce resta `status: open`: il non-lavoro non è lavoro fatto. **Nient'altro si tocca**: non
`status:`, `gate:`, `origin:`, `source_spec:`, `severity:`, `location:`, `reason:`, né titolo o id. È
il formato di `bmad-loop` (`deferred-work-format.md` della skill `bmad-loop-sweep`): il registro si
aggiunge, non si riscrive.

Poi rilancia lo script del §2: le voci segnate devono comparire con `[decision: …]` o
`[non-work: …]`. Se una non c'è, la riga è nel posto sbagliato: correggila. **Committa il registro**,
un commit solo, con le convenzioni di `/dnz:commit`: il giro del §4 vuole l'albero pulito.

## 4 — Prima le domande

Le **decisioni** del triage (le voci dove serve una scelta umana) si prendono prima di costruire,
così basta un solo giro che costruisce. Un giro di sole domande, in background:

```bash
bmad-loop sweep --decisions-only --no-prompt --only DW-a,DW-b,…
```

Fa il triage e chiude le voci già risolte nel codice, ma **non costruisce niente**; con `--no-prompt`
le decisioni restano in sospeso invece di aspettare una risposta. È finito quando
`bmad-loop ls --project .` lo mostra `finished` o `stopped` (gli altri stati: §1). Poi leggi le
domande:

```bash
bmad-loop decisions --list --json
```

Il triage riscrive domande e opzioni a ogni giro: leggi sempre la lista di adesso, non quella di
prima. Per ogni domanda:

- **Già coperta da una regola scritta** (una regola di dominio del `CLAUDE.md`, o una `decision:` già
  registrata): rispondi tu, e al §5 dici all'utente cosa hai risposto e con quale regola. Senza una
  regola scritta, non rispondi tu.
- **L'opzione consigliata va contro una regola già decisa**: dillo, e consiglia l'altra.
- **Tutte le altre**: all'utente, **in un messaggio solo**, in parole semplici, con le opzioni e la
  tua raccomandazione. Nello stesso messaggio ci sono le **voci di una storia futura** del §3: per
  ciascuna, quale storia e quale criterio proponi.

Le voci di una storia futura entrano nelle storie **solo** con lo strumento di BMAD che le modifica
(in v6 `bmad-correct-course` su `epics.md`, in v7 la PO, `bmad-agent-po`), lanciato **nella
conversazione principale**: è interattivo, un subagent non risponde ai suoi menu. Le voci restano
aperte nel registro: le chiude uno sweep quando la storia è costruita.

Registra le risposte **una per volta**. `bmad-loop decisions` pone le domande in sospeso in ordine
di numero DW, quindi la risposta passata va alla **prima** della lista, quella con il DW più basso:

```bash
printf '<chiave dell opzione>\n' | bmad-loop decisions
bmad-loop decisions --list --json      # ricontrolla: è sparita quella giusta?
```

**Se restano altre domande, il comando esce con 1 e `EOF when reading a line`: è normale**, la
risposta alla prima è registrata. Non ripeterlo mai senza aver riletto `--list`: le chiavi delle
opzioni sono le stesse in ogni domanda (`1`, `2`, …), e la stessa cifra andrebbe alla domanda dopo.
Una risposta `close` chiude subito la voce; `build` e `keep-open` restano salvate e le usa il giro
del §5.

## 5 — Un solo giro che costruisce

```bash
bmad-loop sweep --no-prompt --only DW-a,DW-b,…
```

In background, con gli id del §3 **ancora aperti**: `--only` rifiuta l'intero giro se un id non
esiste o è chiuso («--only ids must exist and be open»), e il §4 ne chiude alcuni (le voci già
risolte nel codice, le risposte `close`). Rilancia lo script del §2 e tieni solo gli id scelti che
compaiono ancora fra le certe. Un giro
dura ore: un comando in primo piano lanciato dall'agente si ferma molto prima. È finito quando
`bmad-loop ls --project .` lo mostra `finished` o `stopped` (gli altri stati: §1). Se l'utente preferisce lanciarlo lui
nel suo terminale, va bene: aspetta che ti dica che è finito.

Se la costruzione si ferma su un **dubbio nuovo**, che il §4 non aveva fatto emergere, il giro lo
salta (`decision-skipped-unattended` nel `journal.jsonl` del run): rifai il §4 su quelle voci, se
ancora aperte, e solo allora un secondo giro. Altrimenti il giro è uno.

Il tetto è `max_bundles` (di default 5 gruppi per giro). Se il triage ne ha trovati di più, il giro
lo dice (`sweep-bundles-truncated` nel journal): le voci in eccesso restano aperte, e lo dici.

## 6 — Dopo

- **Rilancia lo script del §2.** Le voci scelte ancora aperte sono quelle che il giro non ha chiuso.
  Le **voci nate durante questo giro** (le review dei gruppi rinviano a loro volta) lo script le
  riconosce dalla catena, `[via DW-…]`: non si inseguono con un altro giro. Restano allo sweep della
  prossima epic chiusa o a `/dnz:deferred-triage`, salvo che l'utente chieda altro.
- **Riassumi per l'utente**: chiuse (con la riga `resolution:`), segnate come non-lavoro al §3b,
  rimaste aperte e perché, decisioni
  prese da lui e quelle che hai risposto tu con la regola usata, voci nuove nate dal giro.
- **I commit dello sweep** hanno i subject di `bmad-loop` e vanno riscritti prima del merge con
  `/dnz:squash-story`.

## Non fare

- **Nel registro dei rinvii scrivi solo al §3b**, dopo l'ok: la riga del non-lavoro. Il resto lo
  scrive `bmad-loop`, durante lo sweep e con `bmad-loop decisions`. Il triage di tutto il registro è
  `/dnz:deferred-triage`.
- Non scrivere a mano epic e storie: cambiano solo con lo strumento di BMAD del §4, dopo l'ok
  dell'utente.
- Non pushare e non archiviare il registro: `bmad-loop sweep --archive` è un passo di
  `/dnz:deferred-triage`.
- Non toccare `.bmad-loop/policy.toml`: `[sweep] auto` resta com'è.
- Non lanciare uno sweep senza `--only`: guarderebbe tutto il registro.
