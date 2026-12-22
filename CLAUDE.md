# dnz

Plugin Claude Code con quindici skill `/dnz:*` (`commit`, `create-branch`, `merge`, `release`,
`squash-story`, `deferred-triage`, `run-loop-epic`, `resolve-epic-retro`, `deferred-sweep-epic`, `health-check`, `ui-check`, `journal`,
`create-ticket-linear`, `superplane`, `twenty`), in
`skills/<nome>/SKILL.md`, e un mod che disegna una card sopra il prompt (`hooks/`, vedi sotto). Il
repo è anche il marketplace che li distribuisce: `github.com/madnz8/dnz` (privato). Si lavora **solo da qui**, non più da `~/admin` (oggi `~/agents/admin`).

## Prima di fare qualsiasi cosa

1. Leggi `IN-VIGORE.md` per intero: le scelte che valgono adesso, per skill, con la data della voce che
   ne dà il perché.
2. Leggi gli «Aperti», in fondo a `DECISIONI.md`: `sed -n '/^## Aperti/,$p' DECISIONI.md`.

`DECISIONI.md` è il registro di ogni scelta, comprese quelle poi rovesciate, e **non si legge tutto a
ogni sessione**. Prima di cambiare una skill o il mod, però, leggi per intero **tutte** le voci della
sua area, in ordine di data: le date sono in `IN-VIGORE.md`, i titoli li dà `grep -n '^##' DECISIONI.md`.
Molte voci rovesciano solo in parte le precedenti, quindi l'ultima da sola non basta.

Non rifare una scelta che ha già un perché. Se la rovesci, aggiungi al registro una voce datata che
dice cosa cambia e perché, senza cancellare la vecchia, e **sostituisci** la riga in `IN-VIGORE.md`
nello stesso commit.

## Come sono scritte le skill

- Sono **generiche**: rilevano i fatti del repo al §0 («Orientati») invece di contenerli. I fatti
  di un singolo repo stanno nel `CLAUDE.md` di quel repo, mai qui.
- Il tracker (Linear, Jira, GitHub Issues) è una casistica, non un prerequisito: il passo che lo usa
  si salta senza rumore e non si inventano ticket. Ogni skill revisionata dichiara in `DECISIONI.md`
  se nomina Linear. L'eccezione è `create-ticket-linear`, dove il ticket è lo scopo: senza Linear si
  ferma.
- `disable-model-invocation: true` su `release` (rilascia) e `run-loop-epic` (avvia ore di lavoro e
  milioni di token): partono solo se le digiti. Le altre tredici restano invocabili dal modello. `merge` e `squash-story` lo erano di meno fino al 2026-11-10:
  ora partono anche da sole, e le loro fermate interne (conferma dei gruppi, domanda su come chiudere,
  ticket coperto in parte, commenti di riga aperti) restano il freno. `create-ticket-linear` scrive su
  Linear solo dopo l'ok dell'utente; `create-branch` non pusha; `superplane` legge e basta (`sp`, solo
  su rings); `health-check` lancia i subagent solo dopo l'ok su perimetro e costo; `deferred-sweep-epic` lancia lo sweep solo dopo l'ok sugli id e sul costo, e segna il
  non-lavoro nel registro solo dopo l'ok; `resolve-epic-retro` cambia le storie solo con lo strumento
  di BMAD (v6 `bmad-correct-course` su `epics.md`, v7 la PO `bmad-agent-po`), dopo le risposte
  dell'utente, e scrive nel registro dei rinvii (voci nuove, righe `seen-again:`, chiusure e
  non-lavoro delle voci che la retro risolve) solo dopo l'ok.
- **Chi risolve o verifica una voce del registro la chiude**, nello stesso cambio, invece di passarla
  a `deferred-triage`, che resta il triage periodico di tutto il registro. Vale anche per una sessione
  qualunque, non solo per le skill; il non-lavoro, che è una scelta, solo dopo l'ok dell'utente. Si scrive solo ciò che il
  formato di `bmad-loop` prevede (`status: done` + `resolution:`, `decision:`, `seen-again:`, o la
  marcatura che l'intestazione del registro definisce); il resto della voce non si tocca.
- `resolve-epic-retro`, `deferred-sweep-epic`, `deferred-triage` e `squash-story` valgono per BMAD v6
  e v7: il §0 riconosce la versione e da lì sa dove stanno report della retro, storie e registro; se
  non ne riconosce nessuna si ferma.
- `run-loop-epic` è l'orchestratore di un'epic: lancia `bmad-loop run` in tmux, controlla ogni 55
  minuti con un cron one-shot, e a run finita fa girare `resolve-epic-retro`, `deferred-sweep-epic`
  e `squash-story` in sessioni tmux di cui è lui l'utente. Decide da solo le scelte chiare, con un
  record nel file di stato (dentro `.git`), sotto un mandato che l'utente dà una volta al §1; le due
  skill di chiusura non cambiano e, lanciate a mano, chiedono come prima. Restano dell'utente le
  scelte ambigue, lo squash, ogni push e il non-lavoro.
- `health-check` è la valutazione rara di tutto il repo (architettura, nuovi moduli, stati di storie
  ed epiche contro git, `CLAUDE.md`). È sola analisi: crea solo il report e la proposta di
  `CLAUDE.md`, non committa, e senza BMAD o senza database salta quelle aree invece di fermarsi. Ha
  preso il posto di `audit`, tolta il 2026-12-19.
- `twenty` porta nel CRM il materiale sui clienti: scrive note, attività e allegati, solo dopo l'ok su
  un riepilogo; scheda, persone, aziende e opportunità le prepara per l'agente `clients`. Ha uno script,
  `attach_file.py`, che carica e verifica i file. Si prova con `python3 skills/twenty/attach_file.test.py`.
- `commit` è la fonte unica delle convenzioni dei messaggi: `merge`, `squash-story` e
  `deferred-triage` rimandano lì invece di ripeterle. Una regola sui messaggi si cambia in `commit`.
- `journal` è l'unica skill con un hook nel frontmatter: `check-entry.sh` (PostToolUse su `Write|Edit`)
  misura la voce aperta del diario. Si prova con `bash skills/journal/check-entry.test.sh`. Un hook di
  skill si registra quando la skill viene invocata, regge a `/compact` ma non a `claude --resume`.
- `deferred-sweep-epic` ha uno script, `select_deferred.py`, che sceglie le voci di un'epic e dice quali azioni della retro mancano nel registro; la skill
  lo richiama con `${CLAUDE_SKILL_DIR}`. Si prova con
  `python3 skills/deferred-sweep-epic/select_deferred.test.py`.
- Il prefisso `dnz:` lo dà il plugin, non la cartella: una skill copiata in `.claude/skills/merge/`
  si chiamerebbe `/merge`.

## I repo che usano le skill

I repo stanno in tre posti: `~/projects/` (`subtxt`, `frames`), `~/projects/clients/`
(`atala-portal`, `perimetro`, `tempio-portal`, `tempio-portal-letture`) e `~/agents/` (`admin`:
agenti speciali, non progetti, ma repo GitHub anche loro). `lifehacker`, `lead-generation` e
`trasformazione.ai-homepage` su questa macchina non ci sono. **Da qui si leggono per censire, non ci si scrive.** Ogni modifica a
un altro repo si fa dalla sessione di quel repo, con un prompt che prepara l'utente: quindi qui si
scrive il prompt (`MIGRAZIONE.md`), non la modifica.

`deferred-triage` è l'unica skill con tre mondi, e il §0 decide quale (il formato si controlla **prima**
dello script). L'obiettivo è arrivare a uno solo, il C: vedi `DECISIONI.md`, 2026-10-06.

- **mondo C**: voci `### DW-<n>:` nel formato di `bmad-loop`, cioè perimetro. Si chiude con
  `status: done <data>` + `resolution:`; si archivia con `bmad-loop sweep --archive`.
- **mondo A**: c'è `auto-bmad` con `deferred_ledger.py` (atala, in via di spegnimento; lifehacker
  forse). In atala (1761 righe) e lifehacker (963 righe) le due copie **divergono**: quella di
  lifehacker non capisce le voci `source_spec`. «Ho trovato lo script» non basta, la prova è un
  conteggio (`plan` contro `grep`).
- **mondo B**: BMAD senza auto-bmad né `bmad-loop`, cioè subtxt. Il registro è una casella di
  posta, senza parser né archivio; il marcatore è una riga `esito:`. **Non ci è ancora stato fatto
  un giro vero.**

## Il mod: la card sopra il prompt

Oltre alle skill, `dnz` ha un **mod** (modulo a hook): una card sopra il prompt con modello e effort,
contesto, limiti 5h / 7d, directory · branch · costo e il tempo stimato alla scadenza della cache. Sta in
`hooks/` (`hooks.json` → `register.tsx`; `format.ts` è la parte pura, con i test) e `types/index.d.ts`.
Ripreso nella forma da statuspane (MIT), ma **non è un fork** e non dipende da nessun altro plugin; se
statuspane resta attivo ci sono due card. Si prova con `claude plugin validate .` e `claude plugin test .`,
e si vede davvero con `claude --plugin-dir .` (la riga `cache` compare dopo la prima risposta).
Regole della sandbox che costano un giro a chi non le sa: una funzione che riceve `$` sta al livello alto
del file; lo stato condiviso va dichiarato in `types/index.d.ts` e nominato in `plugin.json`; **niente
sequenze `\uXXXX` nel testo scritto**, arrivano già convertite e possono rompere una regex. Il perché e i
limiti stanno in `DECISIONI.md`, 2026-10-06 e 2026-10-07 (la seconda rovescia la prima: niente più
`cache-clock`).

## Installazione e distribuzione

- In `~/agents/admin` (prima `~/admin`) il plugin è installato con `scope=project`.
- **Claude web non vede i plugin** (provato il 2026-09-28). Solo i file committati in un repo
  arrivano al web; la scelta fra le tre strade è aperta in `DECISIONI.md`.
- **Pubblicare** = commit, push, poi `/plugin update dnz` nei repo. Alza la versione in
  `.claude-plugin/plugin.json` **e** `.claude-plugin/marketplace.json` (devono coincidere) quando
  cambia il comportamento di una skill o del mod; per un ritocco di sola documentazione no.

## GateGuard

È attivo. Il primo `Bash` e la prima modifica di ogni file chiedono di presentare i fatti: scrivili
in chiaro e riprova. Legge **anche dentro gli heredoc**: un file che documenta comandi distruttivi
(`rm -f`, cancellazione di branch) si scrive col tool di scrittura file, non con `cat <<EOF`.

## Convenzioni

- Testo delle skill e commit in italiano. Formato dei commit: `tipo(area): descrizione`
  (`feat(deferred): …`, `docs: …`, `feat!:` per un cambio di formato che rompe).
- **Qui si committa direttamente su `main`**, anche per le skill e il mod: è l'eccezione al default di
  `/dnz:commit` §6 («sul default solo documenti»), ed è come il repo ha sempre lavorato.
- Ogni modifica di comportamento a una skill va registrata in `DECISIONI.md` con data e ragione,
  e `IN-VIGORE.md` va aggiornato, nello stesso commit.
