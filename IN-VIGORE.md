# In vigore: cosa vale adesso

Le scelte ancora valide, una riga ciascuna, con la data della voce di `DECISIONI.md` che ne dà il
perché. Il registro racconta e cresce soltanto; questo file si riscrive.

- Una decisione che ne supera un'altra **sostituisce** la riga: la storia resta nel registro.
- Massimo 1.500 parole. Ciò che il `CLAUDE.md` dice già non si ripete.
- Una riga qui non basta per cambiare una skill: prima si leggono per intero le voci della sua area,
  in ordine di data, perché molte rovesciano solo in parte le precedenti.

## Tutto il plugin

Voci: 2026-09-16, 09-22, 09-25, 09-28, 10-02, 11-02, 11-10, 12-22.

- Un canale di distribuzione solo, il plugin; niente script di sync né copie parallele (09-25).
- Skill in `skills/<nome>/SKILL.md`, non comandi (09-25).
- Il modello può avviare le skill senza azioni irreversibili; il freno sono le loro conferme (11-02, 11-10).
- La `description` è l'unico testo che ogni sessione vede: corta, e dice anche cosa la skill non fa
  (11-02, 11-23, 12-17).
- Rinominare o togliere una skill è `feat!` e versione maggiore (11-02, 12-19).
- Niente tag né changelog per questo repo: la storia è nel registro (10-02).
- Uno script entra in una skill solo se c'è un lavoro che a occhio si sbaglia (09-28, 11-21).
- Una regola nata in un repo solo resta nel `CLAUDE.md` di quel repo (12-14, 12-16).
- L'attribuzione nei commit la spegne `"attribution": false` nelle impostazioni, non il plugin (11-06).
- Il registro non si legge tutto all'avvio: questo file e gli «Aperti», poi le voci dell'area (12-22).

## `commit` e `create-branch`

Voci: 2026-09-16 (provenienza), 11-06.

- Provenienza a quattro livelli: story, ticket, epic, niente. Non si inventa e non si chiede (09-16, 11-06).
- Lo scope è l'area dei file toccati; subject entro 72 caratteri; il ticket dell'epic sta sul merge (11-06).
- `create-branch` avvisa se il branch nasce sopra merge non pushati (11-06).

## `merge`

Voci: 2026-09-16, 09-22, 09-25, 10-03, 11-06, 11-10.

- Non pusha da sé: chiede fra push, release e fermarsi (09-25). Non cancella il branch (09-16).
- Il ticket va a Done anche se il merge è ancora solo locale (09-16).
- Resta separata da `squash-story`, e si ferma se trova commit di impalcatura (09-22).
- Il branch non si rinomina: se il nome è muto, il messaggio di merge descrive il lavoro (09-25).
- Toglie il tag di salvataggio dello squash subito dopo il merge, se l'albero è nella history (10-03).

## `squash-story`

Voci: 2026-09-16, 09-22, 09-25, 10-03, 10-04, 11-06, 11-10, 12-14.

- Si ri-partisce l'albero finale per gruppi di file; i fix di review entrano nel gruppo a cui
  appartengono, non restano separati (09-25, rovescia il 09-22).
- Il raggruppamento lo conferma l'utente (09-25). Con commenti di riga aperti ci si ferma (09-16).
- Branch già diviso per argomento: si ferma, non c'è niente da guadagnare (10-03).
- Le correzioni non committate del branch diventano un commit provvisorio, prima del tag (10-04).
- Niente `[skip ci]`: la CI riparte ed è ridondante (09-25). La suite dopo il gate resta (10-03).

## `release`

Voci: 2026-09-16, 10-03, 10-04, 11-06, 12-11.

- È il punto in cui il lavoro diventa pubblico: il default locale avanti è la norma (09-16).
- Vince lo strumento del repo, poi le release passate; se non c'è niente fa la prima release e ne
  scrive la procedura nel `CLAUDE.md` del repo (10-04).
- Changelog di default: solo le Novità per gli utenti; quello tecnico non si crea da zero (10-04).
- Novità: una riga, solo ciò che l'utente vede; possono restare vuote (09-16).
- `--follow-tags`, mai `--tags` (10-04).
- Pulizia dei branch dopo il tag: mergiati con una conferma sola, fermi da 60 giorni uno per uno
  (09-16). I branch di ambiente si escludono dentro i comandi (12-11).

## Registro dei rinvii

Voci comuni a `deferred-triage`, `deferred-sweep-epic` e `resolve-epic-retro`: 2026-09-22, 09-28,
10-06, 11-02, 11-21 (due), 11-23 (due), 12-14 (quattro), 12-16, 12-17.

- L'obiettivo è un formato solo, quello di `bmad-loop` (10-06).
- Chiusura parziale e non-lavoro: `decision: <data> keep-open`, con `status: open` (10-06).
- Si archivia solo con `bmad-loop sweep --archive`, mai a mano (10-06).
- Chiudere una voce risolta non chiede un ok a parte; segnare il non-lavoro sì (12-17).

**`deferred-triage`**

- Triage di tutto il registro, resta autonomo dallo sweep: scrive il piano (10-06, 12-16).
- Uno script che non vede le voci è uno stop, non un ripiego sul mondo B (09-28).

**`deferred-sweep-epic`**

- Tre liste confermate dall'utente: dentro, fuori, non-lavoro (11-21, 12-16).
- Prima un giro di sole domande, poi un solo giro che costruisce; mai senza `--only` (11-21).
- L'agente risponde da solo solo con una regola scritta (11-21).
- Le voci nate durante il giro non si inseguono; quelle di una storia futura restano aperte finché
  la storia non è costruita (11-21, 11-23).
- Il responsabile dell'azione è il primo indizio per dentro o fuori, la gravità `low` no (11-23, 12-14).

**`resolve-epic-retro`**

- Il confine con lo sweep è «sta nel registro o no» (11-23).
- Scrive nel registro in v6 e v7 ciò che `bmad-loop` non copia; i doppioni prendono `seen-again:` (12-14).
- Ciò che ferma i giri automatici diventa una storia, non un rinvio (12-14).
- I consigli per le storie future passano dallo strumento di BMAD, nella conversazione principale (11-23, 12-14).

## `run-loop-epic`

Voci: 2026-12-21.

- L'autonomia sta solo qui, sotto un mandato dato una volta; le skill di chiusura non cambiano.
- Decide con una regola scritta o un'opzione chiaramente migliore e reversibile; nel dubbio è
  dell'utente. Pro e contro si scrivono prima di agire.
- Stato in `.git`; cron one-shot riprogrammato per primo a ogni controllo.

## `health-check`

Voci: 2026-12-19 (due). Quelle su `audit` (09-22, 09-25) sono storia: la skill è uscita.

- Guarda tutto il repo e si lega a un evento (modulo, iniziativa, cambio di architettura), non al calendario.
- Lancia i comandi di verifica che il repo ha già, ma non installa; i problemi gravi li rilegge la
  sessione principale.
- Il report è una fotografia con una tabella di stato, non un diario dei fix.
- Ciò che ha già una voce nel registro dei rinvii si cita, non si ricopia.

## `journal`

Voci: 2026-09-22, 10-27, 12-20.

- Tetto di 20 righe o 300 parole a voce; l'hook sta nel frontmatter della skill, non nel plugin (10-27).
- Un diario per tema, deciso con l'utente (10-27).
- Le cose aperte stanno in `open-items.md`, che non tiene storia; lo stato del lavoro non va in memoria (12-20).
- Diario e aperti non si toccano mentre un giro automatico lavora sullo stesso ramo (12-20).

## `create-ticket-linear`, `superplane`, `ui-check`

Voci: 2026-11-02 (`create-ticket-linear`), 11-18 (`superplane`), 09-22 (`ui-check`).

- L'etichetta che fa partire un'automazione la mette l'utente (11-02).
- Un ticket in attesa di un altro ha sempre la relazione «bloccato da» (11-02).
- Un ticket con `agents` e senza task vivo è bloccato, e lo sblocca la sessione di `admin`; ogni
  errore di `sp` ferma la skill (11-18).
- `ui-check` non allega binari via `gh` e non mette screenshot in un branch vero (09-22).

## `twenty`

Voci: 2026-12-22 (`twenty`).

- Parte da sola, ma scrive solo dopo l'ok su un riepilogo unico.
- Scrive ciò che può il ruolo `Agents`: note, attività, allegati. Il resto è un testo per `clients`.
- La chiave è quella dell'MCP, letta da file; `TWENTY_API_KEY` non si usa, su rings è Admin.
- Istanza e identificativo del campo file stanno nello script: sono fatti di Twenty, non di un repo.

## Il mod (la card)

Voci: 2026-10-06 (`cache-clock`), 10-07.

- Sta dentro `dnz`, senza dipendere da altri plugin; `cache-clock` è tolta (10-07).
- La cache è una stima: invio dell'ultima richiesta più un'ora (10-06).
