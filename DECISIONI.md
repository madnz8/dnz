# Consolidamento dnz — registro delle decisioni

Staging del consolidamento dei comandi `/dnz:*`, oggi sparsi su 5 sedi (livello utente +
4 repo) in 14 file per 7 comandi distinti. Qui vivono le **versioni canoniche** man mano
che vengono consolidate, e le decisioni prese per arrivarci.

**Il contenitore finale non è ancora deciso.** Le opzioni restano due:

- **plugin locale `dnz`** via marketplace directory (stesso pattern già in uso per ECC in
  `~/.claude/plugins/known_marketplaces.json`) — questo repo diventa il plugin, serve solo
  aggiungere `.claude-plugin/plugin.json` e `marketplace.json`;
- **livello utente** — `commands/*.md` si copia in `~/.claude/commands/dnz/`.

Il layout **piatto** di `commands/` è scelto perché funziona per entrambe: in un plugin
chiamato `dnz`, `commands/merge.md` dà `/dnz:merge`; a livello utente lo stesso file dà
`/dnz:merge` una volta messo in `~/.claude/commands/dnz/`. Una sottocartella `dnz/` qui
dentro romperebbe il caso plugin (`/dnz:dnz:merge`).

## Principi trasversali

Valgono per **tutte** le skill consolidate, non solo per quella in cui sono emersi.

### Ticket: il tracker è una casistica, non un prerequisito

Non tutto il lavoro passa da un ticket Linear. Una skill può **usare** il ticket se c'è, ma
non deve **richiederlo**: niente passi che si bloccano, niente domande all'utente, niente
provenienze inventate quando il tracker non esiste o il lavoro non ha un'issue. Il passo che
dipende dal ticket si salta senza rumore.

Forma corretta: rilevare il tracker al passo di orientamento (Linear, Jira, GitHub Issues — o
nessuno), e rendere condizionale ogni passo che lo usa.

**Per ogni skill revisionata va dichiarato qui sotto se contiene riferimenti a Linear**, e se
sono compatibili con questo principio.

## Stato

| comando | canonico qui | note |
|---|---|---|
| `merge` | ✅ 2026-09-16 | push del default e cleanup del branch rimossi |
| `release` | ✅ 2026-09-16 | assorbe le 2 varianti; pusha, pulisce i branch, §4b sulle Novità |
| `deferred` → `deferred-triage` | ✅ 2026-09-28 | due mondi: con lo script di auto-bmad lo guida, senza fa il triage sul posto; rinominata il 2026-11-02 |
| `squash-story` | ✅ 2026-09-16 | criterio unificato sull'appartenenza; provenienza opzionale |
| `ui-check` | ✅ 2026-09-22 | sale; il §1 era conoscenza di macchina, non di repo |
| `audit` | ❌ tolta il 2026-12-19 | era salita il 2026-09-22; il suo posto lo prende `health-check` |
| `journal` | ✅ 2026-09-22 | sale invariato; la più generale delle sette |
| `create-ticket-linear` | ✅ 2026-11-02 | da atala; i fatti di Linear tornano nel `CLAUDE.md` del repo |
| `commit` | ✅ 2026-11-06 | nuova; fonte unica delle convenzioni dei messaggi; attribuzione tolta lo stesso giorno |
| `create-branch` | ✅ 2026-11-06 | nuova; apre il branch, invocabile dal modello |
| `superplane` | ✅ 2026-11-18 | nuova; sola lettura di SuperPlane con `sp`, confronto con Linear |
| `deferred-sweep-epic` | ✅ 2026-11-21 | da atala (`dnz-sweep-epic`); sceglie i DW di un'epic e lancia `bmad-loop sweep --only` |
| `resolve-epic-retro` | ✅ 2026-11-23 | nuova; chiude la retro prima dello sweep, storie future con `bmad-correct-course` (v6) o la PO (v7, dal 2026-12-14) |
| `health-check` | ✅ 2026-12-19 | nuova; da un prompt dell'utente: valutazione completa prima di nuovi moduli, sola analisi |
| `run-loop-epic` | ✅ 2026-12-21 | da atala (`dnz-run-loop-epic`); orchestra un'epic con `bmad-loop` fino allo squash, decide da sola le scelte chiare |

## Decisioni

### 2026-09-16 — `merge` non è deprecata

La copia di atala-portal portava frontmatter `"Deprecated: kept in use, no replacement
planned"` e un banner ⚠️ in testa; la copia a livello utente, identica per il resto, non li
aveva. **La skill non è deprecata**: il banner e il frontmatter di deprecazione spariscono.
Resta un `description:` in frontmatter — era l'unico file dei 14 ad averne uno, ed è quello
che fa comparire una descrizione nel picker `/`.

### 2026-09-16 — `merge` non pusha il branch di default

Il §3 (`git push origin <branch-di-default>`, con warning di conferma) **esce dalla skill**.
Il push sul default è il passo irreversibile e in molti repo fa partire un deploy: resta un
gesto dell'utente. La skill lascia il default **locale avanti e non pushato**, e lo dice nel
messaggio di chiusura.

Sparisce anche il bullet "Conseguenze del push" del §0, che esisteva solo per preparare il §3.

### 2026-09-16 — `merge` non cancella il branch di origine

Il §4 (`git branch -d` + `git push origin --delete`) **esce dalla skill**. Il branch
sopravvive al merge; se va cancellato, lo fa l'utente quando vuole.

Conseguenza sul §1: la precondizione su `/dnz:squash-story` diceva *"dopo il merge non c'è
più un branch da riscrivere"*, che ora è falso alla lettera. Riscritta tenendo il motivo
vero: il branch c'è ancora, ma il suo contenuto è già atterrato nel default, quindi
riscriverne la history non cambia più quello che la history del progetto racconta.

### 2026-09-16 — la chiusura del ticket resta, e avviene su un merge non pubblicato

Scelta consapevole: il ticket va a **Done** mentre il merge è ancora solo locale. Il passo 3
(ex 5) è l'unico non meccanico della skill — la logica sul ticket coperto solo in parte — e
si è preferito tenerlo dentro piuttosto che perderlo. Da rivedere se in pratica capita di
chiudere ticket per lavori che poi non vengono pushati.

### 2026-09-16 — `merge`: riferimenti a Linear conformi, nessuna modifica

Un solo riferimento reale, al §0, e Linear compare come **uno di tre esempi** in una lista di
tracker possibili: *"c'è un tracker (Linear, Jira, GitHub Issues)?"*. Le altre occorrenze della
stringa sono la parola italiana "lineare" nel sanity check del merge.

Il passo che dipende dal ticket è già condizionale in tutti i punti dove serve:

- §0: *"Se non lo trovi, il passo 3 semplicemente non si fa: non si inventa un ticket per avere
  qualcosa da chiudere."*
- §3, titolo: *"(solo se ce n'è uno)"*, e prima riga: *"Salta questo passo senza rumore se al
  passo 0 non hai trovato né tracker né ticket."*
- formato del messaggio di merge: *"Se non ce ne sono, si omette la parentesi — non si inventa."*

**Conforme al principio. Nessuna modifica necessaria.**

### 2026-09-16 — audit Linear sui 14 file: il problema è solo in `squash-story`

Linear compare **solo** in `merge` e in `squash-story`. Le altre cinque skill (`release`,
`deferred`, `ui-check`, `audit`, `journal`) non lo nominano mai.

In `squash-story` il riferimento **non** è conforme, in entrambe le varianti:

- **atala-portal**, righe 75 e 77: *"Si usa il ticket Linear dell'epic"* e soprattutto *"vale
  sempre il caso 2: il ticket Linear del lavoro. **Se non esiste nemmeno quello, fermati e
  chiedi**"* — la skill si blocca proprio nel caso da supportare;
- **lifehacker**, riga 79: *"quando una story singola non esiste **ed esiste un ticket
  Linear**"* — più morbido, ma il ramo "nessun ticket" non è scritto.

Entrambe hardcodano anche il prefisso di team `RAW-xx`, che è di Linear e di quei due repo.

### 2026-09-16 — `release`: le tre varianti convergono, la generica le assorbe

Scheletro **identico** nelle tre: precondizioni → diff dall'ultimo tag → bump SemVer → changelog →
dry-run come gate → applica → pulizia. I tre comandi git del passo "leggi cosa è cambiato" sono
letteralmente gli stessi tre, nello stesso ordine, in tutti e tre i file.

Le differenze stanno in due punti soli — **quanti changelog** (1 tecnico in lifehacker, 2 in
trasformazione, rilevato nella generica) e **qual è il comando che applica** — cioè esattamente le
due cose che il §0 della generica sa già scoprire da sé. Tutto il resto sono **fatti del repo**, non
della skill, e vanno nel `CLAUDE.md` del repo: il deploy Vercel sul push, la shape `ReleaseContent`
di `scripts/release-apply.ts`, i report di review tracciati in lifehacker e in `.gitignore` in
trasformazione (precondizioni opposte, e giustamente opposte).

Drift nell'altra direzione, che la consolidazione **recupera**: le due specifiche avevano perso il
§7 sulla release a metà (*"un tag doppio è più fastidioso di una release rimandata di un'ora"*) e
l'avviso sui changelog multipli — che manca proprio a trasformazione, che di changelog ne ha due.

### 2026-09-16 — `release` è il punto dove il lavoro diventa pubblico

Conseguenza diretta della decisione su `merge`: se `merge` non pusha, il default locale accumula
merge e qualcuno deve pubblicarli. È `release`.

- La precondizione "`main` allineato col remoto" era sbagliata nel nuovo assetto: il `pull --ff-only`
  serve a **prendere**, non a pretendere allineamento. Il default locale avanti è la norma, ed è il
  materiale del rilascio.
- Il §2 mostra anche `git log origin/<default>..HEAD`, **con i nomi dei branch**: al passo 5 l'utente
  deve sapere che sta pubblicando lavoro finora esistito solo sulla sua macchina.

### 2026-09-16 — pulizia dei branch morti dentro `release`, dopo il tag

Nuovo §8. Sta **dopo** il passo 6 di proposito: un branch mergiato prima del rilascio è dentro il
rilascio appena fatto, quindi pushato e taggato — cancellarlo non perde niente. Cancellarlo prima
vorrebbe dire cancellarlo mentre esiste solo in locale. Per lo stesso motivo il §7 dice che su una
release a metà il §8 **non si fa**.

Due categorie tenute rigidamente separate:

- **mergiati** — sicuri, `git branch -d` (mai `-D`: il rifiuto di `-d` è la rete di sicurezza), una
  conferma sola per tutto il gruppo;
- **non mergiati fermi da oltre 60 giorni** — non sicuri, `-D`, conferma **branch per branch**, con
  data, numero di commit unici e SHA stampato prima di cancellare.

Soglia **60 giorni** e ambito **locale + remoto con conferme separate** (decisi il 2026-09-16). Il
remoto ha una conferma sua perché il reflog non lo copre: un branch cancellato su `origin` si
recupera solo se qualcuno ha ancora lo SHA.

Mai toccati: default, branch corrente, branch con PR aperta, branch in un worktree, branch di
manutenzione (`release/*`, `hotfix/*`, `v1.x`) — vecchi per costruzione, non morti.

### 2026-09-16 — `release`: nessun riferimento a Linear

Zero occorrenze di Linear o Jira in tutte e tre le varianti. L'unica occorrenza di "ticket" era la
riga *"non tocca branch, non fa merge, non chiude ticket"*, riscritta in *"non fa merge, non chiude
ticket"* perché da adesso i branch li tocca. **Conforme.**

### 2026-09-16 — il changelog "Novità" ha regole sue, e può restare vuoto

Misurato su `docs/changelog/changelog.json` di atala: 150 voci, **media 41 parole a voce**, mediana
32, massimo 136, il **30% sopra le 50 parole**. Una voce di annuncio dovrebbe essere una riga.

La causa non sono le parole: quel file fa **quattro lavori insieme** — annuncio, spiegazione
tecnica (*"era un pezzo di libreria non copiato sul server"*), nota di supporto (*"basta un
Ctrl+Shift+R"*) e giustificazione del lavoro svolto (v0.49.0 si intitola *"Nessun cambiamento nel
portale"*). Solo il primo è una novità. Caso limite: v0.50.0 annuncia in 100 parole un automatismo
**spento**, v0.50.1 dice che non funzionava, v0.51.0 che è acceso — tre versioni della stessa cosa
prima che esista.

Regole scritte nel §4b: una riga, ~20 parole, cosa puoi fare adesso o cosa non ti succede più;
fuori lo spento, la causa tecnica, il supporto, il lavoro interno e le frasi che dicono che non è
cambiato niente; un bugfix entra solo se l'utente aveva visto il problema; categorie ridotte a tre
(`Nuovo`/`Migliorato`/`Corretto`, oggi sono dieci con `Aggiunto`/`Nuovo` e
`Miglioramento`/`Migliorato` doppioni).

**Quando non resta niente, la versione compare lo stesso** — numero e data, senza titolo e senza
voci — così l'elenco non ha buchi. Verificato che non serve toccare `changelog.ts`: l'API di atala
valida `title: z.string()`, e la stringa vuota passa. Resta da vedere come il popup renderizza un
titolo vuoto: è lavoro della sessione di atala.

### 2026-09-16 — `squash-story`: le due varianti erano in conflitto, non solo adattate

A differenza di `release`, qui c'è un **conflitto di regola**, non un adattamento:

- **atala** raggruppa **per appartenenza**: un fix di review della story 4.2 va nel commit della
  story 4.2, *"che l'abbia scritto la pipeline o una persona tre giorni dopo"*;
- **lifehacker** ha una regola dura opposta: *"i fix scritti a mano DOPO la chiusura non si fondono
  mai"*, perché **spesso** toccano un'altra epica.

Vince **l'appartenenza**. La regola di lifehacker è una *proxy* di quella di atala — "scritto a mano
dopo" ≈ "probabilmente appartiene ad altro" — e la proxy sbaglia proprio nel caso che atala
prevede: un fix a mano che ricade tutto sulla story corrente. I due segnali di lifehacker (assenza
di `(iter N)` nel subject, convenzioni del repo già rispettate) restano, **declassati a euristica di
riconoscimento**: indizi che quel commit va guardato, non la regola che decide.

**Tenuto da lifehacker** perché più preciso: la misura dei commenti di riga
(`gh api …/pulls/<N>/comments --jq 'length'`) con la distinzione fra commenti di riga e commenti a
livello di PR — solo i primi sono hard-stop; l'avvertenza sulla divergenza story/epica dopo un
`finalize` caveated; la nota GateGuard completa (8 blocchi misurati in una sessione); l'esclusione
dei test che scrivono su servizi veri, generalizzata da `test:rls`.

**Tenuto da atala:** lo skip esplicito del passo 5 quando non ci sono file di story, la derivazione
di `{key}` dal nome del branch, e la formulazione generale dell'intro.

**Generalizzato:** nuovo §0 "Orientati" come in `merge` e `release` (branch di default, comando di
verifica, tracker, presenza di una pipeline); `main` non più hardcoded nel `merge-base`;
`madnz8/lifehacker` sostituito da `gh repo view --json nameWithOwner`.

Verificato oggi: `gh 2.46.0` è ancora la versione in uso, quindi l'avvertenza su `gh pr edit` regge.

### 2026-09-16 — `squash-story`: la provenienza diventa opzionale (fix Linear)

Era il punto non conforme al principio trasversale. atala si **fermava e chiedeva** quando non
trovava un ticket Linear; lifehacker aveva già un terzo livello `(epic N)` ma nessun ramo per
"niente di niente".

Ora i livelli sono quattro, in ordine di specificità: `(Story N.M)` → `(<TICKET>)` dal tracker
rilevato al passo 0, qualunque esso sia → `(epic N)` → **niente, e si omette la parentesi**. Con il
divieto esplicito di fermarsi a chiedere e di inventare: *"un messaggio senza parentesi è corretto;
una provenienza inventata è un puntatore falso che qualcuno seguirà"*. Stessa forma della regola già
presente in `merge` per il ticket.

### 2026-09-16 — scoperta in corso d'opera: GateGuard legge dentro gli heredoc

Scrivere questo file con `cat > file <<EOF` è stato bloccato due volte: il contenuto documenta
comandi distruttivi (`rm -f`, cancellazione di branch) e il gate li intercetta **come testo**, pur
non eseguendoli. La via che passa è il tool di scrittura file. Annotato nella nota GateGuard del §5,
perché capita esattamente a chi sta scrivendo procedure come questa.

### 2026-09-22 — i fix di review restano separati, e la ragione non è quella che sembrava

Correzione della decisione del 2026-09-16: vince la regola di **lifehacker**, non quella di atala. I
fix scritti dopo la chiusura non si fondono nel `feat` — si collassano **fra loro**, in uno o due
commit: uno di default, due quando si dividono nettamente per area o natura.

La ragione decisiva non è "la review è la cosa più interessante", ma un'asimmetria: **la vista a
grana grossa esiste già gratis, quella fine no.** `/dnz:merge` fa `git merge --no-ff`, quindi
`git log --first-parent` sul default mostra già un nodo per branch, fix inclusi e invisibili — e il
revert avviene sul merge commit (`git revert -m 1`), non sui singoli. Tenere separati non costa
niente nella vista di sintesi, mentre fondere distrugge per sempre l'altra. **Fondere dopo si può,
sfondere mai.**

Prezzo accettato consapevolmente: `git blame` su una riga corretta in review atterra sul commit di
fix, non sul `feat`. Mitigato dalla provenienza nel messaggio, che diventa funzionale e non
decorativa.

### 2026-09-22 — `merge` e `squash-story` restano due skill, con un rilevamento

Non si fondono. `squash-story` è l'operazione pericolosa (riscrive la history, force-push, gate, due
rebase), `merge` no: unirle darebbe una skill di 13 passi in cui la parte rischiosa non si può né
saltare né lanciare da sola, e un conflitto a metà rebase lascerebbe un merge in sospeso. In più
`squash-story` gira legittimamente **a metà branch**, story per story su un epic lungo — caso che
una skill unica perderebbe, ed è quello in cui vale di più.

Il costo della separazione è ricordarsi di lanciarla, e si paga con un controllo: `merge` §1 ora
**conta** i commit e cerca i subject di impalcatura invece di dare per fatta la pulizia, e se trova
roba propone `/dnz:squash-story` e si ferma. Col nuovo `merge` quella è davvero l'ultima occasione.

### 2026-09-22 — il rename del branch entra in `squash-story`

Il nome finisce nella history permanente: `merge branch '<nome>'` nel commit di merge, sul default.
La sua scadenza è quindi il merge, e la sede naturale è la skill che gira subito prima ed è già
quella che rende leggibile la history. In `merge` resta solo un rimando.

Passo **opzionale**, da proporre solo se il nome è muto o fuorviante, e da eseguire **prima del
backup** del passo 1, così il branch di backup nasce già col nome nuovo.

⚠️ Con una PR aperta non si rinomina con git: rinominare in locale, togliere il vecchio branch dal
remoto e pushare il nuovo **chiude la PR**. Si usa l'API di rename di GitHub, che ritargheta le PR
aperte. **Non misurato** — a differenza dell'avvertenza su `gh pr edit`, è documentazione GitHub, e
nella skill è marcato come da verificare alla prima esecuzione.

### 2026-09-22 — `deferred`: convergono, ma è l'unica skill non universale

lifehacker è un adattamento dichiarato di atala, con la tabella dei delta in fondo: procedura,
regole ferree e trappole sono le stesse parola per parola. Le differenze sono tutte **fatti del
repo** — marcatore legacy `[RISOLTO …]` presente solo in lifehacker, consegna (commit diretto in
atala, branch+PR obbligatori in lifehacker), regola sui dati sensibili (PII con hook vs
log-hygiene), comando di non-regressione, famiglie di non-lavoro ricorrenti. Tutte rilevabili, e
infatti il nuovo §0 le rileva.

**Recuperato contenuto che lifehacker aveva compresso via:** le tre famiglie di lavori da scartare
nel piano (refactor a conteggio, lavoro da accorpare altrove, pulizia senza destinatario), il
difetto storico `"moved": 0` — *"un passo che tace è indistinguibile da un passo che non gira"* — e
il caso reale del tool che vorrebbe archiviare una voce con la decisione chiusa ma la verifica no.

**La differenza di natura rispetto alle altre tre.** `merge`, `release` e `squash-story` sono
operazioni git: esistono ovunque. `deferred` fa triage di un **artefatto di auto-bmad**: in un repo
senza `_bmad-output/` non ha niente da fare. Consolidarla ha senso lo stesso (un file invece di due
che divergono), ma va scritto in faccia — c'è un riquadro in cima che lo dice, e le precondizioni la
fermano da sole. Riguarda 2 repo su 7, non tutti.

Generalizzati anche i percorsi: registro, archivio e script si rilevano al passo 0 invece di essere
scritti dentro i comandi. Numerazione dei passi allineata alle altre skill (§0 Orientati, poi 1-7).

### 2026-09-22 — `deferred`: nessun riferimento a Linear

Zero occorrenze di Linear, Jira o ticket in entrambe le varianti. La skill lavora su voci di
registro con id propri, non su issue di un tracker. **Conforme, nessuna modifica.**

### 2026-09-22 — i tre orfani salgono tutti, per ragioni diverse

**`journal`** sale invariato: è la più generale delle sette e l'unica che serve anche **fuori** da un
repo di codice. Unica aggiunta, un riquadro sul rapporto con la memoria dell'agente — si somigliano e
non sono la stessa cosa: la memoria tiene fatti atomici e durevoli validi per ogni progetto, il
diario tiene la cronologia di questo. Una decisione superata esce dalla memoria e **resta** nel
diario, con la data.

**`ui-check`** sale, e guadagna più di tutte, perché **il suo §1 non era conoscenza di atala: era
conoscenza di questa macchina.** Chromium installato via Playwright, wrapper in `~/.local/bin/`,
symlink su `/opt/google/chrome/chrome`, e il fatto che `chmod +x` e `sudo ln` vengano bloccati
quando li esegue l'agente e vadano passati all'utente col prefisso `!`. Setup fatto una volta su
rings il 2026-08-26 e sepolto nel repo di un progetto, dove nessun altro repo l'avrebbe mai trovato.
Generale anche il §5: mai allegare binari a un commento PR via `gh` (l'endpoint non esiste), mai
pushare screenshot in un branch vero per ottenere un link raw. Spostati nel §0 i fatti di atala:
porta 3001, `AUTH_URL` hardcoded sulla 3000 che manda l'autenticazione in loop di redirect,
dev-login, regole sui dati dei meditatori — generalizzati come "la variabile che dichiara l'URL
dell'app", che è la trappola vera e vale per qualunque framework.

**`audit`** sale col lavoro più grosso: scheletro generale (delta-first, baseline misurata invece che
assunta, finding precedenti ri-verificati uno per uno, sezione **FALSI ALLARMI** — *"è la sezione che
ripaga il costo dell'audit"*, divieto di refactor durante l'audit) separato dalla carne di lifehacker
(`npm run typecheck`, l'endpoint health, `zod/v4`, RLS/GUC/consent, `saas-readiness-ledger.md`).
L'argomento decisivo lo diceva il file stesso: *"In atala-portal non esiste un comando
equivalente"* — eppure atala ha già 15+ report in `.claude/reviews/`, quindi l'audit lo fa a mano,
senza metodo scritto.

### 2026-09-22 — i tre orfani: nessun riferimento a Linear

Zero occorrenze di Linear, Jira, ticket o issue in tutti e tre i file. **Conformi.** Con questo
l'audit Linear copre tutte e sette le skill: il problema era solo in `squash-story`, ed è risolto.

### 2026-09-22 — consolidamento completo: come si divide la collezione

Sette skill, tre fasce per presupposti:

- **universali (4)** — `merge`, `release`, `squash-story`, `journal`: funzionano in qualunque repo, e
  `journal` anche fuori da un repo;
- **richiedono una pipeline con registro su disco (2)** — `deferred`, `audit`: oggi 2 repo su 7;
- **richiede un'app con interfaccia (1)** — `ui-check`.

Questo risolve anche il dubbio sul contenitore: **una sede unica va bene per tutte**, perché le tre
della seconda e terza fascia si fermano da sole quando i presupposti mancano. Non serve installare
sottoinsiemi diversi per repo diversi.

### 2026-09-25 — `audit`: il piano è uno solo, quello di `deferred`

Difetto introdotto consolidandole separatamente: `audit` lancia `deferred` al §3, che scrive il suo
piano; poi `audit` scriveva la propria sezione "interventi per priorità". **Due documenti che dicono
cosa fare, prodotti a dieci minuti di distanza**, destinati a divergere al primo aggiornamento — e
da lì in poi nessuno sa quale vale.

Risolto: il report di `audit` **rimanda** al piano dei rinvii e contiene solo ciò che quel piano non
può sapere (finding di codice, test, configurazione, infrastruttura). Se quei finding meritano batch
loro, si aggiungono al piano dei rinvii, non a un secondo elenco.

### 2026-09-25 — `audit` §2: il diff si delega, la lettura integrale no

Prima formulazione mia, sbagliata a metà e corretta dall'utente: non si presume che ci sia stata una
code review prima dell'audit. Il §2 ora fa **due letture diverse e non ridondanti**:

- **il diff**, delegato a `/code-review` sul range del delta — meglio di quanto questa pagina possa
  descrivere, e senza presupporre niente su cosa sia successo alla PR;
- **la lettura integrale dei file**, che un diff strutturalmente non può dare: una regola violata in
  un file che nessuno tocca da mesi, un indice mai aggiunto, una convenzione scivolata via un commit
  alla volta. *"Chi salta la lettura integrale ha fatto una code review in ritardo, non un audit."*

### 2026-09-25 — `merge` chiede come chiudere, e questo risolve due punti aperti

Il §4 non è più un messaggio di commiato ma **una domanda con tre opzioni**: pusho adesso / lancio
`/dnz:release` / mi fermo. La skill non pusha di propria iniziativa — pusha solo se viene scelta
l'opzione 1.

Chiude entrambi i punti che erano in sospeso: il push non è più "menzionato" ma una scelta
esplicita, e **l'opzione 1 è il modo di pubblicare senza rilasciare**, che era esattamente quello che
mancava quando si accumulano più merge prima di un rilascio.

### 2026-09-25 — via la rinomina del branch: il messaggio di merge la rende inutile

Revoca della decisione del 2026-09-22, dopo la domanda dell'utente. Il conto non torna: **il nome
del branch lascia un segno permanente in un posto solo, il subject del merge commit — e quel
messaggio lo scriviamo noi.** Il formato ora rende il nome **facoltativo**: quando è muto, al suo
posto va una descrizione di cosa è atterrato (`merge(alloggiati): ricevute di deposito dalla
Questura`). Costo zero, rischio zero.

Rinominare invece cancella e ricrea il ref, quindi rompe tutto ciò che è agganciato al nome — filtri
di branch in CI, regole di protezione, preview di deploy — e l'API che ritargheta le PR non era mai
stata misurata. Sezione rimossa da `squash-story` (32 righe), rimando rimosso da `merge`.

### 2026-09-25 — la CI riparte dopo lo squash, e `[skip ci]` non è la risposta

Il force-push emette `push` e `pull_request.synchronize`: la pipeline riparte, e non si evita
pulitamente.

`[skip ci]` funziona solo nel messaggio del **commit di testa**, che dopo lo squash è il commit di
story — quello che resta per sempre: ci si infilerebbe un'istruzione per la CI, cioè l'archeologia
di processo che la skill esiste per togliere. Peggio: saltando il run, l'ultimo verde della PR resta
agganciato ai commit pre-squash che non esistono più, e **su un repo con status check obbligatori
una PR il cui commit di testa non ha check non si può mergiare**.

Quello che si fa: `concurrency: cancel-in-progress` per non pagarlo due volte, e sapere che il run è
**ridondante per costruzione** — il gate ha appena dimostrato che l'albero è identico, quindi un
rosso lì è un flake, non una regressione.

### 2026-09-25 — il contenitore è un plugin via marketplace, non copie nei repo

Prima ho sbagliato strada e va scritto perché, così non ci si ricasca. Quando l'utente ha detto
"le voglio sul progetto per usarle anche da Claude web", **ho dato per scontato che una sessione web
non veda i plugin installati** — non l'ho verificato né chiesto — e ho riprogettato la distribuzione
come copie generate nei repo da uno script di sync. Quella soluzione ha un difetto che l'ipotesi non
vedeva: **non si installa su un'altra macchina.** Dipende da una cartella che esiste solo su rings.

Il repo `dnz` è ora **esso stesso un marketplace**: `.claude-plugin/marketplace.json` più
`.claude-plugin/plugin.json`, sullo schema del marketplace ECC già funzionante su questa macchina.
Installazione su qualunque macchina:

```
/plugin marketplace add <owner>/dnz
/plugin install dnz@dnz
```

I nomi dei comandi non cambiano — un plugin `dnz` con `commands/merge.md` dà `/dnz:merge`, identico
a prima. Versione `1.0.0`, aggiornamenti con `/plugin update dnz`.

`sync.sh` rimosso: resta nella history se dovesse servire. **Non si mantengono due canali di
distribuzione in parallelo per coprire un dubbio** — è il modo più rapido per tornare ad avere due
versioni che divergono, cioè il problema da cui siamo partiti.

**Resta da verificare** se Claude web veda i plugin installati. Se non li vedesse, lì i comandi non
comparirebbero e servirebbe un secondo canale — ma si prova prima di costruirlo.

**Prerequisito non ancora fatto:** `~/workspace/dnz` non ha un remoto. Perché il marketplace sia
raggiungibile da altre macchine il repo va pubblicato su GitHub (privato), ed è una decisione
dell'utente.

### 2026-09-25 — formato skill, non comandi

Verificato sulla documentazione: *"Custom commands have been merged into skills. A file at
`.claude/commands/deploy.md` and a skill at `.claude/skills/deploy/SKILL.md` both create `/deploy`
and work the same way."* Non deprecati, **assorbiti** — e per il lavoro nuovo la raccomandazione è
esplicita: *"Prefer a skill for new work, since skills also support supporting files."*

Confermato dagli altri: **ECC** ha 281 skill contro 94 comandi, e il suo manifesto li chiama *"94
legacy command shims"* — quelli rimasti sono dispatcher di tre righe con `agent:` e `subtask: true`,
non procedure. **BMAD** ha 57 skill e zero comandi in quella forma, e le sue skill sono **cartelle**:
`bmad-quick-dev/` ha `SKILL.md` più nove file di supporto.

Convertite tutte e sette in `skills/<nome>/SKILL.md`, con `name` nel frontmatter (mancava; ECC e
BMAD ce l'hanno sempre). `plugin.json` passa da `commands` a `skills`, versione **2.0.0**. I nomi
non cambiano: `/dnz:merge` resta `/dnz:merge`.

**Politica di invocazione, decisa una per skill** — è la cosa che cambia davvero il comportamento:
`disable-model-invocation: true` su `merge`, `release` e `squash-story`, che pushano, rilasciano o
riscrivono history e devono partire solo se le digiti. Default aperto su `journal`, `audit`,
`deferred`, `ui-check` — `journal` in particolare per sua natura vuole accendersi quando la
conversazione lo merita, non solo quando te lo ricordi.

### 2026-09-25 — `squash-story` adotta il metodo di `dnz-squash`: si ri-partisce l'albero finale

**Rovescia la decisione del 22 sui fix separati.** Scoperta `dnz-squash` in `subtxt` — una skill che
il censimento iniziale aveva mancato perché cercava solo dentro `commands/` — e il suo metodo è
diverso: invece di aggregare i commit esistenti con un rebase, fa `git reset --mixed <base>` e
ricostruisce committando **gruppi di file**.

Ho detto a prima vista che era "probabilmente migliore su branch senza story": era un'ipotesi
inventata per spiegare perché esistesse, e falsa — subtxt usa BMAD come gli altri. Erano due metodi
per la stessa situazione.

**Vince ri-partire l'albero finale**, e l'argomento decisivo è che `squash-story` enunciava già quel
principio nella propria riga d'apertura — *"deve vedere cosa è stato fatto, non i passi con cui ci
si è arrivati"* — e poi non lo applicava ai fix. Una correzione fatta prima del merge **non è mai
esistita nel prodotto**: registrarla come commit a sé è archeologia di processo. E si paga su
`git blame`, la query più frequente e l'unica che ha solo git come fonte: su una riga corretta in
review si atterrava su `fix(area): review integrata`, che parla del processo invece che del codice.

Il mio argomento del 22 — "i commit di fix dicono cosa la review ha trovato" — era più debole di
come l'avevo presentato: **quell'informazione ha già una casa** (la PR, i commenti, i report in
`.claude/reviews/`), mentre *perché questa riga è fatta così* ha solo git. Avevo difeso la fonte
ridondante a spese di quella unica.

**Portato dentro da `squash-story` ciò che `dnz-squash` non aveva:** il gate sui commenti di riga
aperti, la precondizione sui merge dentro il branch (ricostruendo da `$BASE` ti attribuiresti le
modifiche del default), la tassonomia della provenienza con il livello "niente", il riallineamento
della PR con l'avvertenza su `gh pr edit`, la nota sulla CI e `[skip ci]`.

**Portato da `dnz-squash`:** il metodo, il gate sul raggruppamento (*"il raggruppamento è la
decisione che l'utente ti sta delegando"*), e la trappola dello «Squash and merge» dalla UI di
GitHub, che rimette tutto in un commit solo e vanifica il lavoro.

**Aggiunto, che nessuna delle due aveva:** `git add -p` per dividere un file fra due gruppi — la
regola *"un file non si divide"* di `dnz-squash` era una semplificazione, non un limite di git.

**Semplificazione grossa che il metodo nuovo regala:** `baseline_commit` non si ripara più dopo con
un secondo rebase a fermate `edit` — si **scrive giusto** mentre si ricostruisce. Via ~70 righe,
incluso il workaround per `--amend` bloccato da GateGuard.

**Da fare:** ritirare `dnz-squash` da subtxt.

### 2026-09-28 — il plugin non si vede da Claude web

Provato: **no.** Quindi plugin e file nel repo non sono alternative ma canali per posti diversi — il
plugin copre le macchine, solo i file committati arrivano al web. Tre strade, nessuna ancora scelta:
copiare le skill nei repo generandole dalla fonte; dichiarare marketplace e plugin nel
`settings.json` di progetto (da provare, e il repo e' privato: il web dovrebbe poterlo clonare);
oppure accettare che da web non ci siano.

⚠️ Se si copiano nei repo: **il prefisso `dnz:` lo da' il plugin, non la cartella.** Una skill in
`.claude/skills/merge/` si chiama `/merge`. Le uscite sono chiamarle `dnz-merge` eccetera, o restare
su `.claude/commands/dnz/*.md` che il prefisso lo da' ma e' il formato vecchio.

### 2026-09-28 — `deferred`: due mondi, non due formati — e niente script

Partiti dal feedback di subtxt («la skill presume auto-bmad, qui non c'e'»). Il censimento ha
mostrato che il quadro e' diverso da come il feedback lo descriveva:

| | atala | lifehacker | subtxt |
|---|---|---|---|
| script `deferred_ledger.py` | 1761 righe | **963 righe** | assente |
| capisce le voci `source_spec` | si | **no** | — |
| voci ricche nel registro | 18 | 8 | 98 |
| marcatori di chiusura | 25 | 18 | **0** |

**Le due copie dello script upstream divergono**: "ho trovato `deferred_ledger.py`" non dice cosa sa
fare. Quella di lifehacker non ha `SOURCE_SPEC_BULLET_RE` ne' `extract_fields` ne' `harvest`.

**Il rischio di perdita dati non c'e'**: il ciclo che delimita le voci lavora sull'indentazione, non
sui nomi dei campi, quindi una voce multi-riga resta intera anche dove lo script non la
*interpreta*. E' degrado (quelle voci risultano sempre `open`), non corruzione.

**Verificato di chi sono le cose**, ed e' il punto che cambia il disegno:

- `deferred-work.md` e' di **BMAD**: in subtxt lo scrivono `bmad-build` e `bmad-code-review`, con
  l'istruzione testuale *"append one new entry … Do not modify existing entries or look for
  duplicates"*. **Nessun passo lo rilegge.**
- `deferred-work-resolved.md` — l'archivio — e' **solo di auto-bmad**: nessuna skill `bmad-*` lo
  nomina, e in subtxt non esiste.

Quindi **in subtxt quel file e' una casella di posta in entrata, non un registro**: 98 voci e zero
marcatori non perche' nessuno le abbia chiuse, ma perche' non e' mai esistito un meccanismo per
farlo. Portarci il triage non e' "adattarsi a un secondo formato": e' **portare una pratica dove non
c'era**.

Due conseguenze che semplificano:

1. **I marcatori li' non sono un contratto con nessuno.** La spunta in testa, il `(remainder)` in
   inglese: servono a far funzionare `classify_hint`. Senza parser sono cargo cult — basta essere
   coerenti per la passata dopo.
2. **L'archivio li' sarebbe una nostra invenzione.** Esiste in auto-bmad per tenere piccolo il file
   che il suo script ri-parsifica. Senza parser, tenere le voci chiuse al loro posto e' legittimo —
   e probabilmente giusto, visto che BMAD dice di non toccare le voci esistenti: marcarle e' gia' al
   limite, spostarle lo supera.

**Niente script nel plugin.** Non per ripensamento: **cade il lavoro che avrebbe dovuto fare** —
niente archivio da riempire, nessun parser da proteggere. Resta il triage vero, che non dipende da
nessuno strumento.

**Da fare (punto 2, non ancora iniziato):** il §0 di `deferred` deve capire **in quale dei due mondi
si trova**, perche' sono due comportamenti diversi e non due percorsi per lo stesso. Le precondizioni
vanno separate — "il registro esiste" non implica "esiste qualcosa che lo sa leggere", ed e' per
questo che oggi in subtxt la skill parte verso il nulla. E la skill deve dichiarare **quale copia
dello strumento ha trovato e cosa sa fare**.

### 2026-09-28 — `deferred`: il §0 decide il mondo, e lo dichiara

Fatto il punto rimasto aperto qui sopra. Il §0 ora risponde a due domande in ordine — **c'è un
registro?** e **c'è qualcosa che lo sa leggere?** — e da lì esce un verdetto fra quattro: stop
(niente registro), **mondo B** (registro senza script), **mondo A** (script che vede il file), stop
(script che non lo vede). Il verdetto si scrive in una riga prima di toccare niente.

**Correzione di quanto scritto sopra.** *"Il rischio di perdita dati non c'e' … e' degrado, non
corruzione"* vale per lifehacker, non in generale. Misurato oggi con lo script di lifehacker sul
registro di subtxt, che non ha intestazioni `## Deferred from:`: **0 voci su 98, codice di uscita 0,
nessun errore.** Per quello script un bullet `source_spec` fuori da un'intestazione è prosa. In
lifehacker non si vede solo perche' le sue 8 voci `source_spec` stanno sotto un'intestazione. Non e'
corruzione — `plan` non scrive — ma e' il `"moved": 0` di nuovo: un passo che tace.

Quindi **"ho trovato lo script" non basta**, e nemmeno `--help`: la prova e' un conteggio. `plan`
contro `grep` sul file, voci totali e voci `source_spec`. Criterio, tarato sui tre registri reali:
`source_spec` viste **almeno** quante `grep` (atala: 18 contro 17, il parser ne vede una che la regex
semplice no); voci **poco sotto** i bullet (6 su 167 in lifehacker, 2 su 219 in atala — bullet di
prosa in sezioni come `## Notes`). Zero, o uno scarto di decine, vuol dire che lo script non capisce
la forma.

**Script che non vede il file → stop, non ripiego sul mondo B.** In quel repo il file un lettore ce
l'ha; il rimedio e' aggiornare lo script upstream, decisione dell'utente.

**La precondizione "nessuna pipeline in volo" era inservibile.** Diceva *state senza run attivi*, ma
`status: in-progress` resta scritto quando un run si abbandona: oggi 27 in atala e 4 in lifehacker,
fermi da settimane. Presa alla lettera avrebbe fermato la skill sempre — o, piu' probabilmente, veniva
ignorata. Ora il segnale e' la **modifica recente** (`find … -mmin -120`), e se c'e' si chiede. La rete
vera resta `--expect-sha`. Nel mondo B la precondizione non esiste: non ci sono state.

**Il marcatore del mondo B e' una riga `esito:`** aggiunta in coda alla voce, all'indentazione dei
campi — `chiusa`, `aperta in parte`, `non-lavoro`. Scelta perche' e' il gesto piu' piccolo che la
regola di BMAD (*"Do not modify existing entries"*) tollera: si aggiunge una riga, non si tocca
quello che c'e'. Verificato che lo script nuovo la tiene dentro la voce giusta e non cambia il
conteggio. **L'italiano qui e' anche la scelta sicura, non solo quella libera:** se un giorno arriva
auto-bmad, `chiusa` non attiva `RESOLUTION_RE` e la voce risulta `open` — falso negativo, costa una
rilettura. Una parola inglese scritta senza la disciplina del `(remainder)` verrebbe archiviata alla
cieca.

**Rilevamento:** `git ls-files -co --exclude-standard`, non `find` — salta `node_modules` e simili
senza doverli elencare. Verificato che trova lo script in atala e lifehacker, dove `.claude/skills/`
non e' ignorato. Se un repo ignorasse `auto-bmad`, finirebbe nel mondo B per errore: da tenere a
mente, oggi non capita.

Versione del plugin **2.1.0**.

## 2026-10-02 — Versione 2.1.1 senza modifiche di comportamento

Il rilascio contiene solo documentazione: `CLAUDE.md` (nuovo, istruzioni di lavoro del repo),
`DECISIONI.md` e `MIGRAZIONE.md` allineati. La regola del repo dice che per la sola documentazione
la versione non si alza; **la si alza lo stesso, per scelta dell'utente**, perché `/plugin update dnz`
nei repo parte solo se la versione cambia, e `MIGRAZIONE.md` viaggia dentro il plugin. Nessun tag e
nessun changelog: il repo non ne ha mai avuti, la storia è in questo file.

Versione del plugin **2.1.1**.

## 2026-10-03 — `squash-story`: dal primo uso vero, due ritocchi

Feedback di un agente che ha collassato un branch di 26 commit su Windows. Il metodo regge: l'agente
stesso nota che un `rebase -i` con fixup avrebbe lasciato i fix di review visibili come correzioni, che
è ciò che la skill vuole togliere. Dividere tre file per hunk è il prezzo del metodo, già scelto il
25/9, e la skill dice come farlo. Restano due ritocchi, uno di comportamento e uno di sola documentazione.

**Branch già per argomento: la skill si ferma.** Il §1 ha ora un criterio che prima non c'era: la
precondizione dice «almeno tre commit», ma conta e basta. Se ogni commit è già una parte di lavoro, ha il
messaggio nel formato del repo e nessuno è una correzione o un subject di impalcatura, il raggruppamento
proposto coincide con quello esistente: stesso albero, SHA nuovi, e in cambio tag, force-push, CI che
riparte e PR riscritta. Si dice e ci si ferma; se l'utente vuole procedere, si procede. Il criterio usa
gli stessi subject che `merge` §1 già cerca, così le due skill non divergono su cosa sia impalcatura.

**`gh api` senza slash iniziale (§7).** Git Bash su Windows riscrive `/repos/…` come percorso di file e
la chiamata fallisce. `gh` accetta `repos/…` ovunque, quindi non c'è un caso in cui lo slash serva. Nel
§0 e nelle precondizioni la forma senza slash era già quella usata. Sola documentazione.

**Non cambiato: la suite al §5.** L'agente la trova ridondante dopo il gate, che prova l'albero identico.
Ma la suite risponde a un'altra domanda (il branch è sano com'è, prima che lo scopra la CI su una PR già
riscritta) e il feedback è una sola esecuzione, con 8 rossi d'ambiente già noti. Si rivede con un
secondo caso.

**Il tag di salvataggio non lo toglie più chi se ne ricorda.** Secondo feedback: il §8 diceva
«ricordalo» e il tag è rimasto finché qualcuno non ha chiesto. Ora lo toglie `merge`, in fondo al §2,
subito dopo il merge; e `release` §8b lo toglie se è rimasto (chi sceglie «mi fermo», o mergia in altro
modo). Due punti sono stati scelti dopo averne discusso:

- **Momento: subito dopo il merge locale, non dopo il push.** Si era pensato al push, perché fino a lì
  si può ancora annullare il merge e il tag è la scorciatoia. Il vantaggio è piccolo (i vecchi commit
  restano nel reflog circa 90 giorni) e lascia scoperto il caso «mi fermo», cioè il problema di partenza.
  Dall'utente: in alcuni repo non si fa release, ma quasi sempre. `release` resta la rete per i residui.
- **Controllo: l'albero del tag compare nella history del default**
  (`git log --format=%T | grep -x <albero>`), non `git diff <tag> HEAD`. Il diff vale solo se il merge è
  lineare; il confronto fra alberi regge anche se il default è avanzato, e non richiede il nome del
  branch, che nel tag non c'è. Se non compare, il tag resta e la skill lo dice.

Non si cancella altro: i branch li gestiva già `release` §8, e una pulizia «di tutto» senza una regola
sicura per ogni cosa rischia di togliere ciò che serviva.

Versione del plugin **2.1.2**.

## 2026-10-04 — `release` fa anche la prima release; il changelog di default è uno solo

Partiti da due feedback di uso vero. Nel primo `release` si è fermata in un repo appena nato («nessuno
strumento di release») e con lei si è fermata anche la pulizia del §8. Nel secondo si è fermata in un
repo che uno strumento non l'aveva ma aveva release passate: l'agente ha ricostruito la procedura da
quelle e l'ha fatta approvare in anteprima, ed è andata bene.

**Rovescia in parte il §0 del 2026-09-16** («nessun meccanismo: fermati»). La skill ereditava l'idea
dalle tre varianti, che usavano tutte uno script del proprio repo: «il repo sa come si fa, io lo
seguo». In un repo nuovo è il contrario di ciò che serve, e la ragione per non decidere («non fissare
uno schema che il repo non ha scelto») non regge: la prima release è il momento in cui lo schema si
sceglie. Resta il divieto vero, quello di inventare un `npm version` che il repo non usa.

Ora il §0 distingue tre casi: **strumento o procedura scritta** (si usa, vince su tutto),
**nessuno strumento ma release passate** (si ricostruisce da quelle e si conferma in anteprima),
**niente di niente** (§0b, la prima release).

**La prima release scrive la procedura nel repo.** Tag annotato `vX.Y.Z`, `CHANGELOG-NOVITA.md`, e una
sezione «Release» nel `CLAUDE.md`, che il §0 legge per prima e fa vincere: dalla seconda volta la
skill trova la procedura da sola, senza rifare la scelta. La versione è il tag: senza `package.json`
non c'è altro file da alzare. Push con `--follow-tags`, **mai `--tags`**, che pubblicherebbe anche i
tag locali di salvataggio di `squash-story`.

**Changelog: quello per gli utenti è il default, quello tecnico no.** Misurati i cinque repo:

- `atala-portal` (root): generato dai messaggi di commit, fermo alla 0.15.0 — da non imitare;
- `atala-portal` (`docs/changelog/`): Keep a Changelog, ma le voci diventano paragrafi;
- `lifehacker`: Keep a Changelog in inglese, voci da quindici righe — è un diario, non si scorre;
- `lead-generation`: un paragrafo per versione, si dichiara «checkpoint del lavoro»;
- `trasformazione.ai-homepage`: voci di una o due frasi, e un secondo file per gli utenti — il più
  equilibrato, e il modello del formato che ora il §4b fissa.

Il tecnico **non si crea più da zero**: la storia tecnica è già in git (i gruppi di `squash-story`, i
merge `--no-ff`, i tag), e un file che l'utente dichiara di non aprire mai costa a ogni release e
invecchia. Dove esiste già lo si aggiorna come prima, e si scrive su richiesta. Il «Novità» invece
dice ciò che git non sa dire — cosa puoi fare adesso — e ha già le sue regole (§4b); mancava solo il
formato del file. Dove il repo mostra le novità altrove (atala: il JSON del popup) vince quel posto.

**`squash-story` e l'albero sporco.** Le correzioni di review non committate sono il caso più comune,
e la skill si fermava senza dire cosa fare. Ora: lavoro del branch → commit provvisorio (file a uno a
uno), assorbito dal metodo; il tag di salvataggio si mette **dopo**, perché il gate del passo 5
confronta con l'albero che contiene quelle correzioni. Qualunque altra cosa → ci si ferma. Il
conteggio «almeno tre commit» include il provvisorio.

**Non cambiato:** `merge` che non parte da solo (`disable-model-invocation`, voluto) e la suite al §5
di `squash-story`, in attesa di un secondo caso.

Versione del plugin **2.1.3**.

## 2026-10-06 — `deferred`: il mondo C, il formato di `bmad-loop`

Partiti da due fatti. Il primo: auto-bmad si spegne su atala. Il secondo: perimetro usa `bmad-loop`,
e il suo registro non è di nessuno dei due mondi di prima: ha voci `### DW-<n>:` con `status:` e
`resolution:`. Il giro del 2026-10-05 lì ha funzionato lo stesso, ma per merito di chi l'ha fatto: il
§0 cercava bullet e non ne trovava (0 su 12 righe), e un repo con `bmad-loop` e senza
`deferred_ledger.py` finiva nel mondo B per costruzione. Il feedback di chi lavora su perimetro e la
mia analisi arrivavano allo stesso punto da due strade.

**L'obiettivo è un formato solo per tutti i repo**, almeno per due cose: tenere pulito il file e
segnare quando una riga è risolta. Il formato di `bmad-loop` è l'unico con campi veri per questo
(`status: open` / `done <data>`, `resolution:`, id stabili, archivio con un segnaposto fisso). Gli
altri due hanno quattro modi diversi di dire «chiusa» (✅, `CHIUSA`, `[RISOLTO]`, `esito:`).
**Si va lì, in due tempi**, e questa voce è il primo.

**Primo tempo, fatto qui: il mondo C.** La skill riconosce `### DW-<n>:` **prima** di cercare lo
script, legge `status:` alla lettera (uno `status` che il formato non sa leggere non vale come chiuso:
sblocca un `gate:`), chiude con `status: done <data ISO>` più `resolution:` su una riga sola, e non
scrive mai `esito:`.

Scelte prese, con il perché:

- **Regola 3, eccezione scritta.** «Si aggiunge, non si riscrive» contraddiceva il passo 3: cambiare
  `status` è una riscrittura. Nel mondo C il cambio di `status` e le righe `resolution:` e `decision:`
  sono l'eccezione ammessa, perché il formato le prevede. Il resto della voce (`gate:`, `origin:`,
  `source_spec:`, id, titolo) non si tocca, e le voci non si rinumerano.
- **Chiusura parziale e non-lavoro: `decision:`, a `status: open`.** Il formato non ha un marcatore
  per queste due. `decision: <data> keep-open — …` è già nel formato e `bmad-loop` ne conosce il
  senso (la scelta di un umano su una voce che resta aperta). Costo accettato: lo sweep rilegge quelle
  voci a ogni giro; le rimetterà fra le decisioni, dove stanno bene. Un campo inventato sarebbe una
  riga che nessuno legge, in un file che non è nostro.
- **Archivio: si usa `bmad-loop sweep --archive`, non si imita.** Provato su una copia di perimetro:
  sposta le voci `done` in `deferred-work-archive.md` e lascia `status`, `origin`, `source_spec`,
  `severity`, `archived`. Il `--dry-run` elenca prima cosa si sposterebbe. Senza `bmad-loop` installato
  non si archivia: scrivere i segnaposto a mano è il modo di sbagliarli. Questo **rovescia** il «come
  nel mondo B, non si archivia» proposto dal feedback di perimetro: ha deciso l'utente, allineandosi
  a `bmad-loop`.
- **Sovrapposizione con `bmad-loop sweep`: la skill resta un triage autonomo.** Lo sweep verifica e
  partiziona, poi esegue i gruppi con sessioni sue, in automatico; non scrive un piano per chi
  decide (il «perché adesso», i lavori scartati, le domande secche). Quella parte è solo di questa
  skill. In più la skill non scrive nel registro mentre un run è in corso: il segnale è
  `bmad-loop ls` (tutti `finished` o `stopped`), non la data dei file.
- **Bullet fuori formato dentro un registro DW** (li scrive BMAD vanilla, che appende alla vecchia
  maniera): la skill non li converte, **dice quanti sono**. Convertirli è riscrivere voci che nessuno
  ha chiesto di riscrivere, ed è il secondo tempo.

**Prova.** Su una copia di perimetro (clone locale, il repo vero non toccato): `bmad-loop sweep
--archive` ha spostato le 6 voci `done` e lasciato i segnaposto; poi `bmad-loop validate` è uscito con
0 e senza segnalazioni. Prima del commit nella copia diceva `git worktree is not clean`: non è un
errore del registro, vuole l'albero pulito, e la skill ora lo dice al §7. Nella stessa copia ho poi
scritto a mano una chiusura (`status: done` + `resolution:`) e una `decision: … keep-open — non-lavoro`
nella forma che la skill prescrive: `validate` esce ancora con 0, e il `--dry-run` dell'archivio
prende solo la voce chiusa, non quella con `decision:`. **Non provato:** la skill girata da capo su
una copia, che verifica le voci contro il codice (qui si è provato il formato che scrive, non il
giudizio); e il mondo C su un repo che non ha `bmad-loop` installato.

**Secondo tempo, non iniziato:** portare nel formato DW i registri di subtxt, lifehacker e atala, e a
quel punto la skill avrà una procedura sola e i mondi A e B escono. Prima di spegnere auto-bmad su
atala conviene lanciare **una volta** il suo `reconcile` e `archive`: le 219 voci scendono a quelle
che contano davvero, e la conversione costa molto meno. Riscrive voci vecchie, quindi si fa una volta
per repo dalla sessione di quel repo, con un prompt in `MIGRAZIONE.md`. Subtxt per primo: 98 voci su
98 sono bullet `source_spec`, quasi meccanico. Lì e in lifehacker `bmad-loop` non c'è: o si installa
(serve l'archivio) o l'archivio resta fuori.

Versione del plugin **2.2.0**.

## 2026-10-06 — `cache-clock`: un secondo plugin, e perché non un fork

Partiti da un desiderio: la card di [statuspane](https://github.com/xuanji86/claude-statuspane) (MIT) è
quella giusta, ma non dice quanto manca alla scadenza della cache del prompt. `cctop` la dice, ma è
un'app Rust di una trentina di moduli, con molto altro che non serve.

**Scelta: una riga in più, non un fork.** statuspane ha già un'API per righe esterne
(`$.statuspane.progress()`), quindi il nostro codice è una sola cosa piccola (100 righe di modulo, più 149 di test) e la
card resta quella di upstream, che si aggiorna da sola. Il fork costerebbe 776 righe da mantenere su
un'API dei mod che si dichiara «early access»; resta aperto se i limiti della riga (sotto) diventassero
stretti, e partirebbe dalla stessa logica.

**Plugin a sé, nello stesso marketplace** (`plugins/cache-clock/`, `/plugin install cache-clock@dnz`).
È un mod di interfaccia da avere in ogni sessione, non una skill che serve a un repo; e `dnz` resta fatto
di sole skill. La versione di `dnz` non cambia: nessuna skill è stata toccata. Per `cache-clock` valgono
le stesse regole: versione in `plugin.json` **e** nella sua voce di `marketplace.json`, uguali.

**Cosa misura, e che è una stima.** L'istante in cui è partita l'ultima richiesta del thread principale,
più un'ora. La scadenza esatta è `prompt_cache.expires_at` nel JSON della status line, ma l'API dei mod
**non la espone**: verificato sui tipi della 2.1.291, `$.session.usage()` dà solo contesto, limiti e costo.
Il TTL di un'ora è misurato, non presunto: in un transcript di questa macchina (90 chiamate) 1,17M token
di cache scritti a 1h e zero a 5m. **Una sola sessione**: se un giorno il conto passa a 5 minuti, si cambia
`TTL_MS` (e il confronto con `expires_at` resta l'unica prova esatta).

Dettagli, ciascuno con la sua ragione:

- **conta dall'invio, non dalla risposta**: una risposta lunga non deve far sembrare la cache più giovane
  di quanto è;
- **i subagent non contano**: hanno una cache loro, e la loro richiesta non rinnova quella del principale;
- **una richiesta senza `usage` non conta**: è fallita, la cache non è stata toccata;
- **la compattazione azzera la riga**: il prefisso nuovo non è in cache finché non parte la richiesta dopo;
  una compattazione saltata o solo `precompute` non tocca niente;
- **fredda si dice**: `fredda` e barra a zero, non una riga che sparisce. Sotto 5 minuti la riga diventa
  rossa; è la soglia in cui una pausa costa una re-cache intera.

**Scoperte sulla sandbox dei mod**, che valgono per chi scrive il prossimo:

- una funzione che riceve `$` deve stare al livello alto del file, non dentro `register`;
- un noun di `$` (`$.statuspane`) si **chiama**, non si legge come valore: niente `const api = $.statuspane`
  né controllo di esistenza. Senza statuspane la chiamata lancia, e il modulo lo dice una volta sola nel
  log di debug;
- **non serve `dependencies`**: il log di debug del motore mostra `$.statuspane … $ built for
  cache-clock,statuspane,…` anche senza dichiararla. Dichiararla avrebbe aperto la questione delle
  dipendenze fra marketplace diversi, che non ho potuto verificare.

**Limiti noti, da non nascondere:**

- la riga sta fra i progressi di statuspane: massimo 5, ordinati per id, etichetta di 24 caratteri, tre
  soli colori; l'interruttore è quello dei «Progress rows»;
- dopo un resume non c'è riga fino alla prima risposta: l'evento `session.start` dei mod non porta
  `seconds_since_last_response` (lo porta solo l'hook classico);
- **vista disegnata in una sessione interattiva, ma solo in tmux a 170 colonne.** Verificato: 14 test con uno
  statuspane finto, `claude plugin validate`, typecheck con tsc 5.9, e una sessione interattiva in tmux con
  `--plugin-dir`: dopo la prima risposta la card mostra `cache ▰…▰ 100% ≈59m` e il log di debug ha una
  chiamata a `$.statuspane.progress` al secondo, senza avvisi. Non provata in un terminale stretto
  (sotto le 70 colonne la card non c'è) né dopo un `/compact` reale;
- **la riga compare solo dopo la prima risposta del modello**: chi guarda prima vede la card senza `cache`.
  Alla prima prova «non si vede» è venuto da qui e dal fatto che `/plugin install` non poteva ancora trovare
  un plugin non pubblicato.

## 2026-10-07 — la card è un mod di `dnz`; `cache-clock` rovesciata

**Rovescia «un secondo plugin» del 2026-10-06.** Il motivo l'ha dato l'utente: un solo plugin da installare,
senza dipendere da quello di altri. La riga `cache` passava da `$.statuspane`, quindi senza statuspane non
esisteva. La scelta di ieri era giusta per «una riga in più»; non lo è per «niente dipendenze».

**Cosa c'è ora.** `dnz` è skill **e** mod: `hooks/hooks.json` carica `hooks/register.tsx`, e `plugin.json`
nomina `types/index.d.ts`. Il mod disegna una card sopra il prompt con modello e effort, contesto, i limiti
5h / 7d con il conto del reset, directory · branch · costo, e la cache. `cache-clock` è tolta (repo,
marketplace, disinstallata). Versione **2.3.0**, in `plugin.json` e `marketplace.json`: cambia il comportamento.

**Non è un fork.** È scritto da capo guardando statuspane (MIT): la forma (barre `▰▱`, riga dei limiti, nome
del modello, larghezza della card) è ripresa, e lo dice un commento in testa a `hooks/format.ts`.
**Non portato**, perché l'utente non li usa: CI di GitHub, pagina delle impostazioni, API e file dei
progressi, pulsante `⟲ compact`, comando `/statuspane`. Il file che decide cosa si dice è `hooks/format.ts`
(puro, con i test); `hooks/register.tsx` ha gli hook e il disegno.

**Differenze volute dalla card di statuspane:**

- la cache è una riga come le altre, e **prima della prima risposta dice `—`** invece di sparire: «non la
  vedo» è stato il primo malinteso di ieri;
- lo stato sta in `$.state` (`atom`), non in variabili di modulo, che un hot reload perderebbe;
- «nascondi» si ricorda fra le sessioni (`$.store`, chiave `hidden`);
- un timer al secondo ridisegna la card **solo se** è cambiato qualcosa: il testo della cache o il minuto
  (per i conti alla rovescia dei limiti).

**Limiti noti:**

- se statuspane resta attivo ci sono **due card**: va disinstallato o disabilitato;
- niente impostazioni: righe e larghezza delle barre sono fisse; per cambiarle si edita `format.ts`;
- vale ancora tutto ciò che si è detto ieri sulla cache: stima (invio dell'ultima richiesta + 1h), TTL
  misurato su una sola sessione, nessun conto dopo un resume fino alla prima risposta;
- verificata in tmux a 170 colonne (dopo la prima risposta `cache ▰…▰ ≈59m`, un minuto dopo `≈58m`, nessun
  avviso nel log); **non** provata a terminale stretto né dopo un `/compact` reale (lo coprono i test).

**Scoperte, per chi scrive il prossimo mod:**

- **le sequenze `\uXXXX` nel testo che passo agli strumenti di scrittura arrivano al file già convertite**
  in caratteri veri, e U+2028/U+2029 dentro un literal regex lo rompono («does not parse»). `clean()` usa
  intervalli numerici di codepoint, senza sequenze di escape;
- un plugin che dichiara stato con `atom` deve nominare il contratto nel manifest (`"types":
  "./types/index.d.ts"`); senza, `claude plugin validate` dice «dnz.figures is not declared»;
- un `ui.render` che il mod lascia stare (fascia stretta, desktop) ha bisogno nei test di un plugin finto
  sotto che risponda, altrimenti `$.ui.mount` dà «no implementation for ui.render»;
- la directory e il branch si leggono fuori dal percorso dello start: nei test serve un `clock.advance`
  prima del `mount`.

## 2026-10-27 — `journal`: tetto di 20 righe, con un controllo meccanico

Partiti da voci da 167 righe. La regola c'era già («se una voce supera le venti righe, si sta
scrivendo troppo», §5), ma era un proposito: la compressione stava nella passata di fine sessione, e
quella spesso non arriva, perché la chat si compatta o si interrompe prima. **Il tetto ora vale
subito** (§2) e lo ricorda un hook.

**L'hook sta nel frontmatter della skill, non nel plugin.** Prima di verificare avevo proposto il
plugin, per paura che un hook di skill si spegnesse a fine turno o alla compattazione. La
documentazione dice il contrario: *"registers them when you or Claude invoke the skill and keeps
running them for the rest of the session"*. Nel frontmatter è coerente con la skill (invocarla accende
anche il controllo) e non tocca i `journal.md` di chi la skill non l'ha invocata; un hook di plugin
girerebbe in ogni sessione di ogni repo. `${CLAUDE_PLUGIN_ROOT}` nel comando la documentazione lo
nomina solo di passaggio: provato, funziona.

Scelte dello script (`skills/journal/check-entry.sh`), ciascuna con la sua ragione:

- **la voce aperta è quella con la data di oggi nell'intestazione**, a qualunque livello, non
  «l'ultimo `## `»: con le voci nuove in cima l'ultima è la più vecchia, e l'hook avrebbe chiesto di
  riscrivere una voce chiusa, l'unica cosa che il §2 vieta. Per questo il §1 fissa la data
  nell'intestazione nella forma di `date +%F`;
- **righe non vuote, più un tetto di 300 parole**: contare le righe e basta si aggira scrivendone 20
  lunghissime;
- **`additionalContext`, non `decision: "block"`**: lo strumento ha già scritto, serve un promemoria;
- **senza `jq` lo dice**, sui soli `journal.md`, invece di tacere.

Il resto, nella skill: il §0 legge prima il `CLAUDE.md` del progetto (serve ai diari per macchina di
`~/admin`), e un tema con una cartella sua si prende un `journal.md` suo, deciso con l'utente; questo
rovescia il «non se ne apre un secondo» del §0 di prima. I dettagli operativi (ID, orari, hash,
versioni, backup) stanno nei file di lavoro e il diario li linka. Il diario si scrive con Edit o
Write, mai dalla shell, altrimenti l'hook non lo vede.

**Prova.** 14 test dello script (`bash skills/journal/check-entry.test.sh`). Tre sessioni `claude -p
--plugin-dir .` in cartelle dello scratchpad, con GateGuard spento nel processo figlio:

- invocata la skill, voce di 25 righe scritta con Write: il messaggio arriva, col percorso vero;
- **`/compact` fra l'invocazione e la scrittura**: il messaggio arriva lo stesso;
- **`claude --resume` della prima sessione, senza reinvocarla**: l'hook non c'è. Scritto in testa
  alla skill: dopo un riavvio la si invoca di nuovo.

**Non provato:** `/resume` dall'interno di una sessione interattiva; Windows (Git Bash, `jq` spesso
assente: il ramo senza `jq` è coperto solo dal test).

`journal` non nomina Linear. Versione del plugin **2.4.0**.

## 2026-11-02 — `create-ticket-linear`: l'ottava skill, da atala

L'utente la voleva nel plugin. In atala stava in `.claude/skills/dnz-create-ticket-linear/` (113 righe,
4 commit). Il metodo sale invariato: capire l'intent, guardare codice e ticket aperti, contare le
storie, sezioni fisse, mostrare e salvare solo dopo l'ok.

**Esce dalla skill il blocco «Fatti di questo repo»**, che era metà del file: team Rawbot e progetto,
etichette di via `agents` e `bmad-planning` con SuperPlane, elenco delle etichette, assegnatario fisso,
stati `Icebox`/`Ready`/`Ticket`, bucket dei bug minori chiuso (RAW-52), percorso del registro dei
rinvii, meditatori e `.local-data/`. Al loro posto un §0 «Orientati» come nelle altre: legge il
`CLAUDE.md` del repo e chiede il resto a Linear (`list_issue_labels`, `list_issue_statuses`, `get_user
me`), dichiarando nella proposta ciò che ha scelto da sé. Il `CLAUDE.md` di atala quei fatti oggi non li
ha (ha solo la sezione SuperPlane): il prompt è in `MIGRAZIONE.md`. Generalizzati con un nome:
l'etichetta che fa partire un'automazione si chiama **etichetta di via**, e la regola «la mette
l'utente» resta.

**Restano, perché valgono ovunque:** assegnatario, etichetta di tipo e priority sempre presenti
(default 3); da 1 a 3 etichette di tipo e area; un bug che si vede è un ticket suo; niente `@nome` né
`#N` nudo; niente dati personali veri.

**Eccezione al principio del tracker, scritta.** Il principio dice che il tracker è una casistica e il
passo che lo usa si salta. Qui il ticket è lo scopo, non un passo: senza il connettore Linear la skill
**si ferma e lo dice**, e non ripiega su un file. Jira e GitHub Issues non sono scritti finché un repo
non li chiede. È l'unica delle otto che nomina Linear per costruzione.

**Nome:** `create-ticket-linear`, scelto dall'utente fra questo, `ticket` e `create-ticket`. Lega il
nome a Linear, coerente con l'eccezione qui sopra.

**Invocazione: aperta.** L'utente vuole che tutte le skill senza azioni irreversibili partano da sole.
Questa scrive fuori dal repo, ma il §5 non salva niente senza l'ok.

**La copia di atala si toglie** (scelta dell'utente), anche se oggi è l'unica che arriva a Claude web:
una fonte sola, e il web resta il punto 4 degli Aperti.

**La relazione «bloccato da» diventa obbligatoria** (stesso giorno, dal commento di una sessione di
atala che metteva il secondo di due ticket in sequenza in `Backlog` senza dire se l'avesse legato al
primo). La regola c'era già, ma come descrizione: ora un ticket in attesa di un altro ticket senza la
relazione non arriva alla proposta del §5, come uno senza assegnatario, e la sezione «Cosa manca» nomina
il ticket che blocca con il suo identificativo. Lo stato da solo dice che un ticket aspetta, non cosa.

**Non provato:** un giro vero con un repo il cui `CLAUDE.md` non dice niente di Linear (il §0 che
propone dai dati di Linear).

Versione del plugin **2.5.0**.

## 2026-11-02 — `deferred` diventa `deferred-triage`, e dice cosa non fa

Gli agenti la scambiavano per lo strumento con cui si scrive nel registro dei rinvii: un agente che
stava per rinviare un finding, o voleva «gestire» `deferred-work.md`, la sceglieva. Il modello decide
quasi solo dalla `description`, che diceva «registro dei rinvii» e niente su cosa la skill **non** fa.
Peggiorava le cose `create-ticket-linear`, che manda i finding tecnici «dove il repo tiene i rinvii».

- **`description` riscritta**: «triage periodico, a mano, del registro di BMAD»; non aggiunge voci e
  non serve a rinviare un finding, che è lavoro di BMAD e `bmad-loop`. La stessa cosa in un riquadro
  sotto il titolo. Il comportamento della skill non cambia.
- **Nome: `deferred-triage`**, scelto dall'utente perché si capisca dal titolo. Fra le due forme
  proposte (`deferred-triage`, `triage-deferred`) ho preso la prima: `/dnz:def` resta l'inizio da
  digitare, come prima. Cartella spostata con `git mv`, così la history segue il file.
- **Resta avviabile dal modello.** `disable-model-invocation` avrebbe tolto la confusione alla radice,
  ma va contro la scelta dell'utente sulle skill non distruttive; prima si prova con la descrizione.

Aggiornati i rimandi in `audit` (tre), `CLAUDE.md` e `MIGRAZIONE.md`, che ora ha in testa una nota per i
repo: `lifehacker/CLAUDE.md` riga 43 nomina ancora `/dnz:deferred`. Le voci vecchie di questo file
restano col nome di allora.

**Il nome vecchio smette di funzionare**, quindi è un cambio che rompe: `feat!:` e versione **3.0.0**.

## 2026-11-06 — `commit` e `create-branch`; l'attribuzione si blocca su tre livelli

Partiti da un `CLAUDE.md` di repo con circa 110 righe di convenzioni git e di release. Metà ripeteva le
skill; l'altra metà erano regole che l'utente applica uguali su tutti i repo. Quella metà diventa
**default del plugin**, così il `CLAUDE.md` si può accorciare; i fatti di quel repo (prefisso dei ticket,
comando di release, deploy, percorsi dei changelog) restano lì e qui non entrano. Il piano iniziale
era scritto su uno stato vecchio (v2.1.0, sette skill, `deferred`) ed è stato corretto prima di
partire: le correzioni sono le scelte qui sotto.

**`commit`, invocabile dal modello.** È la fonte unica: formato, scope come area dei file toccati,
provenienza, corpo, template degli strumenti, dove si committa, attribuzione. `merge`, `squash-story` e
`deferred-triage` rimandano a lei; il formato del merge commit resta in `merge`, quello del commit di
release è dello strumento. Invocabile perché gli agenti dei giri automatici devono caricarla da soli
prima di scrivere un messaggio. Novità rispetto a ciò che c'era: il codice condiviso prende l'area
condivisa anche se il lavoro è nato su un modulo; il ticket dell'epic sta sul merge e non sui commit di
story; subject entro 72 caratteri; sul default solo documenti, il prodotto passa da branch e PR.

- **La provenienza resta a quattro livelli**, con `(epic N)`. La prima stesura ne elencava tre e toglieva
  quello deciso il 2026-09-16 senza dirlo: non c'era un motivo, quindi resta.
- **`dnz` è l'eccezione al «sul default solo documenti»**: qui si committa su `main`, ed è scritto nel
  `CLAUDE.md` del repo, come la regola chiede.

**`create-branch`, invocabile dal modello.** Nome scelto dall'utente (la prima stesura diceva
`branch`). La prima stesura chiedeva `disable-model-invocation` «per coerenza» con `merge`, `release` e
`squash-story`; ma la coerenza vera è la regola del 2026-11-02: una skill senza azioni irreversibili
parte da sola. Aprire un branch non pusha e si annulla, e così serve anche ai giri di SuperPlane.
Naming di default `feature/<ticket>-<slug>`, `feature/<slug>`, `batch/<data locale>-<tema>`, `fix/<slug>`,
nessun branch per i soli documenti; vince quello del repo. Il riassunto dice se il branch nasce sopra
merge non ancora pushati, che con `merge` sono la norma.

**L'attribuzione, tre livelli.** Una skill invocabile non è garantita di essere caricata, quindi la
regola serve eseguibile. Ma il web non vede i plugin (2026-09-28): l'hook da solo lascia scoperto
proprio il caso cloud che motiva la regola. Verificato sulla documentazione corrente:

1. **`"attribution": false`** in `~/.claude/settings.json`. La chiave è `attribution`;
   `includeCoAuthoredBy` è deprecata dalla v2.0.62. `false` toglie trailer, testo della PR e link alla
   sessione, e richiede la v2.1.281 (qui 2.1.319). Vale in ogni file di impostazioni.
2. **La stessa chiave in `.claude/settings.json`, committata.** Una sessione cloud con un solo repo lo
   legge, hook compresi; **non** nei thread di un *project* cloud. È l'unica difesa che arriva al web.
3. **Hook del plugin**, `hooks/no-attribution.py`, come rete.

**L'hook gira in ogni sessione dove il plugin è installato**, a differenza di quello di `journal`
(2026-10-27), che si era scelto di tenere nel frontmatter perché misura solo i diari di chi invoca la
skill. Qui la regola vale in ogni repo, quindi la sede è il plugin. Scelte:

- **Stesso `hooks/hooks.json` del mod**: la reference dei mod ammette `hooks` accanto a `modules`.
  Exit 2 su `PreToolUse` blocca la chiamata e passa stderr a Claude: verificato sulla documentazione e
  dal vivo.
- **Interviene solo su `git commit`, `git merge` (anche `git -C <dir> …`), `gh pr create` e `gh pr
  edit`**; altrimenti esce subito. Le PR sono dentro perché l'harness ci mette il suo «Generated with».
- **Match stretto**: la riga deve cominciare con `Co-Authored-By:`, `Claude-Session:` o «Generated with
  Claude» (ammesso un simbolo davanti, l'emoji), a inizio riga o subito dopo le virgolette di un `-m`.
  Così un messaggio che *nomina* la regola passa, a partire da quello di questo commit.
  `Claude-Session:` non era nel piano: è la terza riga che l'harness aggiunge, e `attribution: false` la
  toglie insieme alle altre.
- **Legge il comando intero**, quindi `-m` ripetuti, heredoc e `-F -` sono coperti senza doverli
  scomporre; con `-F <file>`, `--file=` e `--body-file` legge il file, se esiste.
- **Non valida il formato del subject**: `bmad-loop` committa con template suoi durante i giri, e
  bloccarli romperebbe il giro. Il formato lo sistema `squash-story`.
- **Python 3, senza dipendenze**: JSON e regex in bash avrebbero chiesto `jq` e più fragilità.

**Limiti noti.** Se `python3` manca, l'hook esce con 127, che non blocca: la regola resta alle altre
due difese. Se manca il file `.py`, `python3` esce con 2 e bloccherebbe **ogni** Bash: succede solo con
un plugin rotto, perché i file viaggiano insieme. Non vede un commit fatto dentro uno script lanciato da
Bash, né uno scritto in un editor. Windows non provato. **Esiste solo dove il plugin è installato: da
chiarire con l'utente se è installato sulla macchina dove girano SuperPlane e `bmad-loop`.**

**Altre skill:**

- `squash-story`: «I messaggi» rimanda a `commit`; restano i template da ignorare (con quelli di
  `bmad-loop`), le decisioni di review nel corpo, la story come provenienza dei commit di story, il
  divieto di attribuzione nei body riscritti.
- `merge`: il conteggio dell'impalcatura prende anche `implemented and reviewed via bmad-loop` e
  `^Merge bmad-loop/`, e passa da `--oneline` a `--format=%s`, perché con l'hash in testa l'ancora `^`
  non avrebbe trovato niente. Esempio di batch; `fixes` e `refactor` ammessi come area trasversale;
  l'esempio con un'area e un ticket di un repo vero diventa neutro.
- `release`: nel bump, UI/CSS e testi sono `patch`, schema DB e migrazioni `minor`; un changelog conta
  solo se il meccanismo di release lo scrive, e uno fermo a molte versioni fa è un fossile da segnalare;
  nelle Novità titolo e voci tutti o niente; il commit di release è dello strumento.
- `deferred-triage`: un rimando a `commit` per il messaggio.

**Prova.** 23 test dello script (`bash hooks/no-attribution.test.sh`), scritti prima dello script e
falliti prima che esistesse. `claude plugin validate .` passa (gli avvisi sono quelli della directory
pubblica: README e icona). `claude plugin test .`: 34 su 34, con un fallimento intermittente nei test
della card (1 su 6 esecuzioni, poi 0 su 5), che non tocca l'hook. Dal vivo, `claude -p --plugin-dir .`
in un repo usa e getta: il commit con `-m 'Co-Authored-By: …'` è bloccato con il messaggio dell'hook,
quello che cita la regola passa. **Non provato:** il livello 2 in una sessione web; le due skill nuove in
un giro vero.

`commit` e `create-branch` non nominano Linear se non come esempio di tracker, e il passo che lo usa si
salta. Versione del plugin **3.1.0**.

## 2026-11-06 — l'attribuzione esce dal plugin: la spegne l'impostazione

**Rovescia i «tre livelli» della voce precedente**, lo stesso giorno. L'utente ha messo
`"attribution": false` nelle impostazioni utente, e con quella Claude Code non chiede più le righe:
il divieto nelle skill e l'hook che lo faceva rispettare non hanno più niente da fermare. Tolti:
`commit` §7, i rimandi in `merge`, `squash-story`, `release` e `deferred-triage`, l'hook
(`hooks/no-attribution.py`, i suoi test e la voce in `hooks/hooks.json`, che torna al solo `modules`).

**Cosa resta scoperto, detto una volta:** l'impostazione utente vale solo su questa macchina. Una
sessione cloud non la legge: lì le righe tornano, a meno che il repo non committi la stessa chiave in
`.claude/settings.json`. È una scelta del singolo repo, non del plugin.

Versione del plugin **3.2.0**.

## 2026-11-10 — `merge` e `squash-story` partono anche dal modello

**Rovescia in parte «Politica di invocazione» del 2026-09-25** e il «`merge` che non parte da solo,
voluto» del 2026-10-04. L'utente vuole che i modelli lancino merge e squash in automatico, nei giri
senza una persona che digita il comando. Tolto `disable-model-invocation: true` da `merge` e
`squash-story`; **resta solo su `release`**, che l'utente non ha nominato.

**Cosa tiene il freno, ora che non c'è più la digitazione.** Le skill non sono cambiate, e le loro
fermate sono quelle che contano:

- `merge`: non pusha di propria iniziativa (il passo 4 è una domanda con tre opzioni, e il push parte
  solo con la prima); non cancella il branch; si ferma se la history non è pulita (§1) e se un ticket è
  coperto solo in parte (§3);
- `squash-story`: si ferma sul raggruppamento finché l'utente non conferma (§2), sui commenti di riga
  aperti, sui merge dentro il branch, su un albero sporco che non è lavoro del branch; il gate del §5
  prova l'albero identico prima del force-push, e il tag permette di tornare indietro.

**Da sapere:** in un giro senza persona, il «aspetta la conferma» del §2 di `squash-story` e la domanda
del §4 di `merge` non hanno nessuno che risponda. Se il giro deve andare fino in fondo da solo, è una
scelta da scrivere nel prompt del giro (o nel `CLAUDE.md` del repo), non qualcosa che le skill
presumono. Il force-push dello squash è ora raggiungibile senza che l'utente abbia digitato il comando:
resta `--force-with-lease`, mai `--force`.

Nessuna delle due nomina Linear in modo nuovo. Versione del plugin **3.3.0**.

## 2026-11-18 — `superplane`: l'undicesima skill, sola lettura

Le sessioni di progetto non sapevano cosa succede in SuperPlane, il sistema che su rings prende i
ticket Linear con l'etichetta `agents` e li porta fino alla PR. Linear ne mostra metà (presa in carico,
domande, ripartenza, merge); i check, le esecuzioni dei flussi e gli errori stanno solo in SuperPlane.
Lo strumento c'è già: `sp`, gestito da `~/admin`, che sa fare solo GET.

**Le regole vengono dall'utente**, la skill le mette in procedura: lo stato vero è in `sp`; un ticket
aperto con `agents` e senza un task vivo è **bloccato**, non in coda, e lo sblocca la sessione di
`~/admin`; la domanda dello sviluppo sta nel check «Sviluppo» e si riporta intera; si risponde con un
commento su Linear sotto la domanda; se `sp` manca o nega l'accesso ci si ferma, senza `curl`, browser o
credenziali trovate sul disco.

**Scelte prese leggendo l'uscita vera di `sp`** (ATALA e PER, oggi):

- **`sp tasks <WS>` da solo mostra solo gli aperti.** RAW-128 ha un task in `draft` (43) e uno
  archiviato (33): partendo dal default il `draft` non si vede. La skill parte da `all`.
- **`draft` non è nelle regole dell'utente.** Dagli eventi del 43 è un task creato dal «Linear poller»
  e non ancora mandato a una linea. La skill lo riporta con l'età e, se è vecchio, chiede all'utente
  invece di decidere cosa significa. Non lo chiama bloccato.
- **`sp find` su un ticket senza task esce con 0** e una frase morbida («il poller non l'ha ancora preso
  o qualcosa lo blocca»). Il controllo si fa sul testo, e il verdetto è quello dell'utente: bloccato.
- **`sp task <WS> RAW-n` con più task mostra il più recente** e lo dice solo su stderr. La skill passa
  prima da `sp find`, poi chiede il task per numero.
- **Ogni errore di `sp` ferma la skill**, non solo «accesso negato»: chiave assente e SuperPlane che non
  risponde escono nello stesso modo (`sp: …`, codice 1), e nessuno dei tre si sistema da una sessione
  di progetto. L'eccezione è un argomento sbagliato.
- **Un check che dice «rilancia …»** (il 24 di ATALA ne ha uno `critical`) è un'istruzione per la
  sessione di `~/admin`: la skill la riporta e dice dove si agisce.
- **Niente chiavi, indirizzi o id d'organizzazione nella skill né qui.** Stanno nello script di
  `~/admin`; scriverli darebbe a una sessione proprio quello che la regola le vieta.

**Fatti di repo e fatti di SuperPlane.** La key del workspace (ATALA, PER) è un fatto del repo: il §0 la
cerca nel `CLAUDE.md` e, se manca, la ricava da `sp ws` o `sp find`. L'etichetta `agents` e la sessione
di `~/admin` invece sono fatti di **SuperPlane**, uguali per ogni repo, e la skill li nomina. È una
differenza voluta da `create-ticket-linear`, dove l'etichetta di via resta generica perché quella skill
serve anche dove SuperPlane non c'è; questa senza SuperPlane non ha niente da fare.

**Linear: facoltativo, come nelle altre.** Senza connettore si parte dal workspace e il confronto del §2
non si fa, ma la skill lo dice: altrimenti «nessun ticket bloccato» sembrerebbe un fatto controllato.
Su Linear scrive solo un commento che l'utente ha dettato, dopo averglielo mostrato; l'etichetta
`agents` non la tocca mai, perché metterla o toglierla fa partire o fermare SuperPlane.

**Invocazione: aperta.** Legge e basta, quindi rientra nella regola del 2026-11-02. La `description`
dice anche cosa non fa (non scrive, non sblocca, solo dove c'è `sp`), per la lezione di `deferred-triage`.

**Prova.** Letti con `sp` i casi che la skill descrive: RAW-147 (task 42 `open`, cinque check, PR #134),
RAW-128 (`draft` più archiviato), RAW-999 (nessun task), il check `critical` del 24, `sp runs` con un
nome di flusso con lo spazio. **Non provato:** una domanda vera dello sviluppo (oggi nessun check
«Sviluppo» non positivo, quindi la skill non ne descrive la forma); il confronto con Linear in un giro
vero; un `sp` che nega l'accesso; la skill su una macchina senza `sp`.

**Da fare:** il `CLAUDE.md` dei repo che usano SuperPlane (atala, perimetro) dovrebbe dire la key del
workspace. Il prompt è in `MIGRAZIONE.md` (sezione «SuperPlane»), non ancora eseguito.

Versione del plugin **3.4.0**.

## 2026-11-21 — `deferred-sweep-epic`: la dodicesima skill, da atala

L'utente la voleva nel plugin. In atala stava in `.claude/skills/dnz-sweep-epic/` (71 righe di skill,
68 di script, dal 2026-11-04). Fa una cosa sola che `bmad-loop` non sa fare: limitare uno sweep a
un'epic. `bmad-loop sweep` sceglie per id (`--only`) o per gravità, e `[sweep] auto = "per-epic"`
guarda tutto il registro. La skill ricava gli id dell'epic, li mostra, e dopo l'ok lancia
`sweep --only`.

**Confronto con `dnz-fix-batch` di subtxt**, che l'utente aveva chiesto prima di decidere: non è la
stessa cosa. `fix-batch` orchestra un lotto di difetti qualsiasi (retro, prove a mano, liste) con
subagent suoi, file di stato, review finale e PR in bozza; questa sceglie voci del registro e passa
la mano a `bmad-loop`, che prima verifica ogni voce sul codice (risolta, da fare, bloccata, decisione)
e poi chiude il registro da sé. Si sovrappongono solo sui rinvii di un'epic, e lì vince lo sweep.
`fix-batch` resta in subtxt; non è nel plugin.

**Nome: `deferred-sweep-epic`.** L'utente voleva un nome che non si confondesse con gli altri, anche
lungo. Sta accanto a `deferred-triage` quando si digita `/dnz:def`, e dice registro, sweep ed epic.

**Cosa è cambiato rispetto alla copia di atala**, ciascuna con la sua ragione:

- **I fatti di atala escono dallo script.** Il track `RAW-31` e la soglia «epic ≤ 6» erano scritti
  dentro. Ora c'è `--exclude <testo dell'origin:>`, ripetibile, e quale track escludere lo dice il
  `CLAUDE.md` del repo. In atala si esclude **solo** `track RAW-31 Alloggiati`: `track LEGACY
  presence-manager` è il principale (lo dice il suo `CLAUDE.md`), non un track da togliere. Escludere
  sempre invece che solo per epic ≤ 6 dà gli stessi risultati: misurato su tutte le epic da 1 a 35.
- **Il pattern delle epic era tarato su atala.** Misurato sui tre registri DW: atala 329 voci aperte,
  176 attribuite; subtxt 28 e 26; perimetro 26 e 14. Mancavano `Epic N` con lo spazio
  nell'`origin:` (le review delle PR in atala) ed `epica N` (perimetro).
- **I rinvii nati da un rinvio ereditano l'epic** (scelta dell'utente). Una voce senza epic sua
  prende quella della voce da cui viene, anche su più livelli, con un riparo dai cicli. Il rimando
  può avere tre forme: `origin: review di DW-24`, `source_spec: spec-dw-24-…`, oppure
  `spec-dw-<nome-del-gruppo>.md` senza numero. Il nome lo sceglie la sessione di sviluppo dello
  sweep, quindi il numero non è garantito: in atala 6 voci erano così (`spec-dw-restore-db-matches-dump`).
  Queste si risolvono con i `triage.json` dei giri (`.bmad-loop/runs/*/`), dove ogni gruppo ha nome e
  `dw_ids`; un file illeggibile si salta. Senza la catena il «secondo giro» della skill non vedeva
  proprio quello che il primo giro aveva rinviato: 7 delle 12 voci orfane di perimetro erano così.
- **Risultato in atala**, con `--exclude "track RAW-31"`: le voci aperte attribuite a un'epic passano
  da 176 a 205, e nessuna voce prima attribuita si perde (confronto vecchio/nuovo, epic per epic). Le
  107 voci di RAW-31 risultano escluse invece che orfane; le orfane vere sono 17, tutte migrate dal
  registro vecchio e nate fuori da un'epic (quick-dev, spec di singole funzioni). Le aggiunte
  controllate a mano: `Epic 6` e `Epic 18` nelle review delle PR, catene come DW-389 → DW-377 e
  DW-343 → il gruppo `restore-db-matches-dump` (DW-257…259).
- **Lo script dice anche quello che non prende o che va guardato**: quante voci aperte sono di
  nessuna epic, con gli id; quali nominano anche un'altra epic (`[anche epic M]`, 4 in atala); quali
  hanno già una riga `decision:`, cioè una scelta umana (`[decision: …]`: 59 voci aperte in atala, 6
  in perimetro, spesso il non-lavoro segnato da `deferred-triage` con `keep-open`).
- **Il §4 descriveva un lancio che non si usava.** La copia di atala diceva: in primo piano, senza
  `--no-prompt`, le decisioni le prende l'utente. Degli 8 sweep con `--only` in atala (dal
  2026-11-10, tutti `trigger: cli`; uno si è fermato all'avvio), 7 hanno `prompting: false`, che nel
  sorgente di `bmad-loop` 0.13.2 vale esattamente `not --no-prompt`; in uno, 6 decisioni sono state
  saltate (`decision-skipped-unattended`). Che siano partiti dalla skill non si può dimostrare. E un
  giro dura ore (da 40 minuti a quasi 5), mentre un comando in primo piano dell'agente si ferma a 10
  minuti. Il segnale di fine giro è `bmad-loop ls`, che vale anche se il comando ritorna prima. Ora due modi: lo lancia
  l'utente nel suo terminale, o l'agente in background con `--no-prompt`, e le decisioni saltate si
  danno dopo con `bmad-loop decisions`. Dal sorgente: `close` chiude subito, `build` e `keep-open`
  restano salvate per lo sweep successivo, che quindi va rilanciato.
- **Il costo si mostra prima dell'ok**: dai soli sweep precedenti del repo (le cartelle con
  `sweep.json`; inizio dal nome della cartella, fine e token dalla riga `run finished`), con l'ordine
  di grandezza di atala come riferimento.
- **§0 «Orientati»** come nelle altre: registro, formato DW, `bmad-loop` presente, track, branch di
  default. Fuori dal mondo C la skill si ferma.
- **Allineata a `deferred-triage`**: «nessun run in corso» si controlla con `bmad-loop ls`, come lì.
  Il «non scrivere a mano `deferred-work.md`, è del solo bmad-loop» contraddiceva `deferred-triage`,
  che nel mondo C chiude voci a mano (2026-10-06): ora dice che **questa skill** non lo scrive.
  `deferred-triage` ha una riga che rimanda qui.

**Uno script nel plugin, contro «Niente script nel plugin» del 2026-09-28.** Quella scelta valeva per
`deferred`, dove era caduto il lavoro che lo script doveva fare. Qui il lavoro c'è: il registro di
atala ha 396 voci e byte NUL, e attribuirle a occhio sbaglia. Lo script è Python 3 senza dipendenze,
come l'hook che c'era il 2026-11-06, e ha 33 test (`select_deferred.test.py`), scritti prima e falliti
prima che lo script esistesse, sulle tre forme di registro. Una review dedicata (`python-reviewer`) ha
trovato tre difetti veri, corretti con un test ciascuno: una voce spariva se un NUL le stava davanti
sulla stessa riga o se l'intestazione non aveva titolo; `spec-dw-2fa-…` era letto come rimando a DW-2;
`via` nominava anche rimandi che non portavano l'epic. Sistemati anche: un `#` qualunque chiude la voce,
un `triage.json` illeggibile si dice su stderr, fra due giri con lo stesso nome di gruppo vale il più
recente, `--exclude ""` è un errore. **Lasciati:** nessuna cache sulla catena (cicli già riparati,
catene vere corte) e una voce che può essere insieme dubbia e orfana. La skill lo richiama con
`${CLAUDE_SKILL_DIR}`: provato con un plugin finto e `claude -p --plugin-dir`, la variabile arriva
espansa nel testo della skill (e anche `${CLAUDE_PLUGIN_ROOT}`).

**Invocazione: aperta**, per la regola del 2026-11-02. Non è distruttiva: lo sweep committa su un
branch di lavoro e non pusha. È costosa, e il freno è la conferma del §3, che mostra id e costo.

**Linear:** non lo nomina.

**Non provato:** un giro vero della skill dal plugin; la skill in subtxt e in perimetro (lo script sì,
sui loro registri); `bmad-loop decisions` seguito dal secondo sweep che costruisce le risposte `build`
(letto nel sorgente, non visto girare).

**Da fare:** in atala togliere la copia locale e scrivere nel `CLAUDE.md` l'esclusione del track
RAW-31. Il prompt è in `MIGRAZIONE.md`.

Versione del plugin **3.5.0**.

## 2026-11-21 — `deferred-sweep-epic`: prima le domande, un solo giro che costruisce

Partiti da un testo suggerito all'utente, scritto su atala (il «5.2 Sweep dei rinvii dell'epic»).
Il metodo sale; i fatti di atala no. **Rovescia il «secondo giro» della voce precedente**, dello
stesso giorno.

**Cosa cambia nella skill:**

- **§3, una scelta prima della conferma.** Non tutte le voci certe valgono un giro da ore e milioni di
  token. La skill propone due liste, dentro e fuori, una riga per voce. Default: dentro gravità
  `medium` o più, bug di correttezza, voci da fare prima del rilascio, voci già decise per costruire;
  fuori rifiniture, limiti rari, ottimizzazioni, voci del merge, `keep-open`, voci di una storia
  futura. Le marcature («prima del rilascio», «prima del merge») le dà il `CLAUDE.md` del repo.
- **§4, un giro di sole domande prima di costruire**: `sweep --decisions-only --no-prompt`, poi
  `decisions --list --json`. Verificato nel sorgente di `bmad-loop` 0.13.2: con `--decisions-only` il
  giro si ferma dopo la fase delle decisioni (`sweep-decisions-only`) e non costruisce niente; con
  `--no-prompt` le decisioni restano in sospeso e `decisions` le elenca. Questo chiude il buco del modo
  «dall'agente» della voce di prima, che costruiva, saltava le decisioni e chiedeva un secondo giro.
- **Le risposte una per volta**, con `printf '<chiave>\n' | bmad-loop decisions` e un ricontrollo
  della lista. Dal sorgente: `decisions` pone le domande in sospeso in ordine, quindi una risposta
  passata da stdin va alla prima; con più risposte in fila una domanda che cambia posto prende la
  risposta di un'altra.
- **Le domande coperte da una regola scritta le risponde l'agente**, e lo dice nel riassunto con la
  regola usata. Il testo di partenza diceva «scarta e risolvi da solo»; qui serve una regola **scritta**
  (il `CLAUDE.md` del repo o una `decision:` registrata), altrimenti l'agente decide al posto
  dell'utente senza traccia. Le altre vanno all'utente in un messaggio solo, con la raccomandazione.
- **§5, un solo giro che costruisce.** Un secondo giro solo se la costruzione si ferma su un dubbio
  nuovo. Le voci nate durante il giro non si inseguono: restano allo sweep della prossima epic o a
  `deferred-triage`. Ragione: il costo (da 8 a 17 milioni di token a giro in atala), e un giro in più
  per voci appena nate, di solito minori, raramente lo vale. La catena dello script resta: serve a
  riconoscerle e a prenderle nello sweep dopo.
- **`--only` con un id chiuso rifiuta l'intero giro** («--only ids must exist and be open», dal
  sorgente). Il §4 chiude voci (risolte nel codice, risposte `close`), quindi il §5 rilancia lo script
  e passa solo gli id ancora aperti.

**Cosa non è salito, e perché:**

- **I fatti di atala** (check-in inviato che non si modifica, data di nascita mai salvata su presenza o
  meditatore, il nome dell'utente): sono regole di dominio di quel repo e vanno nel suo `CLAUDE.md`. La
  skill li legge al §0. Prompt in `MIGRAZIONE.md`.
- **«Diventano un criterio di quella storia in `epics.md`»**: scrivere nei documenti di pianificazione
  esce dal perimetro della skill. Resta una proposta all'utente; la voce resta aperta.
- **tmux**: è un fatto di macchina. La skill dice «in background» e usa `bmad-loop ls` come segnale di
  fine, che vale comunque lo si lanci.

**Non provato:** `printf | bmad-loop decisions` su una decisione vera (oggi atala non ne ha in sospeso,
e da qui atala non si scrive): la prova è nel prompt di atala. Né un giro intero §3–§5.

Versione del plugin **3.6.0**.

## 2026-11-23 — `resolve-epic-retro`, e lo sweep che vede la retro

Partiti da tre buchi visti a fine dell'Epic 36, prima di far partire la successiva:

1. **Ordine.** Le azioni della retro entrano nel registro solo quando parte un giro di
   `bmad-loop sweep` (commit `chore(sweep): ingest retro action items`), e non c'è un comando a parte.
   La skill sceglieva le voci prima di quel giro, quindi le azioni della retro non c'erano.
2. **Il report della retro non lo leggeva nessuno.** Nel registro entrano le azioni; le domande aperte
   e i finding rinviati che nessuna azione nomina restavano solo nel report.
3. **I consigli per le storie future si perdevano.** `bmad-build` il registro lo scrive e non lo
   legge: un consiglio arriva a una storia solo se diventa un suo criterio in `epics.md`. DW-421 era un
   consiglio per l'Epic 36, è rimasto nel registro e l'epic è finita senza tenerne conto.

**Verificato nel sorgente di `bmad-loop`** (`sweep.py`, `sprintstatus.py`), e cambia il disegno
rispetto a come il problema era stato descritto:

- le azioni non vengono dal report ma dalla **board**, `action_items:` di `sprint-status.yaml`. Entra
  ogni elemento con un `id` e non `done` (senza badare alle maiuscole), con `origin: retro action item
  <id>`, gravità sempre `low`, e una volta sola: un gemello di qualunque stato, anche archiviato, la
  ferma;
- solo all'inizio di un giro nuovo (ciclo 1, nessun triage in cache), e per **tutte** le epic della
  board; in un progetto v7 senza board non entra niente;
- le voci appena copiate non passano dal triage di quel giro: `--only` è stato scritto prima che
  esistessero;
- un elemento senza `id` non entra mai. In atala le azioni vecchie (epic 11, per esempio) non hanno
  `id`; dall'epic 22 sì.

**Il confine fra le due skill è «sta nel registro o no»**, scelto con l'utente. All'inizio si era detto
«viene dalla retro o no», ma un'azione della retro che spetta all'utente entra nel registro: con quel
confine la stessa domanda sarebbe arrivata due volte, dalla skill della retro e dallo sweep.

- **`resolve-epic-retro`** (nome scelto dall'utente): solo ciò che non entra nel registro. Domande
  aperte non coperte da un'azione con `id`, finding rinviati che nessuna azione nomina, consigli per una
  storia futura, azioni senza `id`. Toglie le domande che hanno già una risposta scritta, porta le altre
  in un messaggio solo, e manda in `epics.md` i consigli con `bmad-correct-course`.
- **`deferred-sweep-epic`**: tutto il registro **dell'epic**, comprese le azioni della retro, che lo
  script attribuisce all'epic perché l'`origin:` contiene `epic-N`. Provato su subtxt, epic 9: le otto
  azioni della retro (DW-207…214) sono fra le certe.

**`bmad-correct-course`, nella conversazione principale.** È interattivo e un subagent non risponde
ai suoi menu. **Rovescia** il «resta una proposta all'utente; la voce resta aperta» del 2026-11-21:
quella proposta a parole è il modo in cui DW-421 si è perso. `epics.md` resta vietato a mano.

**Nello sweep le voci di una storia futura sono domande**, non lavoro da costruire (dall'utente): vanno
al §4 nel messaggio unico e poi a `bmad-correct-course`. Restano aperte nel registro finché la storia
non è costruita, e le chiude uno sweep che le trova risolte nel codice. Avevo proposto che le chiudesse
`deferred-triage`: sbagliato, `deferred-triage` chiude solo ciò che trova fatto nel codice, e qui non
c'è niente da chiudere prima del tempo.

**Le azioni della retro non si scartano per la gravità**: nascono tutte `low`, e il default del §3 le
avrebbe messe fuori. Lavoro sul codice o decisione: dentro. Passo dell'utente (CI, `policy.toml`,
prove dopo il merge): fuori, «resta a te».

**Il controllo lo fa lo script**, come chiedeva l'utente, e non è un passo da ricordare. Con `--board`
(di default `sprint-status.yaml` accanto al registro) stampa sempre due righe: «Retro da copiare nel
registro: k (id…)» e «Retro senza id». Sempre, anche a zero e con la board assente: un passo che tace
è indistinguibile da uno che non gira (2026-09-22). Se k > 0 la skill lancia **un** giro di sole
domande su **un solo** id dell'epic, che copia le azioni con un triage di una voce, e rilancia lo
script. Se l'epic non ha nessun id da dare a `--only`, si ferma: mai un giro senza `--only`.

**Un sottoinsieme di YAML, senza dipendenze.** Lo script resta Python 3 standard. Legge solo `id`,
`epic` e `status` degli elementi di `action_items:`. Due trappole trovate confrontandolo con PyYAML
sulle sette board vere: in atala una riga di continuazione di `action:` comincia con `- ` (ora un
elemento nuovo comincia solo alla rientranza del primo), e in lifehacker uno `status: done  # …` ha un
commento in coda. Dopo le correzioni le 443 azioni coincidono con PyYAML su tutte e sette. L'epic
viene dal campo `epic:` o, se manca, dall'`id`. In perimetro, epic 5, lo script ha trovato un'azione
`open` (`epic-5-retro-item-34-…`) che manca davvero sia dal registro sia dall'archivio.

**Prova.** 42 test (`select_deferred.test.py`): i 9 nuovi scritti prima e falliti prima del codice.
**Non provato:** una retro vera chiusa con la skill nuova; `bmad-correct-course` lanciato da una delle
due skill; il giro di sole domande su un id che copia le azioni (letto nel sorgente, non visto girare).

Nessuna delle due nomina Linear. Versione del plugin **3.7.0**.

## 2026-11-23 — `deferred-sweep-epic` e `resolve-epic-retro`: meno testo, la copia della retro è un passo

Una rilettura chiesta dall'utente («sono abbastanza semplici da seguire o c'è bloat?»). Il metodo non
cambia; cambia dove sta il testo.

- **La copia delle azioni della retro diventa il §2b.** Era l'ottavo punto dell'elenco che descrive
  l'output dello script, cioè il posto dove un agente lo salta più facilmente, ed è proprio il buco da
  cui è nata la voce precedente. Ora è un passo numerato, da saltare solo se la riga dice 0.
- **Il §2 non spiega più come lo script risolve la catena** (le tre forme di rimando, i `triage.json`,
  `--runs`): al modello serve cosa fare di ogni riga, non come è calcolata. Il come sta nella voce del
  2026-11-21 e nei test.
- **Le descrizioni si accorciano**: sono l'unico testo nel contesto di ogni sessione, e quella dello
  sweep raccontava tutta la procedura. Il riquadro «Cosa non è» dello sweep si fonde con l'introduzione
  e con «Non fare»; «mai un giro senza `--only`» resta nel §3 e in «Non fare».
- **Lasciati:** i numeri di costo di atala (ordine di grandezza voluto, 2026-11-21) e il paragrafo su
  `bmad-correct-course` ripetuto nelle due skill, perché ognuna deve reggersi da sola.

Versione del plugin **3.7.1** (patch, chiesta dall'utente: il comportamento non cambia).

## 2026-12-11 — `release`: i branch di ambiente non si propongono mai, e il filtro sta nei comandi

Da tempio-portal: c'è un ramo `production` che segue la produzione e che muove solo il workflow
`promote.yml`, in avanti, copiando `main`. Per git è quindi **sempre mergiato**: il §8b lo metteva
nel gruppo dei sicuri, a conferma unica, e su `origin` (§8d). `-d` non lo ferma, perché è mergiato
davvero. Il `CLAUDE.md` del repo lo dice già («non si cancella nella pulizia dei rami»), ma il §8 non
lo leggeva. Il buco era doppio: la categoria mancava, e l'elenco «Cosa non si tocca mai» (§8e) stava
**dopo** i comandi senza filtrarli.

- **Nuova categoria nel §8e: i branch di ambiente** (`production`, `staging` e simili).
- **La lista `KEEP` si costruisce nel §8a**, prima di ogni lista: nomi noti (ambiente e manutenzione),
  più i rami che il `CLAUDE.md` del repo protegge e quelli che un workflow segue o muove (`grep` su
  `branches:` e `git push` in `.github/workflows/`). I comandi del §8b la tolgono con `grep -vxE`,
  il §8c la salta.
- **Perché i nomi noti anche senza prova:** escludere per errore costa un branch che resta lì;
  includere per errore spegne un ambiente. L'errore che si sceglie è il primo.
- **Perché non basta la regola del §0** («la documentazione del repo vince»): parla di come si
  rilascia, e un agente al §8 non torna a rileggerla per la pulizia. Il filtro dentro il comando non
  dipende dal ricordarsene.

Provato in sola lettura su tempio-portal, simulando il default dopo il merge dell'epic: la lista
vecchia conteneva `origin/production`, la nuova no. Nessun riferimento a Linear.

Versione del plugin **3.7.2**.

## 2026-12-14 — le skill di BMAD valgono anche per v7

Da tempio-portal, BMAD v7 con l'albero dei ticket: `resolve-epic-retro` cercava
`implementation-artifacts/epic-N-retro-*.md`, la board con `action_items` e `bmad-correct-course`, e
non trovava niente. In v7 la retro sta nella cartella dell'epic (`<slug>-retrospective.md`), le storie
in `tickets/` con `tickets.toml` e `tickets.py`, il registro nella cartella dell'initiative, ed epic e
storie le cambia la PO (`bmad-agent-po`). L'utente ha dovuto scrivere a mano nel registro i rinvii
della retro dell'E02.

**Verificato nel sorgente di `bmad-loop` 0.13.2**, ed è il fatto che decide il resto: in v7
`_ingest_retro_action_items` non legge niente (`ingest_cause="no-board"`, «its retro action items are
prose in the epic retrospective, which nothing can read as records»). Il registro sta
nell'initiative attiva (`deferredwork.py`). Quindi in v7 **nessuno strumento porta la retro nel
registro**, e la divisione «allo sweep / qui» del 2026-11-23 non ha una metà.

- **Le skill parlano per concetti** (il report della retro, l'elenco delle storie, il registro dei
  rinvii, chi modifica le storie), e il §0 ha una tabella v6 / v7 che li traduce in percorsi. v6 si
  riconosce da `implementation-artifacts/` con `sprint-status.yaml`, v7 da `initiative-*/tickets/`
  e `tickets.py`. **Nessuna delle due: ci si ferma.** La tabella è ripetuta nelle due skill della
  retro, perché ognuna deve reggersi da sola (2026-11-23).
- **Le regole di v6 restano, con l'equivalente v7 accanto**: `epics.md` solo con
  `bmad-correct-course` (v6), ticket e storie solo con la PO (v7). Sempre nella conversazione
  principale: anche la PO è interattiva.
- **In v7 `resolve-epic-retro` scrive nel registro** (nuovo §3). **Rovescia per v7** il «non scrive
  nel registro» del 2026-11-23, che reggeva solo perché `bmad-loop` copiava le azioni con `id`. Solo
  voci nuove, nel formato di `deferred-work-format.md` (che ammette voci scritte a mano), con il
  controllo dei doppioni, dopo l'ok dell'utente nello stesso messaggio delle domande, e con
  `bmad-loop validate` dopo. `origin: retro action item <slug> <id dell'azione>, <data>` e
  `source_spec:` sul report: lo script le riconosce dallo slug. Proposta mia, poi confermata dall'utente. In v6 non cambia niente.
- **La divisione parte dal responsabile che la retro dà a ogni azione** (deciso con l'utente). Il
  modello di `bmad-retrospective` chiede azioni «owned», ma non fissa la forma: in tempio è una
  colonna «Chi» con parole libere («Daniele», «Sofia, con Daniele», «ciclo di sviluppo»,
  «`/dnz:deferred-sweep-epic`»). Quindi la skill cerca il responsabile in qualunque forma e lo usa
  come primo indizio, non come regola: se manca o contraddice il testo decide dal testo, e dice dove
  si è scostata dalla retro. Scelta con l'utente anche la scrittura nel registro (punto sopra), contro
  l'alternativa di preparargli il testo da incollare: decide lui in entrambi i casi, ma così la copia
  non tocca a lui e il risultato si controlla.
- **`deferred-sweep-epic` in v7**: §1 con `tickets.py status <slug>`; il §2b non lancia il giro che
  copia le azioni (non le copierebbe) e, se la retro non ha voci nel registro, chiede se lanciare
  prima `resolve-epic-retro`, senza scriverle lei.
- **`select_deferred.py --tickets <tickets.toml dell'initiative>`.** In v7 l'epic N è l'`id` di un
  `[[epic]]`, e le voci la nominano con lo **slug** nel percorso (`tickets/<slug>/…`), non con un
  numero. Lo script legge `id` e `slug` (un sottoinsieme di TOML, come per la board) e riconosce lo
  slug come parola intera, più `E<N>` ed `epic N`. **I pattern numerici di v6 in v7 non si usano**:
  `epic-70-30-e-stima-dell-iva` avrebbe dato le epic 70 e 30. Uno slug prefisso di un altro
  (`epic-x` e `epic-x-bis`) non prende le voci dell'altro. Il registro di default diventa quello
  dell'initiative; `--board` con `--tickets` è un errore; un'epic che il file non ha esce con 1. Al
  posto delle due righe sulla board ne stampa due v7: niente board, e quante voci dell'epic vengono
  dalla retro (di qualunque stato).
- **I piani dei gruppi in v7 si chiamano `plan-dw-<nome>.md`**, non `spec-dw-`: trovato provando lo
  script sul registro vero, dove tre voci risultavano di nessuna epic. Ora la catena li segue.
- **`squash-story`**: in v7 l'SHA di partenza è `baseline_revision:` nel piano della storia, non
  `baseline_commit:` nel file della storia (verificato su tempio). **`deferred-triage`**: il §0 trova il
  registro anche in v7. Il comando che verifica l'SHA accetta tutti e due i campi e toglie le
  virgolette, che in v7 ci sono: provato su un piano di tempio. Verificati in `tickets.py` lo stato
  `dropped` e dove si legge l'initiative attiva (`[core] active_initiative`, di solito in
  `_bmad/custom/config.user.toml`; senza, la sola initiative presente).
- **Descrizioni** senza nomi di file di v6: `resolve-epic-retro` non dice più `epics.md`, lo sweep
  dice «v6 o v7».

**Prova.** 52 test (`select_deferred.test.py`): i 10 nuovi di v7 scritti prima e falliti prima del
codice. Su tempio-portal, in sola lettura: epic 2 → 12 certe, fra cui le 11 voci della retro E02
scritte a mano, e DW-30…32 via i piani dei gruppi; epic 1 → 5 certe. Resta di nessuna epic DW-13: il
suo gruppo ha un nome nel `triage.json` e un altro nel piano, e lo script non indovina. **Non
provato:** un giro vero di `resolve-epic-retro` in v7 (il §3 che scrive nel registro, la PO lanciata
dalla skill); lo sweep v7 da capo con la skill.

Nessun riferimento nuovo a Linear. Versione del plugin **3.8.0**.

## 2026-12-14 — lo sweep parte dal responsabile delle azioni della retro

Stesso buco appena chiuso in `resolve-epic-retro`, visto dall'altra parte. In v6 `bmad-loop`, quando
copia un'azione della retro nel registro, scrive il responsabile nella `reason:` (`owner Dani`), ma il
§3 di `deferred-sweep-epic` decideva «dentro o fuori» solo dal testo dell'azione. Pesa: nelle board
di subtxt il responsabile è «Dani» in 56 azioni su 67, in perimetro in 20 su 36. Sono quasi tutte
decisioni o passi dell'utente, e uno sbaglio mette in un giro da ore una voce senza codice da scrivere.

- **§3 dello sweep:** il responsabile è il primo indizio. Ciclo di sviluppo → dentro; una persona →
  dentro se chiede una scelta (la porta il §4), fuori se è un suo passo; misto → dentro, con la
  decisione al §4. Senza responsabile, o se contraddice il testo, decide il testo, e la skill lo dice.
- **`resolve-epic-retro` scrive `owner <chi>` in fondo alla `reason:`** delle voci v7, nella forma di
  `bmad-loop`, così lo sweep lo legge allo stesso modo nelle due versioni.

Deciso con l'utente. Nessun riferimento a Linear. Versione del plugin **3.8.1**.

## 2026-12-14 — revisione delle due skill della retro e dello sweep

Due subagent in sola lettura, uno per skill, sui repo veri (tempio, subtxt, perimetro) e sul sorgente
di `bmad-loop` 0.13.2. Tre rilievi li ho riverificati a mano: `validate` rifiuta l'albero sporco
(`cli.py:1118`), `decisions` non gestisce la fine dell'input (l'unico `except EOFError` è in
`_confirm`), DW-247 di subtxt risultava dell'epic 15.

**Due scelte dell'utente, che rovesciano parti delle voci di oggi:**

- **`resolve-epic-retro` scrive nel registro anche in v6**, per ciò che `bmad-loop` non copia (i
  rilievi rinviati senza azione, le azioni senza `id`). Prima in v6 il §3 si saltava e quel lavoro non
  andava da nessuna parte: un buco che c'era già dal 2026-11-23 (subtxt, retro dell'epic 13: sette
  rinvii così). Rovescia l'«in v6 non cambia niente».
- **I doppioni prendono una riga `seen-again:`**, come vuole `deferred-work-format.md`, invece di
  essere scartati. È l'unico caso in cui la skill tocca una voce che c'è già, e solo per aggiungere
  quella riga.

**`resolve-epic-retro`, il resto:**

- **`origin: retro <epic> <id nel report>`**, non più `retro action item …`: il lavoro rinviato sono
  soprattutto rilievi (R3, R9), che azioni non sono. `<epic>` è `epic-N` in v6, lo slug in v7: lo
  script li riconosce tutti e due (due test di contratto). `owner` solo se è una persona o il ciclo di
  sviluppo: un nome di strumento (`/dnz:deferred-sweep-epic`, che la retro di tempio usa) allo sweep
  non serve.
- **Dopo aver scritto: lo script, il commit, poi `validate`.** `validate` controlla solo leggibilità e
  `gate:` del registro, non la forma delle voci; la prova vera è che le voci nuove compaiano fra le
  certe, segnate `[retro]`. Senza commit `validate` e lo sweep si fermano sull'albero sporco.
- **Prima si tolgono le cose già fatte** (il giudizio aggiornato della retro E02 ne dà cinque).
- **Il controllo dei doppioni** guarda `location:`, sostanza e l'id del report in tutta la voce,
  archivio compreso: le voci scritte a mano citano il rilievo nella `reason:`.
- **Tre parti del report che non arrivavano a nessuno** diventano domande: il giudizio da confermare,
  le decisioni tecniche solo proposte, le azioni della retro precedente non fatte. Le richieste di
  chiudere o riscrivere una voce del registro vanno a `deferred-triage` o all'utente.
- Approvazione parziale e voci condizionate a una risposta: dette. Tolto l'elenco dei nomi di
  sezione, che era impreciso («Giudizio», non «Verdetto»). Description accorciata.

**`deferred-sweep-epic`:**

- **`printf | bmad-loop decisions`**: con altre domande in sospeso esce con 1 e `EOF when reading a
  line` dopo aver registrato la prima. La skill ora lo dice normale e vieta di ripeterlo senza
  rileggere `--list`: le chiavi sono le stesse in ogni domanda, e la stessa cifra andrebbe alla
  successiva. La «prima» è quella con il numero DW più basso (`sorted` per id in `decisions.py`).
- **Stati di un giro**: oltre a `finished` e `stopped`, `paused` (aspetta una persona) e `crashed`,
  `interrupted`, `unknown` (ci si ferma).
- **«run finished» conta unità** (triage e gruppi), non voci chiuse.
- **Le voci della retro** si riconoscono da `[retro]`, in qualunque forma; la regola «nascono `low`,
  non scartarle per gravità» vale solo per quelle copiate da `bmad-loop`. Le voci `non-work:` (62
  aperte in subtxt, definite nell'intestazione del suo registro) vanno fuori; il §0 dice di leggere
  l'intestazione.

**Lo script** (60 test, gli 8 nuovi scritti prima e falliti prima del codice):

- l'epic di un'azione copiata da `bmad-loop` viene solo dal suo id: il resto dell'id è il testo
  dell'azione, e DW-247 (`epic-11-retro-item-56-prova-a-mano-dell-epic-15-…`) finiva nell'epic 15;
- aperta è ogni voce con `status:` che comincia con `open`, come per `bmad-loop` (`deferredwork.py`);
- i nomi dei gruppi si leggono anche dagli eventi `bundle-start` dei `journal.jsonl`. **Corregge la voce
  di oggi su DW-13**: «lo script non indovina» era sbagliato, il nome vero del piano sta nel journal.
  Ora DW-13 risulta dell'epic 1 (via DW-9, in tempio via DW-1 nel test);
- note `[retro]` e `[non-work: …]`; la board di default è accanto al registro, non nella cartella da
  cui si lancia lo script; un pattern doppio e due stili di tipi tolti.

**Lasciati, plausibili ma non verificati:** una voce che chiede una scelta e che il triage mette in
`skip` o `blocked` (la domanda non arriverebbe a nessuno); `[sweep] repeat = true`, che farebbe
ripetere il giro finale (oggi `false` in tutti e tre i repo).

**Non provato:** un giro vero di nessuna delle due skill dopo queste modifiche.

Nessun riferimento nuovo a Linear. Versione del plugin **3.9.0**.

## 2026-12-14 — `resolve-epic-retro`: ciò che ferma i giri non va nel registro

Da tempio-portal. La retro di E03 aveva visto due prove instabili; la skill le ha portate nel registro
con gravità `low`. Il giro dopo di `bmad-loop` si è fermato su una di quelle e ha rinviato una storia
giusta. Il registro è il posto delle cose che possono aspettare uno sweep, e questa non poteva.

- **§1:** prima di ogni altra divisione, ciò che ferma i giri automatici (una prova instabile, un
  controllo che fallisce senza colpa della storia) diventa un punto della storia di correzione della
  retro o una storia nuova (§4), anche se in v6 ha un `id` nella board o è già nel registro. Al §2 si
  mostra per primo.
- **Fuori dalla skill, scelto con l'utente:** dove cercare la causa (stato condiviso fra le prove,
  date sull'ora del momento) e come correggerla (spazio proprio per ogni giro e pulizia alla fine, mai
  svuotare lo spazio condiviso, mai alzare i tempi o ripetere la prova). Sono regole di chi scrive le
  prove, non dello smistamento, e vengono da un repo solo: vanno nel `CLAUDE.md` di tempio
  (`MIGRAZIONE.md`). Se si ripresenta altrove, si riconsidera.

**Non provato:** un giro vero dopo la modifica. Nessun riferimento a Linear. Versione del plugin
**3.9.1**.

## 2026-12-16 — chi risolve una voce del registro la segna; `deferred-triage` non è il marcatore

Da tempio-portal. Una regola scritta per il suo `CLAUDE.md` diceva: lo sweep propone come non-lavoro
una voce di processo e, se l'utente è d'accordo, «la segna `/dnz:deferred-triage`». Ma
`deferred-triage` è il triage di **tutto** il registro (verifica ogni voce aperta contro il codice e
riscrive il piano), non accetta id, e lanciata per tre voci rifarebbe tutto il giro. La regola non
era sbagliata per caso: ce l'hanno insegnata le nostre skill. `deferred-sweep-epic` diceva «chiudere
una voce a mano è il lavoro di `/dnz:deferred-triage`» e `resolve-epic-retro` «chiuderla è di
`/dnz:deferred-triage`»: ogni skill che voleva segnare una voce rimandava lì, e chi legge capisce che
quella sia la skill che segna. La `description` di `deferred-triage` («marca il finito e il
non-lavoro») lo confermava. Anche la prima risposta di questa sessione ha ripetuto il rimando.

**Il principio, dall'utente:** chi risolve una voce, con l'ok dell'utente, la segna nel registro
subito, senza rimandarla. Il vincolo è la struttura del file: si scrive solo ciò che il formato di
`bmad-loop` (`deferred-work-format.md`) prevede su una voce che c'è già, cioè `status: done <data>`
più `resolution:`, una riga `decision:`, una riga `seen-again:`; oppure la marcatura del non-lavoro
che l'intestazione del registro definisce (subtxt: `non-work:`). `gate:`, `origin:`, `source_spec:`,
`severity:`, `location:`, `reason:`, titolo e id non si toccano, e il non-lavoro resta `status: open`
con `decision: <data> keep-open — non-lavoro: …`, la forma fissata il 2026-10-06.

- **`deferred-sweep-epic`, §3 e nuovo §3b.** Le liste diventano tre: dentro, fuori, **non-lavoro**
  (voci che non diventeranno mai codice: un limite accettato, un caso che una regola scritta del repo
  esclude, una voce da lasciare all'uso vero). Dopo l'ok il §3b le segna, rilancia lo script (devono
  comparire con `[decision: …]` o `[non-work: …]`) e committa, perché il giro del §4 vuole l'albero
  pulito. Le altre voci fuori restano aperte senza segno. **Rovescia** il «non scrivere nel registro
  dei rinvii» della skill (2026-11-21), che l'utente ha detto vecchio.
- **`resolve-epic-retro`, §1 e §3.** Quando la retro dice che una voce che c'è già è fatta, superata
  o non-lavoro, la skill la propone al §2 e dopo l'ok la chiude (`status: done` +
  `resolution: … (retro <epic> <id>)`) o la segna; lo stesso per un'azione già fatta che ha ancora una
  voce aperta. Al §2 dice se una di quelle voci ha un `gate:`, perché chiuderla sblocca una storia.
  Riscrivere una voce resta dell'utente: il formato non lo permette. **Rovescia** «Non chiudere né
  riscrivere voci» (2026-12-14) nella sua prima metà, e il «chiuderla è di `deferred-triage`».
- **`deferred-triage`**: la `description` dice «di tutto il registro» e che non si lancia per
  chiudere o segnare voci singole; un riquadro sotto il titolo dice chi le segna. Il comportamento
  non cambia. Come il 2026-11-02, si prova prima con le parole e non con `disable-model-invocation`.
- **Non cambia** il 2026-11-23 sulle voci di una storia futura: restano aperte finché la storia non
  è costruita, e le chiude uno sweep che le trova risolte nel codice. Lì non c'è niente di risolto da
  segnare.

**Il criterio di tempio non entra nelle skill.** Il prompt di tempio chiedeva un passo che rilevasse
«un criterio di cosa entra» nel `CLAUDE.md`. Esiste in un repo solo, e la regola del 2026-12-14 vale
anche qui: va nel `CLAUDE.md` di tempio, e lo sweep lo legge già fra le regole del repo. La lista del
non-lavoro è generica e lo nomina solo come esempio.

**Aperto:** ciò che ferma i giri e ha già una voce nel registro (2026-12-14) passa a una storia; la
voce andrebbe chiusa quando la storia è fatta. Il formato ha `closes_deferred:` nella storia, che
`bmad-loop` usa per chiudere la voce al commit, ma nessuna skill la scrive e in v7 non è verificato
dove si legge. Oggi la skill lo dice al §5.

**Prova.** Lo script del §2 su un registro di prova: una voce con la riga `decision: … keep-open —
non-lavoro: …` sotto lo `status:` compare fra le certe con la nota `[decision: …]`, una chiusa con
`status: done` + `resolution:` sparisce dalle aperte. I 60 test dello script passano (lo script non
è cambiato). **Non provato:** un giro vero di nessuna delle due skill con i passi nuovi;
`bmad-loop validate` su un registro con le righe scritte così (il formato le prevede; il 2026-10-06
una `decision:` scritta a mano passava `validate`).

Nessun riferimento a Linear. Versione del plugin **3.10.0**.

## 2026-12-17 — una voce la chiude chi la risolve, anche fuori dalle skill

Il giorno dopo, da atala-portal. Una sessione normale, nel mezzo di una PR, ha verificato che DW-534
non si presenta (la build vera non si rompe) e ha proposto di chiuderla «con `/dnz:deferred-triage`,
che possiede il registro». Due cause:

- **La sessione era nata alle 22:06, la 3.10.0 è arrivata alle 22:09.** Le `description` si caricano
  all'avvio: vedeva quella vecchia («marca il finito e il non-lavoro»), e dentro ha caricato le skill
  dalla cartella della 3.9.0. «Possiede il registro» non è scritto da nessuna parte: l'ha dedotto.
- **Anche la 3.10.0 lasciava il buco.** Diceva «le segna la skill che le risolve», ma qui non c'era
  nessuna skill: una sessione qualunque aveva verificato la voce. Il principio di ieri stava solo nel
  `CLAUDE.md` di dnz, che gli altri repo non leggono, e dentro sweep e retro. L'unico testo che ogni
  sessione di ogni repo vede è la `description`.

**Fatto:** la `description` di `deferred-triage` dice che una voce la chiude chi l'ha risolta o
verificata, **anche una sessione qualunque**, nello stesso cambio; il riquadro sotto il titolo lo
ripete con la forma (`status: done <data>` più `resolution:`) e dice che il non-lavoro, essendo una
scelta, si segna solo dopo l'ok dell'utente. Il comportamento della skill non cambia. Precisa la voce
di ieri: la chiusura di una voce risolta da un fix o da una prova non chiede un ok a parte, il
non-lavoro sì.

**Fuori da dnz:** il `CLAUDE.md` di atala diceva «un fix che risolve una voce la chiude nello stesso
cambio», che non copre una voce chiusa da una prova. Va allargato dalla sessione di atala; il prompt
l'ha avuto l'utente.

Nessun riferimento a Linear. Versione del plugin **3.10.1**.

## 2026-12-19 — `health-check`: la quattordicesima skill, da un prompt dell'utente

L'utente aveva un prompt per una valutazione completa di un repo cresciuto in fretta (architettura,
scalabilità verso nuovi moduli, revisione del `CLAUDE.md`), e ha chiesto che differenza ci fosse con
`audit`. Sono due lavori: `audit` riparte dal giro prima e guarda delta e tracking; il prompt guarda
tutto il repo, senza memoria, e fa tre cose che `audit` non fa (confini fra moduli e pattern per
aggiungerne uno, igiene generale del codice, riscrittura del `CLAUDE.md`). **Skill a sé, non una
modalità di `audit`**: le lenti sono diverse, e `audit` resta delta-first.

**Il prompt ha già un report**, in atala (`docs/audit/AUDIT-2026-11-26.md`, 931 righe, otto
subagent, sessione cloud): che venga da questo prompt lo dico dalla forma, che è la sua sezione per
sezione, non da una traccia. Ha funzionato: ha trovato un problema critico vero, poi riprodotto. Le
differenze fra la skill e il prompt vengono da quel report:

- **I comandi di verifica si lanciano.** Il prompt diceva «non installare nulla» e la sessione non ha
  eseguito né `tsc` né i test: «se i test girano» è stato dedotto dalla CI. Ora ciò che il repo ha già
  si lancia; non si installa, e ciò che non è girato va fra i limiti.
- **Il ✔ sulla prova riverificata** è nato in quel report, e diventa la regola: Critica, Alta e tutta
  la Fase 1 si rileggono nella sessione principale.
- **Un critico confermato si dice subito**; la riproduzione di un problema di sicurezza si propone e
  parte solo dopo l'ok, perché esce dalla sola analisi.
- **La proposta di `CLAUDE.md` va in un file a sé** accanto al report. Nel report di atala il solo testo
  del `CLAUDE.md` è circa 230 righe su 931 (370 con gli altri file proposti), e dentro un report non si confronta con `diff`. Il prompt la voleva in una
  sezione: rovesciato qui, con questa ragione. Ogni regola tolta va elencata con la sua destinazione.
- **Il report è una fotografia, con una tabella di stato.** In atala il report ha preso in testa 150
  righe di aggiornamenti in tre settimane, ed è diventato il diario dei fix. Ora chi chiude un
  intervento aggiorna una riga (ID, stato, data, commit o PR). Gli ID hanno un prefisso d'area e non
  cambiano, come già in atala (`S-01`, `A-02`).
- **Il giro dopo ri-verifica gli interventi aperti del precedente**, come fa `audit` con i suoi
  finding.
- **§0 «Orientati»**, come le altre: stack, dimensioni, clone parziale (quello di atala lo era),
  file di istruzioni, documenti, database, dove stanno i report. Le domande all'utente passano da
  «prima di scrivere il report» a prima di lanciare i subagent: cosa sta per arrivare decide come si
  giudica la scalabilità.

**Il piano a fasi resta, accanto a «il piano è uno solo» del 2026-09-25.** Quella regola è nata
perché `audit` lancia `deferred-triage` e poi scriveva un secondo elenco delle stesse cose. Qui il
triage non parte e il piano contiene solo ciò che è emerso nel giro: un problema che ha già una voce
nel registro si cita con il suo id, le voci non si ricopiano, e la skill nel registro non scrive.
Interventi come «estrarre il pattern dei moduli» non sono rinvii di una storia: nel registro non
avrebbero un'origine.

**Senza BMAD o senza database non si ferma**: salta l'area e lo dice in una riga. Non è una skill di
BMAD come le quattro che si fermano; per v6 e v7 dice solo dove cercare i documenti.

**Dove va il report:** `docs/health-check/health-check-<data>.md`, o la serie che il repo ha già (in
atala `docs/audit/AUDIT-*.md`). Mai nella cartella di `audit` né con un nome `audit-*`: il §0 di
`audit` sceglie la baseline con `ls audit-*.md | tail -1`. Il report ha un titolo fisso («Stato di
salute — <repo>») e il §0 di `audit` ora dice che un report così non è un audit precedente: in atala
la serie sta in `docs/audit/`, e un `audit` che «rileva» l'avrebbe presa per sua.

**Invocazione: aperta**, per la regola del 2026-11-02: non scrive che due file e non committa. È
costosa, e il freno è il §1: dichiara perimetro e numero di subagent e aspetta l'ok, come lo sweep
con id e costo. La `description` dice cosa
non è (`audit`), per la lezione di `deferred-triage`; quella di `audit` ha la frase speculare, e un
riquadro.

**Quando si usano**, misurato sui tag degli ultimi 30 giorni (atala 11, tempio 11, perimetro 7,
subtxt 5) e sui report: nei quattro repo che sono su questa macchina la history non ha mai avuto un file
`audit-<data>.md` (atala ha avuto 13 file in `.claude/reviews/`, tutti review). Lifehacker, dove
`audit` è nato, qui non c'è e non è contato. «Dopo ogni release»
vorrebbe dire un audit ogni tre giorni: non è la cadenza, e la skill dice già «di tanto in tanto».
`health-check` si lega a un evento (modulo nuovo, iniziativa, cambio di architettura), non al
calendario.

**Proposto e non fatto**, su `audit`, perché toccano scelte registrate: il §3 lancia ogni volta il
triage di tutto il registro, il passo più pesante e in parte superato dal «chi risolve una voce la
chiude» (2026-12-16); il §3 non conosce BMAD v7; la precondizione «esiste almeno un audit precedente»
è scritta come hard-stop e subito dopo dice di fare un full audit.

**Non provato:** un giro vero della skill. Il nome l'ho proposto io, da confermare prima di
pubblicare: rinominare dopo è un `feat!`, come la 3.0.0.

Non nomina Linear. La 3.11.0 preparata con questa voce non è mai uscita: vedi la voce qui sotto.

## 2026-12-19 — `audit` esce: resta `health-check`

Stesso giorno, prima di committare la voce qui sopra. **Rovescia** il «skill a sé, e `audit` resta
delta-first» di quella voce, e chiude le tre modifiche «proposte e non fatte» su `audit`: non c'è più
niente da modificare. Il nome `health-check` è confermato dall'utente.

**Perché**, deciso con l'utente, che ha chiesto se convenisse tenerla:

- **Non è usata.** Nei quattro repo su questa macchina la history non ha mai avuto un suo report, e
  l'utente dice di non lanciarla quasi mai.
- **Il suo lavoro l'hanno preso altre skill**, nate dopo il 2026-09-22: i rinvii li tengono
  `deferred-triage`, `deferred-sweep-epic`, `resolve-epic-retro` e la regola «chi risolve una voce
  la chiude» (2026-12-16); il diff lo guarda `/code-review`; il changelog lo scrive `release`;
  sicurezza, database, test e dipendenze li guarda `health-check`, su tutto il repo.
- **Due skill vicine si confondono.** L'utente ha chiesto la differenza tre volte, e un modello che
  sceglie dalla `description` sbaglierebbe uguale. Rinominarla (`tracking-check`, l'alternativa
  proposta) non toglie una skill che non parte.

**Cosa passa a `health-check`:** la sola cosa che nessun'altra skill faceva, cioè verificare gli
stati di storie, epic e azioni **contro git**, mai contro un altro file di stato (area 10). Erano già
entrati con la voce sopra: gli advisory giudicati per applicabilità, le migrazioni riga per riga, la
sicurezza per scenario, i contratti provati sul servizio vero, la ri-verifica degli interventi del
giro prima, il divieto di correggere durante l'analisi.

**Cosa si perde, sapendolo:** il giro leggero sul solo delta, con il punteggio confrontato col giro
prima e la sezione dei falsi allarmi; il confronto fra versione live e versione dichiarata; il lancio
di `deferred-triage` da dentro un'altra skill. `health-check` guarda sempre tutto, quindi costa di
più e si lancia più di rado. Se il controllo leggero dovesse mancare, la skill è nella history
(`skills/audit/SKILL.md`, fino al commit prima di questo).

**Rimandi tolti:** da `health-check` (descrizione, riquadro, §0: non c'è più una baseline di `audit`
da proteggere, quindi cade anche il divieto sul nome `audit-*`), da `CLAUDE.md` e dai manifest (di
nuovo tredici skill), da `release` (una parola). `MIGRAZIONE.md` ha in testa una nota per i repo:
l'unico `CLAUDE.md` che può nominare `/dnz:audit` è quello di lifehacker, che qui non c'è. Le voci
vecchie di questo file restano col nome di allora.

**Il nome vecchio smette di funzionare**: `feat!:` e versione **4.0.0**, come per la 3.0.0.

**Non provato:** un giro vero di `health-check`.

## 2026-12-20 — `journal`: le cose aperte in un file loro, `open-items.md`

Partiti da due repo esterni sulla memoria degli agenti, che l'utente voleva confrontare con quello che
facciamo: `sams-memories` (note in Markdown con stato e fonti, passaggi di consegne per tema) e
`memhole` (indice locale delle trascrizioni delle chat). Il confronto, domanda per domanda, ha detto
che il diario fa bene la cronologia, e che il buco era **da dove si riparte**:

- le cose aperte restavano sparse fra le voci: in perimetro 19 righe di proposta aperta e 2 «da
  decidere», in tempio-portal 13 e 3, mentre il §0 fa leggere solo le ultime due voci;
- il §5 lo prevedeva già («vogliono un file loro, sul modello di un `open-items.md`, deciso con
  l'utente»), ma nessun progetto l'aveva creato;
- in mancanza, lo stato del lavoro finiva in memoria: in tempio una memoria «priorità altissima dal
  2026-12-09», in atala una con «seguiti aperti». La memoria non scade e sta su una macchina sola.

**Deciso con l'utente: un file separato, non una sezione del diario.** Il diario cresce soltanto e le
voci chiuse non si toccano (§2); gli aperti si riscrivono e una cosa chiusa ne esce. In un file solo le
due regole si contraddirebbero. Stessa logica di «chi risolve una voce la chiude» (2026-12-16):
**chi chiude un aperto lo toglie subito**, e la chiusura va nella voce del diario di quella sessione.
Così gli aperti non tengono storia, e la storia resta una sola.

Cosa cambia nella skill:

- **§0**: `open-items.md` sta accanto a ogni `journal.md` (anche nei diari per tema), salvo che il
  `CLAUDE.md` del progetto dica altro; si legge per intero prima di scrivere, insieme alle ultime due
  voci.
- **Nuovo §4**: quattro tipi di riga (Da decidere, Proposta, Da fare, In attesa), chi deve muoversi,
  la data di apertura, dove leggere il resto. A inizio sessione si nominano gli aperti che toccano il
  lavoro del giorno. **Primo impianto**: dove il diario c'è già, le proposte e i «da decidere» non
  chiusi si mostrano all'utente e si scrivono quelli che conferma; lo stato del lavoro trovato in
  memoria si propone di spostarlo. Così i repo che hanno un diario migrano da soli alla prima
  sessione, senza un prompt in `MIGRAZIONE.md`.
- **Riquadro sulla memoria**: lo stato del lavoro non ci va.
- **§5: mentre un giro automatico lavora sullo stesso ramo, diario e aperti non si toccano.** Era una
  memoria di tempio-portal (2026-12-12: una voce scritta dalla cartella principale durante una run di
  `bmad-loop` è entrata in conflitto con quella della storia, e la run si è fermata). Diventa regola
  della skill perché gli aperti, toccati ancora più spesso del diario, lo rifarebbero in ogni repo con
  `bmad-loop`. Il segnale è `bmad-loop ls`, come in `deferred-triage`.
- **§6** (era il §5): la riga sulle liste aperte rimanda al §4. La `description` nomina gli aperti,
  perché è l'unico testo che ogni sessione vede.

**Nome del file: `open-items.md`**, quello che la skill nominava già, in inglese come `journal.md`.

**Non cambia:** l'hook del §2 misura solo `journal.md`. Gli aperti non hanno un tetto: una riga per
cosa, e la lunghezza la dà quante cose sono aperte.

**Fuori da `journal`, e non deciso:** tenere tutte le chat. Il diario per scelta tiene il succo e non
le sostituisce. Fatto oggi solo il primo passo, fuori dal plugin: `cleanupPeriodDays: 3650` nelle
impostazioni utente di grids (il default di 30 giorni cancella le trascrizioni senza avvisare); rings
lo fa dalla sua sessione. Se cercarle con `memhole` o con qualcosa di nostro (`frames` scopre già le
sessioni, ma non ne copia il testo) è da decidere dopo una prova.

**Non provato:** un giro vero della skill con gli aperti, e il primo impianto su tempio o perimetro.

`journal` non nomina Linear. Versione del plugin **4.1.0**.

## 2026-12-21 — `run-loop-epic`: l'orchestratore di un'epic, da atala (di nuovo quattordici skill)

In atala stava in `.claude/skills/dnz-run-loop-epic/` (94 righe, dal 2026-12-13): lancia
`bmad-loop run --epic N` in tmux, la sorveglia, gestisce le pause e a run finita fa girare le skill di
chiusura. L'utente l'ha descritta prima di leggerla, ed era quasi tutto lì. **La differenza vera erano
i blocchi**: la copia di atala aspettava l'utente su ogni dubbio di spec o di prodotto, e le due skill
di chiusura rispondono da sole solo con una regola scritta (2026-11-21). L'utente vuole che l'agente
decida quando può, e si fermi solo quando serve lui.

**L'autonomia sta solo nell'orchestratore, le due skill di chiusura non cambiano.** Girano in una
sessione `claude` in tmux, e chi risponde nel pannello è l'orchestratore: è lui l'«utente» di quelle
sessioni, con un **mandato** che l'utente dà una volta al §1 (decidere le scelte chiare, dare le
conferme di `resolve-epic-retro` e `deferred-sweep-epic` con le loro liste di default, un tetto di
costo per lo sweep). Lanciate a mano, le due skill chiedono come prima. **Restringe** la regola del
2026-11-21 senza rovesciarla: lì il timore era una scelta presa «senza traccia», e qui ogni scelta ha
un record. Proposta del secondo parere, preferita al cambiare le due skill (che era la mia prima
proposta all'utente): cambia meno, e il caso «lanciata a mano» ha l'utente davanti.

**Il criterio scritto** (§4), perché un modello a ore dall'inizio altrimenti decide tutto o niente:
decide da solo con una regola scritta, o con un'opzione chiaramente migliore e che si rovescia con
poco; è dell'utente ciò che cambia il prodotto per chi lo usa, il perimetro, dati veri o sicurezza,
ciò che non si rovescia, le opzioni che si equivalgono, ciò che va contro una decisione scritta o
oltre il tetto. Nel dubbio, dell'utente. **Pro e contro, chiesti dall'utente**: un pro e un contro per
opzione, in una riga, scritti nel record **prima** di agire. Servono soprattutto come traccia
controllabile; costringono anche a guardare l'alternativa, ma la leva vera è il criterio.

**Restano dell'utente, per scelta:** il raggruppamento dello squash e ogni push (riscrive la history e
fa un force-push: se lo vuole automatico è una riga); il **non-lavoro** nel registro, che per il
2026-12-17 vuole il suo ok (l'orchestratore risponde «non adesso» e lo mette nel riepilogo); merge e
release.

Cosa cambia rispetto alla copia di atala, ciascuna con la sua ragione:

- **Un file di stato in `$(git rev-parse --git-common-dir)`**, scelto dall'utente. Il prompt del cron
  doveva contenere tutte le istruzioni, perché la chat può venire riassunta: fragile. Ora il prompt
  dice di rileggere la skill (il percorso espanso da `${CLAUDE_SKILL_DIR}`) e il file. Sta dentro
  `.git` perché `validate`, lo sweep e le skill di chiusura vogliono l'albero pulito, e in atala solo
  `.bmad-loop/runs/` è ignorato. Con il file c'è anche la **ripresa**: il cron muore con la sessione,
  e rilanciare la skill con una run viva torna alla sorveglianza invece di fermarsi.
- **55 minuti invece di 50** (dall'utente), con un cron **one-shot** riprogrammato **per primo** a ogni
  controllo: un ricorrente può partire fino a metà periodo in ritardo, oltre l'ora della cache, e un
  controllo che fallisce a metà non ferma la sorveglianza. Non verificato se un cron possa invocare
  una skill con `disable-model-invocation`: per questo il prompt la legge per percorso.
- **Una fermata vera** (§6): `CronDelete`, una `PushNotification` di una riga, opzioni con
  raccomandazione. Le notifiche sono due sole, fermata e fine. Alla fine anche le sessioni tmux si
  chiudono e il file si toglie.
- **Dal sorgente di `bmad-loop` 0.13.2**, che la copia non usava: `resolve --at-reset` per una pausa
  sul limite d'uso (l'orchestratore la sblocca da solo; il credito finito è una fermata);
  `confirm --list` per le storie in attesa di un passo dell'utente (fermata); `status --json`;
  `run --dry-run` al §1 per il numero di storie.
- **Le storie rinviate e la retro.** Letto in `engine.py` (`_run_end_retrospective`): la retro di fine
  run parte solo se ogni storia dell'epic è `done`; con una rinviata il journal dice
  `retro-run-end-skipped` / `epic-incomplete`. La copia di atala riprendeva le rinviate «a fine run»
  dopo aver dato la retro per fatta. Ora il §5 le riprende per prime, poi controlla la retro sulla
  board (v6) o sul file (v7). **Se una run di replay lanci la retro non è verificato**: se manca è una
  fermata, non un tentativo.
- **Il giro dello sweep che costruisce lo lancia l'orchestratore**, in tmux, e lo sorveglia lui:
  `deferred-sweep-epic` §5 lo permette già all'utente. La sessione della skill aspetta e fa il suo §6.
- **Il §0 legge `[gates] retrospective` e `[sweep] auto`** invece di presumere i valori di atala, e lo
  dice al §1.
- **Escono i fatti di atala**: il tetto di 12M token per sessione (la skill legge `[limits]`), il
  check-in inviato alla Polizia che non si modifica (sta già in `docs/bmad-workflow.md` di atala) e
  «il lotto nasce dall'import CALM, non dal Gantt», che nei documenti di atala non c'è: prompt in
  `MIGRAZIONE.md`.

**Invocazione: solo digitata** (`disable-model-invocation: true`), scelta dell'utente: avvia ore di
lavoro e milioni di token. È la seconda dopo `release`.

**Linear:** non lo nomina.

**Non provato:** niente di questa skill ha girato. Né il cron che rilegge la skill per percorso, né le
risposte con `tmux send-keys` a una sessione `claude` interattiva (la copia di atala le usava per
`resolve`, mai per le due skill di chiusura, che a loro volta non hanno ancora un giro vero dopo il
2026-12-16), né la `PushNotification`. Il primo giro in atala va guardato.

Versione del plugin **4.2.0**.

## 2026-12-22 — `IN-VIGORE.md`: a inizio sessione non si legge più tutto il registro

Partiti dall'agente `business` su rings, che a ogni avvio leggeva un diario da 48.000 parole. Qui il
problema è lo stesso: questo file ha circa 22.000 parole, e il `CLAUDE.md` lo faceva leggere per intero.

**Rovescia** la regola «leggi `DECISIONI.md` per intero» del `CLAUDE.md`. La sua ragione resta: non
rifare una scelta che ha già un perché. Cambia come ci si arriva:

- **`IN-VIGORE.md`**, nuovo: solo le scelte ancora valide, per skill, una riga ciascuna con la data
  della voce. Una decisione superata lì si sostituisce; qui resta. Tetto di 1.500 parole.
- **All'avvio** si leggono `IN-VIGORE.md` e gli «Aperti». **Prima di cambiare una skill** si leggono
  per intero tutte le voci della sua area, in ordine di data: molte rovesciano solo in parte, e
  l'ultima da sola non basta.
- **Chi aggiunge una voce qui aggiorna `IN-VIGORE.md` nello stesso commit.**

**Il nome non è `decisions.md`**, usato in `business`: accanto a `DECISIONI.md` si confonderebbero.
Il file non ripete il `CLAUDE.md`, che si carica già da solo. Sta nella radice, quindi viaggia nel
plugin come gli altri due documenti (Aperti, punto 5).

**Le voci vecchie non sono state toccate.** Ciò che era rimasto aperto dentro le voci, e che la
regola nuova non farebbe più vedere, è raccolto negli «Aperti» dal punto 7.

**`journal` non cambia**: il file delle decisioni in vigore si prova prima qui e in `business`.

**Non provato:** una sessione nuova che parte con questa regola. Nessun cambio di versione: è sola
documentazione.

## 2026-12-22 — `twenty`: la quindicesima skill, il materiale sui clienti nel CRM

Le sessioni di progetto avevano in mano trascrizioni e decisioni dei clienti e non sapevano come
metterle in Twenty. L'utente vuole che basti avere `dnz`, senza istruzioni nei `CLAUDE.md`.

**Rispetta le decisioni già prese su Twenty** (diario di grids in `~/agents/admin`, 2026-12-16), che la
prima stesura del prompt rovesciava senza dirlo:

- i progetti scrivono note, attività e allegati, non fasi né campi delle opportunità: è ciò che il
  ruolo `Agents` permette. Scheda, persone, aziende e opportunità diventano un testo per `clients`;
- si scrive su Twenty solo quando lo dice l'utente: la skill **parte da sola ma propone**, e scrive dopo
  l'ok sul riepilogo;
- i `CLAUDE.md` dei progetti non cambiano. Quelli di tempio-portal e perimetro dicono «sola lettura»:
  la skill dice che l'ok è la richiesta esplicita che quella regola aspetta.

**Perché uno script** (regola del 2026-09-28). L'MCP ha già `create_file_upload` e
`complete_file_upload`, ma il PUT dei byte resta fuori, e nessuno controlla doppioni né integrità: è il
lavoro che a mano si sbaglia. `attach_file.py` cerca il nome fra gli allegati, carica, riscarica e
confronta lo sha256. Stesso nome e stesso contenuto non è un errore: così rilanciare dopo un guasto è
sicuro. Python con la sola libreria standard, come `select_deferred.py`.

**La chiave è `~/.config/twenty-api-key-ro`, non `TWENTY_API_KEY`.** È quella che usa l'MCP (ruolo
`Agents`, il nome del file è rimasto vecchio), quindi script e MCP possono le stesse cose. La variabile
su rings contiene la chiave Admin: lo script non la legge apposta. Non manda la chiave agli URL firmati
e non segue i redirect.

**Istanza e identificativo del campo stanno nello script**, anche se `superplane` non scrive indirizzi.
Lì l'indirizzo avrebbe dato a una sessione una strada vietata; qui serve allo script, è raggiungibile
solo dalla tailnet e si cambia con `--url` o `TWENTY_URL`. L'identificativo è di fabbrica di Twenty.

**`clients` e `lead-generation` tengono le loro regole.** Le regole comuni oggi stanno in due posti, qui
e nel `CLAUDE.md` di `clients`: il prompt per farlo rimandare qui è in `MIGRAZIONE.md`.

**Branch e PR, non `main`**, per questa volta: l'ha chiesto l'utente. `twenty` non nomina Linear.

**Prova.**

- 22 test dello script, contro un Twenty finto con le forme di risposta dell'istanza vera.
- Caricamento vero di un file finto, con la chiave `Agents`: caricato e verificato; rilanciato, «già
  caricato»; stesso nome e altro contenuto, si ferma senza caricare. L'allegato lo toglie l'utente.
- Attivazione, sei sessioni `claude -p --plugin-dir` con le scritture bloccate: parte da `frames`, che non
  nomina Twenty, con una trascrizione e con un importo detto a voce; parte da tempio-portal, che lo
  dice in sola lettura, e lì propone lo stesso; non parte su due frasi tecniche con «deciso» e
  «scadenza». In un giro leggeva solo i titoli delle note: il §2 ora chiede i testi.
- La review prima della PR ha trovato che un guasto di rete dopo la creazione usciva senza l'id
  dell'allegato, e che un download troncato sembrava un contenuto diverso. Corretti, con i test.

**Non provato:** la scrittura di nota e attività dopo l'ok, in un giro vero; un file grande; un allegato su
un'opportunità vera; la skill dentro `clients`; rings (versione di `dnz`, MCP, file della chiave).

Versione del plugin **4.3.0**.

## Aperti — stato alla pausa del 2026-09-28

**Fatto:** sette skill consolidate, formato `skills/<nome>/SKILL.md`, plugin `dnz` v2.0.0 pubblicato
su `github.com/madnz8/dnz` (privato) e installato in `~/admin` con **scope=project**.

**Aperto, in ordine di dipendenza:**

1. ~~**`deferred`, punto 2**~~ — **fatto il 2026-09-28**, vedi la decisione omonima. Resta da
   provarla davvero: un giro vero in subtxt (mondo B) è il primo uso della forma `esito:`.
2. **Le copie vecchie nei repo** — atala (5), lifehacker (4), lead-generation (1), trasformazione (1),
   piu' le 3 a livello utente. **`MIGRAZIONE.md` allineato il 2026-09-29** (skill invece di comandi,
   v2.1.0, esito della prova su Claude web, e la regola sui fix di review di lifehacker, che era
   rimasta quella rovesciata il 25/9). **I prompt non sono ancora stati eseguiti**: le copie vecchie
   sono ancora tutte al loro posto. Da qui in avanti tocca all'utente incollarli, un repo per volta.
   Ostacoli trovati dal censimento: `CLAUDE.md` di trasformazione ha una modifica non committata, e
   lifehacker una cartella non tracciata in `_bmad-output/`.
3. **`dnz-squash` in subtxt** — da ritirare, il suo metodo e' dentro `squash-story`.
4. **Claude web** — scegliere fra le tre strade qui sopra, dopo aver provato quella del
   `settings.json`.
5. **`DECISIONI.md` e `MIGRAZIONE.md` viaggiano dentro il plugin** perche' stanno nella radice del
   repo. Non fanno danno, ma sono documenti interni distribuiti a ogni installazione: valutare se
   spostarli in `docs/`.
6. **Mai valutate:** una `dnz:pr` per aprire la PR (primo anello mancante della catena) e una
   `dnz:review-pr` sottile sopra il `/code-review` built-in, che aggiunga dove va il report e la
   tassonomia di severita'.

**Aggiunti il 2026-12-22**, raccolti dalle voci. I punti 1-6 sono rimasti com'erano; controllato oggi,
in sola lettura e solo sui repo di questa macchina:

- punto 1: subtxt ha oggi il registro in formato DW, quindi il giro nel mondo B lì non serve più;
- punto 2: in atala e a livello utente le copie vecchie non ci sono più; lifehacker, lead-generation
  e trasformazione qui non ci sono, da verificare;
- punto 3: `dnz-squash` in subtxt non c'è più.

7. **Un formato solo per i registri** (2026-10-06): subtxt e atala hanno voci DW, lifehacker è da
   verificare. Se è migrato anche quello, i mondi A e B escono da `deferred-triage`, e la sezione
   sui tre mondi del `CLAUDE.md` va riscritta: oggi descrive atala e subtxt com'erano.
8. **Key del workspace SuperPlane** nel `CLAUDE.md` di perimetro e atala (2026-11-18): in perimetro
   SuperPlane non è nominato; in atala la sezione c'è, la key è da controllare.
9. **Prompt di `MIGRAZIONE.md` per atala e tempio** (2026-11-21, 12-14, 12-21): esecuzione da
   verificare. Le copie locali delle skill in atala non ci sono più.
10. **`closes_deferred:`** (2026-12-16): nessuna skill lo scrive, e in v7 non è verificato dove si legge.
11. **Sweep, casi plausibili non verificati** (2026-12-14): una voce che chiede una scelta e finisce in
    `skip` o `blocked`; `[sweep] repeat = true`.
12. **Conservare e cercare tutte le chat** (2026-12-20): `memhole`, `frames` o niente, dopo una prova.
13. **Portare in `journal` il file delle decisioni in vigore**, facoltativo, se la prova qui e in
    `business` regge (2026-12-22).
14. **Mai provati in un giro vero**, secondo le loro voci: `run-loop-epic`, `health-check`, `journal`
    con gli aperti, `resolve-epic-retro` e `deferred-sweep-epic` dopo il 2026-12-14, la prima release
    di `release`. Se uno ha girato nel frattempo, si toglie da qui.
