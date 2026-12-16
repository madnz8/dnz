---
name: resolve-epic-retro
description: "Chiude la retrospettiva di un'epic BMAD finita, prima dello sweep dei rinvii: porta il lavoro rinviato nel registro, ti fa le domande aperte in un messaggio solo e manda i consigli per le storie future a chi le modifica. Usala a fine epic, con il numero dell'epic, prima di /dnz:deferred-sweep-epic. Non scrive codice e non cambia a mano epic e storie."
---

# dnz:resolve-epic-retro

Il **report della retro** lo legge solo chi lo apre. Lo **sweep dei rinvii**
(`/dnz:deferred-sweep-epic`) vede solo ciò che sta nel **registro dei rinvii**. Questa skill fa in
modo che niente del report resti indietro: le domande arrivano all'utente, i consigli per una storia
futura arrivano a quella storia, e il lavoro rinviato arriva nel registro. Va lanciata prima dello
sweep.

Argomento: il numero dell'epic (`/dnz:resolve-epic-retro 36`).

## 0 — Orientati

**Rileva, non presumere.** Prima la versione di BMAD, perché decide dove stanno tutte le altre cose.

| | BMAD v6 | BMAD v7 |
|---|---|---|
| si riconosce da | `_bmad-output/implementation-artifacts/` con `sprint-status.yaml` | `_bmad-output/initiative-*/tickets/` e `tickets.py` (in `_bmad/*/scripts/` o fra le skill) |
| l'epic N | `epic-N` nella board | l'`[[epic]]` con `id = N` nel `tickets.toml` dell'initiative; da lì lo slug |
| il report della retro | `implementation-artifacts/epic-N-retro-*.md` | `<initiative>/tickets/<slug>/<slug>-retrospective.md` |
| l'elenco delle storie | la board, `sprint-status.yaml` | `tickets.py status <slug>` (il `tickets.toml` dell'epic) |
| il registro dei rinvii | `implementation-artifacts/deferred-work.md` | `<initiative>/deferred-work.md` |
| come le azioni della retro entrano nel registro | `bmad-loop` copia dalla board quelle con un `id`, all'inizio di uno sweep; il resto lo porta questa skill (§3) | **nessuno strumento**: le porta questa skill (§3) |
| chi modifica epic e storie | `bmad-correct-course` (scrive `epics.md`) | la PO, `bmad-agent-po` (Sofia): ticket e file delle storie |

- **Se non riconosci nessuna delle due, fermati e dillo**: non indovinare i percorsi.
- In v7, con più cartelle `initiative-*`, vale quella attiva (`[core] active_initiative` nella
  configurazione di BMAD, di solito `_bmad/custom/config.user.toml`); se non è scritta, chiedi. Con
  una sola initiative, è quella.
- Se il `CLAUDE.md` del repo o la configurazione di BMAD dicono altri percorsi, valgono quelli.
- Se c'è più di un report per la stessa epic (track diversi, retro rifatta), chiedi quale.
- **Chi modifica le storie** deve esserci fra le skill del repo (`.claude/skills/`). Se manca, al §4
  non si porta niente nelle storie: lo dici e lo lasci all'utente.
- **Le regole del repo**: il `CLAUDE.md` e le decisioni già scritte (per esempio un `DECISIONI.md`, o
  una riga `decision:` nel registro). Servono al §2.

## 1 — Leggi il report e separa

Leggi il report **per intero**, tutte le sezioni: azioni, rilievi, domande aperte, decisioni
tecniche, giudizio sull'epic, seguito della retro precedente.

**Parti dal responsabile.** La retro dà a ogni azione, e spesso a ogni domanda, un responsabile o
una destinazione: di solito una colonna («Chi», «Owner», «Per chi»), a volte scritto nel testo. È
il primo indizio di dove va la cosa: una persona (l'utente) → un suo passo o una domanda; la PO o
«ticket» → le storie (§4); «ciclo di sviluppo», «codice», «registro dei rinvii» o lo sweep → il
registro. È un indizio, non una regola: se manca, è vago o contraddice il testo, decidi dal testo, e
al §2 dici dove ti sei scostato dalla retro.

**Togli prima ciò che è già fatto**: le azioni che il report stesso dà per fatte (un giudizio
aggiornato, una storia che le ha già chiuse) o che il codice mostra fatte. Non vanno da nessuna
parte; al §5 le elenchi. Se una di queste ha una voce ancora aperta nel registro, quella voce va
chiusa: è una delle voci da cambiare, qui sotto.

Poi dividi il resto:

- **Prima di tutto, ciò che ferma i giri automatici**: una prova instabile, un controllo che fallisce
  senza colpa della storia. Non va nel registro, anche se ha un `id` nella board o c'è già: lì
  aspetterebbe uno sweep e intanto `bmad-loop` si ferma e rinvia storie giuste. Diventa un punto
  della storia di correzione della retro, o una storia nuova (§4), e al §2 lo mostri per primo. Se
  ha già una voce nel registro, al §5 la indichi da chiudere quando la storia è fatta.
- **Già nel registro, o ci arriverà da sola.** In v6, le azioni che nella board hanno un `id`
  (`epic-N-retro-item-…`), perché le copia `bmad-loop`, e le domande che coincidono con una di
  quelle: arriveranno dallo sweep. In v6 e in v7, ciò che il registro ha già: cerca nel registro **e
  nel suo archivio** (`deferred-work-archive.md`) la stessa `location:` e la stessa sostanza, e l'id
  che la cosa ha nel report (A3, R9…) in qualunque campo, `reason:` compresa.
- **Lavoro rinviato sul codice**, sui test o sui controlli, che non è già nel registro: i rilievi
  rinviati («rinviare», «da registrare»), in v6 le azioni senza `id`, in v7 le azioni per il ciclo di
  sviluppo. Va nel registro (§3).
- **Voci del registro da cambiare**, quando la retro dice che una voce che c'è già è fatta,
  superata o non-lavoro: la chiudi o la segni tu al §3, dopo l'ok (la proponi al §2). Se invece
  chiede di riscriverla (titolo, gravità, testo), è dell'utente: il formato non lo permette. Al §5.
- **Domande**: le domande aperte, e tre decisioni che la retro lascia all'utente: il giudizio
  sull'epic, se aspetta la sua conferma; le decisioni tecniche solo proposte, non approvate; le
  azioni della retro precedente che risultano non fatte o fatte in parte. Al §2.
- **Consigli per una storia futura** («nella 37.1 fai attenzione a X», «rinviare all'Epic 15») e
  modifiche a un'epic («allineare l'epic a quello che è stato deciso»). Al §4.
- **Passi dell'utente**: rilasci, prove sul sistema vero, impostazioni. Al §5.

## 2 — Le domande, in un messaggio solo

Prima togli quelle che hanno già una risposta scritta: una regola del `CLAUDE.md`, una decisione
già presa, un criterio che l'epic o la storia contiene già. Per quelle rispondi tu, e al §5 dici con
quale regola. Senza una regola scritta, non rispondi tu.

Le altre all'utente, **in un messaggio solo**, in parole semplici: per ciascuna cosa si decide, le
opzioni, e il tuo consiglio con il perché. Nello stesso messaggio:

- l'elenco del **lavoro rinviato** che porteresti nel registro (§3), una riga per voce, con la
  gravità che proponi. Una voce che dipende dalla risposta a una domanda la mostri con la sua
  condizione («entra se D1 dice più avanti»);
- le **voci del registro da chiudere o segnare** (§3): id, chiusa o non-lavoro, e il perché dal
  report. Se una ha un `gate:`, dillo: chiuderla sblocca la storia che blocca;
- i **consigli per le storie** (§4): per ciascuno quale storia e quale criterio.

L'utente può approvare solo una parte: al §3 e al §4 va solo quella.

## 3 — Il registro: il lavoro rinviato e le voci risolte

Saltalo se al §2 l'utente non ha approvato né voci nuove né voci da chiudere o segnare.

Senza questo passo lo sweep non lo vede: in v7 nessuno strumento porta la retro nel registro, e in
v6 `bmad-loop` copia solo le azioni con un `id`. Dopo l'ok dell'utente sull'elenco del §2,
**aggiungi** in fondo al registro una voce per ciascuna, nel formato che il registro dichiara
(`deferred-work-format.md` della skill `bmad-loop-sweep`; leggilo prima):

```markdown
### DW-<il numero più alto nel registro e nell'archivio + 1>: <titolo su una riga>

origin: retro <epic> <id nel report, per esempio A3 o R9>, <data di oggi>
location: <file:riga o componente, oppure n/a>
source_spec: `<il report>`
severity: <critical | high | medium | low>
reason: <perché è rinviata e da dove viene nel report, una riga>; owner <responsabile>
status: open
```

- **`<epic>`**: in v6 `epic-N`, in v7 lo slug. **`<il report>`**: in v6 il percorso dalla radice del
  repo, in v7 quello dalla cartella dell'initiative (`tickets/<slug>/<slug>-retrospective.md`).
- **`owner`**: il responsabile della retro se è una persona o il ciclo di sviluppo. Se la retro nomina
  uno strumento (lo sweep, il registro) o niente, scrivi `owner ciclo di sviluppo` per il lavoro sul
  codice; altrimenti togli `; owner …`.
- **Un doppione** (§1) non diventa una voce nuova: alla voce che c'è aggiungi solo, sotto il suo
  `status:`, la riga `seen-again: <data di oggi> (retro <epic> <id nel report>)`, come vuole il
  formato. Nient'altro della voce si tocca.
- **Una voce che la retro risolve** (§1), dopo l'ok:
  - **fatta o superata**: `status: open` diventa `status: done <data di oggi>`, e subito sotto
    aggiungi `resolution: <cosa, in una riga> (retro <epic> <id nel report>)`;
  - **non-lavoro**: resta `status: open`, e sotto lo `status:` (dopo le righe `decision:` che ha già)
    prende la marcatura del non-lavoro che l'intestazione del registro definisce, se ne definisce
    una (per esempio `non-work: <perché>`), altrimenti
    `decision: <data di oggi> keep-open — non-lavoro: <perché> (retro <epic> <id nel report>)`.

  Come per i doppioni, **nient'altro si tocca**: `gate:`, `origin:`, `source_spec:`, `severity:`,
  `location:`, `reason:`, titolo e id restano come sono.
- **Ogni campo su una riga sola.**

Poi controlla e chiudi:

1. Rilancia lo script dello sweep sull'epic (`select_deferred.py` di `/dnz:deferred-sweep-epic`, §2):
   ogni voce nuova deve comparire fra le certe, segnata `[retro]`; quelle chiuse non ci sono più;
   quelle segnate hanno `[decision: …]` o `[non-work: …]`. Se una non torna, la forma è sbagliata:
   correggila prima di andare avanti.
2. **Committa il registro**, un commit solo, con le convenzioni di `/dnz:commit`. Lo sweep e
   `bmad-loop validate` vogliono l'albero pulito.
3. `bmad-loop validate --project .` (se `bmad-loop` c'è) deve uscire con 0.

## 4 — Le storie, con chi in BMAD le modifica

I consigli per una storia futura, le modifiche a un'epic e le risposte del §2 che cambiano un
criterio entrano nelle storie **solo** attraverso lo strumento di BMAD:

- **v6:** `bmad-correct-course`, che le porta in `epics.md` come criteri di accettazione;
- **v7:** la PO, `bmad-agent-po` (Sofia), che cambia ticket e file delle storie («this changed,
  what now»).

Lancialo **nella conversazione principale**, mai in un subagent: è interattivo, e un subagent non
può rispondere ai suoi menu. Dagli l'elenco delle modifiche approvate (storia o epic, criterio, da
dove viene nel report) e lascia all'utente le sue domande.

## 5 — Riassunto

- **Deciso:** le risposte dell'utente, e quelle date da te con la regola usata. Il giudizio sull'epic
  e le decisioni tecniche approvate non li scrive questa skill: dici dove vanno scritti.
- **Già fatto:** le azioni tolte al §1, con il perché.
- **Nel registro:** gli id nuovi con il titolo, le righe `seen-again:` aggiunte, le voci chiuse o
  segnate come non-lavoro, il commit.
- **Entrato nelle storie:** storia e criterio, per ciascuna modifica.
- **Allo sweep:** il comando dopo, `/dnz:deferred-sweep-epic N`; in v6 anche le azioni con `id`.
- **A te:** i passi che nessuna skill fa (rilasci, prove sul sistema vero, CI, impostazioni del loop
  in `.bmad-loop/policy.toml`) e le voci del registro da riscrivere.

## Non fare

- Non scrivere codice e non lanciare giri di `bmad-loop`.
- Non scrivere nella board, nel report né negli altri artefatti di BMAD. Nel registro dei rinvii
  scrivi solo al §3 e solo dopo l'ok dell'utente: voci nuove, la sola riga `seen-again:` sui
  doppioni, e la chiusura o il segno del non-lavoro sulle voci che la retro risolve. Non riscrivere
  voci.
- Non cambiare a mano epic e storie: in v6 `epics.md` cambia solo con `bmad-correct-course`, in v7
  ticket e storie li cambia la PO (`bmad-agent-po`).
- Non toccare `.bmad-loop/policy.toml`: lo dici all'utente.
- Non usare `bmad-customize`.
