---
name: resolve-epic-retro
description: "Chiude la retrospettiva di un'epic BMAD finita, prima dello sweep dei rinvii: prende dal report della retro ciò che lo sweep non vedrà, ti fa le domande aperte in un messaggio solo e porta i consigli per le storie future nelle storie, con chi in BMAD le modifica. Vale per BMAD v6 e v7. Usala a fine epic, con il numero dell'epic, prima di /dnz:deferred-sweep-epic. Non scrive codice e non cambia a mano epic e storie."
---

# dnz:resolve-epic-retro

Il **report della retro** lo legge solo chi lo apre. Lo **sweep dei rinvii**
(`/dnz:deferred-sweep-epic`) vede solo ciò che sta nel **registro dei rinvii**. Questa skill fa in
modo che niente del report resti indietro: le domande aperte arrivano all'utente, i consigli per una
storia futura arrivano a quella storia, e il lavoro rinviato arriva nel registro. Va lanciata prima
dello sweep.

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
| come le azioni della retro entrano nel registro | le copia `bmad-loop` dalla board (`action_items:` con un `id`) all'inizio di uno sweep | **nessuno lo fa da sé**: le porta questa skill, al §3 |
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

Leggi il report per intero; le sezioni hanno nomi in inglese o in italiano: «Open questions» /
«Domande aperte», «Action items» / «Azioni», «Findings» / «Rilievi», «Acceptance verdict» /
«Verdetto di accettazione».

**Parti dal responsabile.** La retro dà a ogni azione, e spesso a ogni domanda, un responsabile o
una destinazione: di solito una colonna («Chi», «Owner», «Per chi»), a volte scritto nel testo. È
il primo indizio di dove va la cosa: una persona (l'utente) → un suo passo o una domanda; la PO o
«ticket» → le storie (§4); «ciclo di sviluppo», «codice», «registro dei rinvii» o lo sweep → il
registro. È un indizio, non una regola: se manca, è vago o contraddice il testo dell'azione, decidi
dal testo, e al §2 dici dove ti sei scostato dalla retro.

Dividi ogni cosa in uno di questi gruppi:

- **Già nel registro, o ci arriverà da sola.** In v6: ogni azione che nella board ha un `id`
  (`epic-N-retro-item-…`), perché la copia `bmad-loop`; e ogni domanda aperta che coincide con una di
  quelle azioni, perché ti arriverà dallo sweep. In v7 questo gruppo contiene solo ciò che il
  registro ha già (cerca il titolo e la retro nell'`origin:` e nella `source_spec:`): niente ci
  arriva da solo.
- **Lavoro rinviato sul codice**, che non è già nel registro: in v6 i finding rinviati (marcati
  «rinviare», «da registrare») che nessuna azione nomina; in v7 anche ogni azione della retro che
  chiede lavoro sul codice, sui test o sui controlli. Va nel registro (§3).
- **Domande aperte**, che nessuna voce del registro o azione con `id` copre (§2).
- **Consigli per una storia futura** («nella 37.1 fai attenzione a X», «rinviare all'Epic 15») e
  modifiche a un'epic («allineare l'epic a quello che è stato deciso») (§4).
- **Passi dell'utente**: rilasci, prove sul sistema vero, impostazioni (§5).
- In v6, **le azioni senza `id`** nella board: `bmad-loop` non le copia mai. Ognuna va in uno dei
  gruppi qui sopra.

## 2 — Le domande, in un messaggio solo

Prima togli quelle che hanno già una risposta scritta: una regola del `CLAUDE.md`, una decisione
già presa, un criterio che l'epic o la storia contiene già. Per quelle rispondi tu, e al §5 dici con
quale regola. Senza una regola scritta, non rispondi tu.

Le altre all'utente, **in un messaggio solo**, in parole semplici: per ciascuna cosa si decide, le
opzioni, e il tuo consiglio con il perché. Nello stesso messaggio:

- l'elenco del **lavoro rinviato** che porteresti nel registro (§3), una riga per voce, con la
  gravità che proponi;
- i **consigli per le storie** (§4): per ciascuno quale storia e quale criterio.

## 3 — Il lavoro rinviato nel registro (solo v7)

In v6 si salta: le azioni con `id` le copia `bmad-loop`, e il resto non va nel registro da questa
skill.

In v7 nessuno strumento lo fa, e senza questo passo lo sweep non vede la retro. Dopo l'ok
dell'utente sull'elenco del §2, **aggiungi** in fondo al registro una voce per ciascuna, nel formato
che il registro dichiara (`deferred-work-format.md` della skill `bmad-loop-sweep`; leggilo prima):

```markdown
### DW-<il numero più alto nel registro + 1>: <titolo su una riga>

origin: retro action item <slug> <id dell'azione nel report, per esempio A3>, <data di oggi>
location: <file:riga o componente, oppure n/a>
source_spec: `tickets/<slug>/<slug>-retrospective.md`
severity: <critical | high | medium | low>
reason: <perché è rinviata e da dove viene nel report, una riga>; owner <il responsabile nella retro>
status: open
```

- **Prima il controllo dei doppioni**, come dice il formato: se una voce dice già la stessa cosa,
  non ne aggiungi un'altra.
- **Ogni campo su una riga sola.** Non toccare le voci che ci sono già.
- Dopo, `bmad-loop validate --project .` (se `bmad-loop` c'è) deve uscire con 0.

## 4 — Le storie, con chi in BMAD le modifica

I consigli per una storia futura, le modifiche a un'epic e le risposte del §2 che cambiano un
criterio entrano nelle storie **solo** attraverso lo strumento di BMAD:

- **v6:** `bmad-correct-course`, che le porta in `epics.md` come criteri di accettazione;
- **v7:** la PO, `bmad-agent-po` (Sofia), che cambia ticket e file delle storie («this changed,
  what now»).

Lancialo **nella conversazione principale**, mai in un subagent: è interattivo, e un subagent non
può rispondere ai suoi menu. Dagli l'elenco delle modifiche (storia o epic, criterio, da dove viene
nel report) e lascia all'utente le sue domande.

## 5 — Riassunto

- **Deciso:** le risposte dell'utente, e quelle date da te con la regola usata.
- **Entrato nel registro** (v7): gli id nuovi, con il titolo.
- **Entrato nelle storie:** storia e criterio, per ciascuna modifica.
- **Allo sweep:** il comando dopo, `/dnz:deferred-sweep-epic N`; in v6 anche le azioni con `id`.
- **A te:** i passi che nessuna skill fa, come le impostazioni del loop (`.bmad-loop/policy.toml`) e
  i passi prima del merge (CI, prove sul sistema vero), più le azioni che non sono domande, lavoro
  rinviato né storie future.

## Non fare

- Non scrivere codice e non lanciare giri di `bmad-loop`.
- Non scrivere nella board, nel report né negli altri artefatti di BMAD. Nel registro dei rinvii
  scrivi solo in v7, solo al §3, solo voci nuove e solo dopo l'ok dell'utente.
- Non cambiare a mano epic e storie: in v6 `epics.md` cambia solo con `bmad-correct-course`, in v7
  ticket e storie li cambia la PO (`bmad-agent-po`).
- Non toccare `.bmad-loop/policy.toml`: lo dici all'utente.
- Non usare `bmad-customize`.
