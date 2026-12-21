---
name: run-loop-epic
description: "Fa girare un'epic BMAD con bmad-loop dall'inizio alla fine, da orchestratore: lancio in tmux, un controllo ogni 55 minuti con un report breve, blocchi sciolti da solo quando la scelta è chiara, poi retro, /dnz:resolve-epic-retro, /dnz:deferred-sweep-epic, /dnz:squash-story e riepilogo. Si ferma e ti avvisa solo quando serve davvero tu. Usala con `/dnz:run-loop-epic <N>`, meglio in una chat nuova."
disable-model-invocation: true
---

# dnz:run-loop-epic

Sei l'**orchestratore**: il lavoro pesante gira fuori da questa chat (la run e le skill di chiusura
in tmux, le letture lunghe in un subagent). Qui si decide e si controlla, e la chat resta corta:
ogni controllo costa in proporzione alla sua lunghezza.

Argomento: il numero dell'epic (`/dnz:run-loop-epic 36`). Parla con l'utente in parole semplici,
senza il gergo dei workflow, e quando gli chiedi una scelta dai sempre una raccomandazione.

## 0 — Orientati

- **Il file di stato**: `$(git rev-parse --git-common-dir)/dnz-run-loop-epic-<N>.md`. Sta dentro
  `.git`, quindi non sporca mai l'albero (validate, sweep e le skill di chiusura lo vogliono pulito)
  e regge a un riassunto della chat. **Se esiste e c'è una run viva, è una ripresa**: leggilo e
  torna al §3, senza rilanciare niente. Se esiste e non c'è una run viva, leggilo e riparti dalla
  fase che dice.
- **Il percorso di questa skill**: `${CLAUDE_SKILL_DIR}/SKILL.md`. Scrivilo nel file di stato: serve
  ai controlli del §3.
- `command -v bmad-loop tmux`: se manca uno dei due, fermati e dillo.
- **Da `.bmad-loop/policy.toml`**, senza cambiarlo:
  - `[gates] retrospective`: con `auto` la retro la fa la run a fine epic. Con `notify` o `never`
    non la fa nessuno: dillo al §1, e al §5 è una fermata.
  - `[sweep] auto`: se non è `never`, a fine run parte uno sweep su **tutto** il registro. Dillo
    al §1: lo sweep dell'epic lo fa già il §5.
  - `[limits]`: `max_tokens_per_session` è il tetto che ferma una sessione; `session_timeout_min`
    la durata massima. Sono limiti di `bmad-loop`, non del piano Claude dell'utente.
- **Le regole del repo**: il `CLAUDE.md` e i documenti che nomina per BMAD e per il registro dei
  rinvii (regole di dominio, decisioni già prese). Servono al §4.

## 1 — Il mandato, una volta sola

Controlla, e se una non regge fermati e dillo:

- branch di lavoro (mai quello di default) e `git status` pulito;
- `bmad-loop ls --project .`: nessuna run `running` o `paused`;
- `bmad-loop validate --project .` esce con 0;
- `bmad-loop run --epic <N> --dry-run`: quante storie e quali;
- `bmad-loop decisions --list`: decisioni aperte da giri vecchi.

Poi **un messaggio solo** all'utente: le storie che partono; le decisioni aperte, con la tua
raccomandazione; ciò che hai trovato al §0 (retro non automatica, sweep automatico). E il
**mandato**, che dopo l'ok vale fino alla fine:

1. decidi da solo le scelte chiare, con il criterio del §4, e lo scrivi;
2. dai tu le conferme che `resolve-epic-retro` e `deferred-sweep-epic` chiedono, con le loro liste
   di default;
3. un **tetto di costo per lo sweep**: proponilo dai giri precedenti (il §3 di
   `deferred-sweep-epic` dice come leggerli). Oltre il tetto, decide l'utente;
4. restano dell'utente: le scelte ambigue, il raggruppamento dello squash, ogni push, merge o
   release, e il non-lavoro nel registro.

Le risposte alle decisioni aperte si registrano solo a run ferma (§5): fanno commit sul branch in cui
la run fonde. Scrivi il file di stato: epic, percorso della skill, mandato e tetto, risposte da
registrare, fase `run`.

## 2 — Lancio

```bash
tmux new-session -d -s loop-epic<N> -c "$PWD" 'bmad-loop run --epic <N>; echo "[run finito, premi invio]"; read'
```

Dopo circa 40 secondi `bmad-loop status` deve mostrare la prima storia in `dev-running`. Scrivi l'id
della run nel file di stato e programma il primo controllo (§3, punto 1).

## 3 — Il controllo, ogni 55 minuti

Un `CronCreate` **one-shot** (`recurring: false`) fra 55 minuti, con l'ora da
`date -d '+55 min' '+%M %H %d %m'`. Non usare un cron ricorrente: può partire fino a metà del periodo
in ritardo, oltre l'ora della cache. Il prompt del cron è sempre lo stesso:
«`run-loop-epic <N>`, controllo: leggi `<percorso della skill>` e `<file di stato>`, poi fai il
controllo.» Il cron vive solo finché è aperta questa sessione: se si chiude, si riprende
rilanciando la skill (§0).

A ogni controllo:

1. **Programma subito il controllo dopo**, prima di tutto il resto: un giro che fallisce a metà non
   deve fermare la sorveglianza. Scrivi l'id del cron nel file di stato.
2. Leggi il file di stato.
3. `bmad-loop status --json` e la coda di `.bmad-loop/runs/<run>/journal.jsonl` (`tail -20 | cut
   -c1-240`). Se una sessione dura a lungo:
   `git -C .bmad-loop/runs/<run>/worktrees/<storia> log --oneline -3` e `status --short | wc -l`,
   per capire se lavora.
4. Secondo lo stato:
   - `running`: il report, e basta;
   - `paused`: il §4;
   - una storia in attesa dell'utente (`bmad-loop confirm --list`): fermata (§6);
   - `finished`: il §5;
   - `crashed`, `interrupted`, `unknown`: fermata (§6).
5. **Il report**, al massimo cinque righe: storia e fase (dev, verify, review ×n), storie chiuse su
   totale, token, avvisi, scelte prese da te dall'ultimo controllo. Niente altro.
6. Aggiorna il file di stato.

## 4 — I blocchi

**Mai `bmad-loop resume`** su una run in pausa per un'escalation: salta la storia escalata e passa
alla successiva, e dopo `resolve` rifiuta («not paused at an escalation»). Si usa `resolve`. Leggi il
motivo nel `run-paused` del journal e l'Auto Run Result dello spec, poi:

- **Codice buono, mancano review o verifiche** (per esempio il tetto di sessione):
  `bmad-loop resolve <run> --story <key> --reverify`. Tiene il lavoro e rifà verify e review.
- **Guasto d'ambiente** (database, probe, servizio locale): sistemalo, poi `--reverify`. Se non lo
  sai sistemare, fermata.
- **Limite d'uso del piano**: `bmad-loop resolve <run> --at-reset` in una sessione tmux; aspetta il
  reset e riprende da solo. Se rifiuta perché il credito è finito, fermata.
- **Dubbio sullo spec o scelta di prodotto**: il criterio qui sotto. Se è chiara, decidi, scrivi il
  record, poi `bmad-loop resolve <run>` in tmux: la sessione interattiva fa la domanda, rispondi
  con `tmux send-keys` (Enter sulla voce, o il testo), poi `/exit` e `y` per riarmare e riprendere.
  Se è ambigua, fermata.
- Un `resolve` senza flag rifà la storia da zero: solo se lo spec era sbagliato.
- Una **storia rinviata** non ferma la run: segnala nel file di stato, la riprende il §5.

Per aspettare un cambio in una sessione tmux, un ciclo `until` su `tmux capture-pane` lanciato in
background, che esce quando compare il testo atteso: mai `sleep` in primo piano.

### Come decidi

**Decidi tu** quando una regola scritta del repo copre la scelta (citala), o quando, letti spec,
architettura e decisioni già prese, un'opzione è chiaramente la migliore e la scelta si rovescia con
poco.

**È dell'utente** quando la scelta cambia cosa fa il prodotto per chi lo usa, il perimetro
dell'epic, dati veri, sicurezza o permessi; quando non si rovescia (migrazioni su dati esistenti,
cose che escono dal repo); quando le opzioni si equivalgono e conta una preferenza o un fatto che sa
solo lui; quando va contro una regola o una decisione scritta; quando supera il tetto di costo.
**Nel dubbio, è dell'utente.**

**Prima di agire, scrivi il record** nel file di stato: la domanda, per ogni opzione un pro e un
contro in una riga, la scelta, il perché (se un'opzione era «consigliata», da chi e perché la segui
o no), e se si rovescia. Il report del controllo la nomina in una riga, il riepilogo finale le
elenca tutte.

## 5 — A run finita

Lo stato è `finished`. Una fase per volta: la successiva parte solo quando la precedente ha finito e
committato. Scrivi la fase nel file di stato prima di cominciarla.

1. **Le storie rinviate.** Se il file di stato ne ha, riprendile una alla volta con
   `bmad-loop resolve <run> --story <key> --reverify` in tmux (crea una run di replay solo per lei),
   sorvegliata come al §3 e con i blocchi del §4.
2. **La retro.** Con una storia rinviata l'epic è incompleta e la run salta la retro di fine run
   (`retro-run-end-skipped` con `epic-incomplete` nel journal). Controlla che sia fatta: in v6
   `epic-<N>-retrospective: done` nello `sprint-status.yaml`, in v7 il file `<slug>-retrospective.md`
   nella cartella dell'epic. Se non c'è, fermata: non lanciarla tu.
3. **Le risposte raccolte al §1**, una alla volta, dopo aver riletto i numeri con `--list`:
   `printf '<chiave>\n' | bmad-loop decisions`.
4. **`/dnz:resolve-epic-retro <N>`** in tmux:
   `tmux new-session -d -s close-epic<N> -c "$PWD" 'claude "/dnz:resolve-epic-retro <N>"'`.
   **L'utente di quella sessione sei tu**, con il mandato: alle sue domande rispondi col criterio
   del §4 (le ambigue le porti all'utente in un messaggio solo, poi rispondi); all'elenco del
   registro dai l'ok sulle voci nuove, le `seen-again:` e le chiusure; al **non-lavoro** rispondi
   «non adesso» e lo metti nel riepilogo, perché vuole l'ok dell'utente. Se la sessione chiede un
   permesso per un comando fuori dal mandato, fermata. Quando ha committato, `/exit`.
5. **`/dnz:deferred-sweep-epic <N>`**, allo stesso modo. Alle tre liste dai l'ok se il costo atteso
   sta sotto il tetto, altrimenti fermata; il non-lavoro come sopra; alle decisioni il criterio del
   §4. Il **giro che costruisce** lo lanci tu, come la skill permette all'utente: dille che lo
   lanci tu, avvialo in una sessione tmux, sorveglialo come al §3 con i blocchi del §4, poi dille
   che è finito perché faccia il suo §6.
6. **`/dnz:squash-story`**, in tmux. Si squasha l'epic appena chiusa, più le epic precedenti dello
   stesso branch rimaste non squashate (`git log --format='%h %s' <default>..HEAD | grep -E 'via
   bmad-loop|Merge bmad-loop'`); quelle già squashate non si toccano. Il **raggruppamento è
   dell'utente**: mandagli il piano con una notifica (`PushNotification`, se lo strumento c'è) e
   aspetta. Nello stesso messaggio chiedi se pushare: senza un sì, alla domanda del push della skill
   rispondi di no.
7. **Riepilogo**: storie chiuse, token, scelte prese da te (dal file di stato, una riga ciascuna),
   rinvii chiusi e aperti, il non-lavoro proposto da approvare, decisioni ancora aperte, cosa resta
   prima del merge (voci «prima del merge», chiusura dell'epic sulla board se il repo lo fa a mano).
8. **Chiudi**: `CronDelete` del controllo programmato, chiudi le sessioni tmux che hai aperto tu,
   togli il file di stato, una `PushNotification` di una riga («epic <N> chiusa: …»).

## 6 — Fermata

Ci si ferma su: una scelta ambigua; un guasto che non sai sistemare; credito finito; una run
`crashed`, `interrupted` o `unknown`; una storia in attesa di un passo dell'utente; la retro che
manca; un costo oltre il tetto; un permesso fuori dal mandato.

- La run resta com'è: in pausa è già ferma. Non fermare processi che non hai lanciato tu.
- `CronDelete` del controllo programmato, poi scrivi nel file di stato fase e motivo.
- Una `PushNotification` di una riga, con ciò su cui l'utente deve agire («epic <N> ferma: la 36.4
  chiede se …»). Se lo strumento non c'è, basta il messaggio.
- All'utente: cosa è successo, le opzioni con pro e contro, la tua raccomandazione.

Alla risposta, riprendi da dove eri e riprogramma il controllo. Notifiche, solo queste due: fermata
e fine.

## Non fare

- Merge sul branch di default, push o release senza un sì esplicito dell'utente.
- Scrivere a mano il registro dei rinvii, epic, storie o la board: li cambiano le skill che li
  possiedono. Toccare il branch mentre una run o uno sweep girano.
- Cambiare `.bmad-loop/policy.toml`: lo proponi all'utente.
- Lasciare un `story …: implemented and reviewed via bmad-loop` o un `Merge bmad-loop/…` fino al
  merge: li riscrive lo squash.
