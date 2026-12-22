# Migrazione dei repo alla fonte unica

> **2026-12-19, versione 4.0.0: `/dnz:audit` non esiste più.** Al suo posto c'è `/dnz:health-check`,
> che non riparte dall'ultimo audit e mette i report in `docs/health-check/` (o dove dice il
> `CLAUDE.md` del repo). Un `CLAUDE.md` che nomina `/dnz:audit` va corretto dalla sessione di quel
> repo: lifehacker è l'unico dove la skill è stata usata. I prompt qui sotto che parlano di `audit`
> sono rimasti com'erano e per quella parte non valgono più.

Le sette skill `/dnz:*` sono state consolidate in `~/workspace/dnz/skills/` a partire dalle 14
copie divergenti sparse su quattro repo e sul livello utente. Questo documento serve a portarle nei
repo: sono **prompt da incollare nella sessione di ciascun repo**, perché da qui gli altri repo si
leggono ma non si scrivono.

Censimento aggiornato al 2026-09-29: le copie vecchie sono ancora tutte al loro posto (atala 5,
lifehacker 4, lead-generation 1, trasformazione 1, più le 3 a livello utente) e nessun prompt qui
sotto è stato ancora eseguito.

## Come si installa

Il repo `dnz` **è** un marketplace: `.claude-plugin/marketplace.json` lo dichiara, e
`.claude-plugin/plugin.json` descrive il plugin. Una volta che il repo è su GitHub, su qualunque
macchina:

```
/plugin marketplace add madnz8/dnz
/plugin install dnz@dnz
```

Le sette skill compaiono come `/dnz:merge`, `/dnz:release` e così via — gli stessi nomi di prima,
quindi niente da reimparare (da `commands/` a `skills/` cambia il formato, non il nome). Gli
aggiornamenti si prendono con `/plugin update dnz`.

**Perché il marketplace e non una copia nei repo.** Perché così si installa su qualunque macchina
con due righe, invece di dipendere da una cartella che esiste solo su rings. È anche l'unica forma
che ha una versione: `2.1.0` oggi, e un `/plugin update` quando cambia.

> ⚠️ **Claude web non vede i plugin** (provato il 2026-09-28). Il plugin copre le macchine, non il
> web: come arrivarci è un punto aperto in `DECISIONI.md`, e **non cambia niente per questi prompt**.

## Cosa resta da fare nei repo

Installare il plugin **non basta**: finché nei repo restano le copie vecchie in
`.claude/commands/dnz/`, sono quelle a vincere, e continueresti a usare le versioni divergenti
senza accorgertene.

Quindi in ogni repo servono due cose:

1. **Togliere le copie vecchie.** Prima verifica con `/plugin` che `dnz` sia installato *in quel
   repo*: togliere le copie senza plugin lascia il repo senza comandi.
2. **Salvare nel `CLAUDE.md` i fatti del progetto che le versioni consolidate non contengono più.**

Verificato il 2026-09-29: quasi nessuno di quei fatti è già nei `CLAUDE.md` (in atala mancano
`AUTH_URL`, la trappola di `CHANGELOG.md` e i byte NUL; in lifehacker `RISOLTO` e
`saas-readiness`; in trasformazione `CHANGELOG-NOVITA` e `release:apply`), quindi i prompt sotto
restano necessari. Le eccezioni sono segnalate nel prompt del repo.

Il secondo punto è quello che conta. Le skill nuove sono generiche: i fatti del singolo repo sono
stati tolti e sostituiti da un passo "orientati" che li rileva. **Se quei fatti non sono scritti da
nessuna parte, il rilevamento non trova niente** — e l'informazione si perde insieme al file che la
conteneva.

Sotto, un prompt per repo con l'elenco esatto.

> **Dal 2026-11-02 (plugin 3.0.0) `/dnz:deferred` si chiama `/dnz:deferred-triage`.** Il nome vecchio
> non esiste più. Nei prompt sotto, «`deferred`» vuol dire questa skill. In ogni repo, durante la
> migrazione, sostituisci `/dnz:deferred` con `/dnz:deferred-triage` nel `CLAUDE.md` e nella
> documentazione viva (oggi: `lifehacker/CLAUDE.md`, riga 43). Non toccare i documenti storici, come
> le retrospettive di subtxt: raccontano cosa si chiamava come, allora.

---

## atala-portal

Aveva 5 comandi: `deferred`, `merge`, `release`, `squash-story`, `ui-check`. Ne riceve 7.

> Allinea i comandi `/dnz:*` di questo repo alla fonte unica e salva i fatti del progetto che le
> versioni consolidate non contengono più.
>
> **1.** Rimuovi la cartella `.claude/commands/dnz/` di questo repo: i comandi ora arrivano dal
> plugin `dnz`, e le copie locali avrebbero la precedenza su di esso. Prima di cancellarle, apri
> ogni file e confrontalo con la versione del plugin: quello che la versione nuova **non dice più**
> è ciò che va salvato al punto 2.
>
> **2.** Le versioni nuove sono generiche: rilevano i fatti del repo invece di contenerli. Verifica
> che questi fatti siano scritti nel `CLAUDE.md` — e scrivili dove mancano, perché finora vivevano
> solo dentro i comandi:
>
> - **Release.** Il comando è `npm run release:apply` e la meccanica sta in
>   `scripts/release-apply.ts` (shape `ReleaseContent`: `devIt`, `devEn`, `userTitle`). Le
>   destinazioni del changelog sono **tre**: `docs/changelog/changelog.it.md`,
>   `docs/changelog/changelog.en.md` e `docs/changelog/changelog.json`, che alimenta il popup
>   "Novità" nel portale. ⚠️ **Il `CHANGELOG.md` nella root non viene mai scritto dallo script** — i
>   percorsi veri sono in `scripts/lib/changelog.ts` — ed è il primo file che un agente aprirebbe: va
>   detto esplicitamente, è una trappola.
> - **Verifica.** Il gate è `npx vitest run && npx tsc --noEmit`.
> - **ui-check.** L'app si avvia con `npm run dev` sulla porta fissa **3001**, ma `AUTH_URL` in
>   `.env` è hardcoded su `http://localhost:3000`: senza sovrascriverlo, NextAuth reindirizza alla
>   porta sbagliata e il login entra in un loop silenzioso. Va lanciata come
>   `AUTH_URL=http://localhost:3001 AUTH_TRUST_HOST=true npm run dev`, con lo stesso host nel
>   browser. Annota anche qual è il dev-login e la regola sui dati: mai screenshot di viste con dati
>   reali di meditatori, mai fixture da `.local-data/`.
> - **deferred.** Il repo ha **due track BMAD con numeri di epic che collidono** (esiste un'epic 5
>   legacy e un'epic 5 Alloggiati): prima di agire su "epic N" va stabilito quale. E
>   `src/lib/services/alloggiati/__tests__/real-data.test.ts` contiene due byte NUL, quindi GNU grep
>   lo dichiara binario e **non stampa nulla in silenzio** — ha già prodotto due falsi "già chiuso":
>   si usa `git grep` o `grep -a`.
> - **Consegna del triage:** commit diretto, e il `CLAUDE.md` vieta `Co-Authored-By`.
>
> **3.** Due cose cambiate in questa revisione, da verificare qui:
>
> - **`dnz:merge` non è più marcata deprecata.** Il banner e il frontmatter `"Deprecated"` erano solo
>   nella copia di questo repo. Inoltre ora **non pusha più il branch di default e non cancella più
>   il branch**: a fine merge chiede se pushare, rilasciare o fermarsi.
> - **Nuova regola per il changelog "Novità"** (`release`, §4b): una voce entra **solo se un utente
>   se ne accorgerebbe usando il portale**. Fuori ciò che è spento o non ancora attivo, la causa
>   tecnica di un bug, le istruzioni di supporto, il lavoro interno, e ogni frase che dica che non è
>   cambiato niente. Un bugfix entra solo se l'utente vedeva il problema. Categorie ridotte a tre:
>   `Nuovo` / `Migliorato` / `Corretto`. **Quando non resta niente, la versione compare lo stesso
>   nell'elenco — numero e data — ma senza titolo e senza voci.** L'API valida `title: z.string()`,
>   quindi la stringa vuota passa senza modifiche allo schema: **da verificare è come il popup
>   renderizza un titolo vuoto.** Se non regge, è una modifica a `scripts/lib/changelog.ts` e al
>   componente, da fare qui.
>
> **4.** Un commit solo, e la PR se serve. ⚠️ Il `CLAUDE.md` cita due percorsi di copie che non
> esisteranno più: `.claude/commands/dnz/merge.md` (riga 278) e
> `.claude/commands/dnz/squash-story.md` (riga 286). Vanno sostituiti con il solo nome del comando,
> `/dnz:merge` e `/dnz:squash-story`.
>
> **5.** Il registro dei rinvii è del **mondo A** (c'è `auto-bmad` con `deferred_ledger.py`). Il §0
> di `deferred` lo verifica con un conteggio prima di agire: se dice che lo script non vede il file,
> non è un guasto della skill, è la risposta giusta — riferiscilo, non aggirarlo.
>
> **6. (aggiunto il 2026-11-02, plugin 2.5.0)** La skill `dnz-create-ticket-linear` di questo repo è
> salita nel plugin come `/dnz:create-ticket-linear`, generica. Prima di toglierla, verifica con
> `/plugin` che `dnz` sia almeno alla 2.5.0. Poi:
>
> - **Sposta nel `CLAUDE.md` i fatti che la versione del plugin non contiene più**, in una sezione
>   «Linear» vicino a «SuperPlane»: team **Rawbot** e progetto **Dhamma Atala Portal**; l'etichetta di
>   via (`agents` = una storia, pronta, fa partire SuperPlane; `bmad-planning` = più storie da
>   pianificare insieme, a mano), al massimo una per ticket; le etichette di tipo (`Bug`, `Feature`,
>   `Improvement`, `Refactor`, `Docs`, `Chore`) e di area (`MCP`, `Prompt Library`, `Resource`);
>   assegnatario sempre Daniele Bolletta (utente Linear `dani`); gli stati (`Backlog` se manca
>   qualcosa, `Icebox` se non è deciso che si fa, `Ready` se è rivisto e completo, `Ticket` è dove il
>   chatbot del portale crea le richieste e non ci si mette niente a mano); il bucket dei bug minori è
>   chiuso dal 2026-10-27 (RAW-52) senza successore; i finding tecnici che nessun utente vede vanno in
>   `_bmad-output/implementation-artifacts/deferred-work.md`; mai dati reali di meditatori od ospiti né
>   valori da `.local-data/`. Prima di scriverli confrontali con la copia del repo: se nel frattempo è
>   cambiata, vince la copia.
> - Nella sezione «SuperPlane» sostituisci «skill `dnz-create-ticket-linear`» con
>   `/dnz:create-ticket-linear`.
> - Rimuovi `.claude/skills/dnz-create-ticket-linear/`. Da Claude web la skill non ci sarà più finché
>   non si sceglie come portare il plugin sul web: è voluto.

---

## lifehacker

Aveva 4 comandi: `audit`, `deferred`, `release`, `squash-story`. Ne riceve 7.

> Allinea i comandi `/dnz:*` di questo repo alla fonte unica e salva i fatti del progetto che le
> versioni consolidate non contengono più.
>
> **1.** Rimuovi la cartella `.claude/commands/dnz/` di questo repo: i comandi ora arrivano dal
> plugin `dnz`, e le copie locali avrebbero la precedenza su di esso. Prima di cancellarle, apri
> ogni file e confrontalo con la versione del plugin: quello che la versione nuova **non dice più**
> è ciò che va salvato al punto 2.
>
> **2.** Verifica che questi fatti stiano nel `CLAUDE.md`, e scrivili dove mancano — finora vivevano
> solo dentro i comandi:
>
> - **Release.** `npm run release:apply`, shape `ReleaseContent` con il solo campo `body`, un unico
>   `CHANGELOG.md` tecnico in formato Keep a Changelog. `release-it` è configurato in
>   `.release-it.json`. I report in `.claude/reviews/` sono **tracciati** e non vanno rimossi prima
>   di una release: la precondizione vera è che non ci siano file *modificati* nel working tree,
>   perché `git commit -a` se li inghiottirebbe. Escape consapevole: `--allow-dirty`.
> - **Verifica.** Il gate è `npm run typecheck && npm run lint && npm run build && npm test`. ⚠️
>   **`npm run test:rls` non fa parte del gate**: gira contro il database Supabase di **produzione**
>   e si lancia solo deliberatamente.
> - **deferred.** Circa 30 voci storiche usano il marcatore legacy italiano `[RISOLTO <story>
>   <data>]`, che l'euristica inglese non riconosce: le classifica `open` per sempre e non sono
>   archiviabili finché non si portano alla forma canonica. Le voci il cui innesco è "quando si va
>   multi-utente" hanno già una casa, `saas-readiness-ledger.md`, e si marcano con un rimando invece
>   di ricomparire nel piano a ogni giro. Vale la disciplina log-hygiene: nel piano mai label, testi
>   di memoria o valori salvati da un utente.
> - **Consegna:** **mai su main** — branch + PR obbligatori, per la regola Git del `CLAUDE.md`.
> - **audit.** L'endpoint di salute è `https://lifehacker.madnz.uk/health`. Le aree in uso negli
>   scope dei commit sono `tools`, `db`, `validation`, `core`, `server`, `bmad`. Le regole che si
>   violano in silenzio — `process.env` solo in `config/env.ts`, `zod/v4`, estensioni `.js`, tool in
>   snake_case, **additive-only sul contratto client** — devono stare nel `CLAUDE.md`, perché il §2
>   dell'audit le cerca lì.
>
> **3.** Cambiamenti di questa revisione che toccano questo repo:
>
> - **Il piano è uno solo.** `audit` non scrive più una propria sezione "interventi": rimanda al
>   piano che `/dnz:deferred-triage` ha appena riscritto, e tiene solo i finding che quel piano non può
>   sapere. Se hai report vecchi con due piani, il piano dei rinvii è quello buono.
> - **`squash-story` cambia metodo, e cambia rispetto alla regola di questo repo.** Non aggrega più i
>   commit esistenti con un rebase: fa `git reset --mixed <base>` e **ricostruisce l'albero finale**
>   committando gruppi di file. I fix di review scritti prima del merge **non sono più commit a
>   sé**: finiscono nel commit di story a cui appartengono, perché una correzione fatta prima del
>   merge non è mai esistita nel prodotto. La vecchia regola («i fix a mano dopo la chiusura non si
>   fondono mai») è stata rovesciata il 2026-09-25; il perché è in `DECISIONI.md`. Se il `CLAUDE.md`
>   la ripete, va aggiornato. La provenienza è opzionale: se non c'è né story né ticket né epica, si
>   omette la parentesi e non ci si ferma a chiedere.
> - **`deferred` è del mondo A, ma con lo script più corto.** `deferred_ledger.py` qui è di 963
>   righe contro le 1761 di atala e **non capisce le voci `source_spec`**. Le tue 8 stanno sotto
>   un'intestazione `## Deferred from:`, quindi il conteggio del §0 torna e la skill parte. Non
>   aggiornare lo script per questo: è una decisione a parte, dell'utente.
> - **Nessuna rinomina di branch**: era stata proposta e poi tolta.
>
> **4.** Branch + PR, un commit solo. `git status` mostra una cartella non tracciata,
> `_bmad-output/planning-artifacts/briefs/brief-lifehacker-2026-09-15/`: non è di questa migrazione,
> quindi `git add` solo dei percorsi toccati, mai `-A`.

---

## lead-generation

Aveva solo `release`. Ne riceve 7.

> Allinea i comandi `/dnz:*` di questo repo alla fonte unica e salva i fatti del progetto.
>
> **1.** Rimuovi la cartella `.claude/commands/dnz/` di questo repo: i comandi ora arrivano dal
> plugin `dnz`, e le copie locali avrebbero la precedenza su di esso.
>
> **2.** ⚠️ **Qui c'è una cosa da scoprire, non da ricopiare.** La copia vecchia di `dnz:release` era
> la versione generica, identica a quella di altri repo, e questo repo **non ha uno
> `scripts/release-apply.ts`**. Il `CLAUDE.md` alle righe 234-235 dice già che il meccanismo è
> **manuale** (niente release-it, semantic-release o conventional-commits), guidato dall'agente via
> `/dnz:release`, e che il campo `version` di `package.json` segue il tag (oggi `0.9.0`, ultimo tag
> `v0.9.0`). Manca la **procedura**: quali file si toccano, in che ordine, cosa fa da gate.
>
> Guarda `package.json` → `scripts`, i file di configurazione (`.release-it.json`, `.changeset/`,
> `.versionrc`), l'ultima voce di `CHANGELOG.md` e `git tag --list | tail -5`. Poi **scrivi nel
> `CLAUDE.md` la procedura vera**, perché il §0 della skill nuova la cerca lì. Se non esiste un
> meccanismo, scrivilo comunque: "qui il rilascio si fa così" vale anche quando la risposta è "a
> mano".
>
> **3.** Il plugin porta tutti e sette i comandi. `deferred` e `audit` si fermeranno da soli se non
> c'è un registro dei rinvii; `ui-check` serve solo se il repo ha un'interfaccia. Non è un problema:
> meglio una skill che dice "qui non ho niente da fare" di una skill che manca quando serve.
>
> **4.** Un commit solo.

---

## trasformazione.ai-homepage

Aveva solo `release`. Ne riceve 7.

> Allinea i comandi `/dnz:*` di questo repo alla fonte unica e salva i fatti del progetto che la
> versione consolidata non contiene più.
>
> **1.** Rimuovi la cartella `.claude/commands/dnz/` di questo repo: i comandi ora arrivano dal
> plugin `dnz`, e le copie locali avrebbero la precedenza su di esso. Prima di cancellarle, apri
> ogni file e confrontalo con la versione del plugin: quello che la versione nuova **non dice più**
> è ciò che va salvato al punto 2.
>
> **2.** Questi fatti vanno nel `CLAUDE.md` — finora vivevano solo dentro `dnz:release`:
>
> - `npm run release:apply`, con la shape `ReleaseContent` di `scripts/release-apply.ts`: `devIt`,
>   `userTitle`, `userEntries`.
> - **Due changelog**: `CHANGELOG.md` tecnico (`### Aggiunto` / `### Corretto` / `### Modificato` /
>   `### Rimosso`) e `CHANGELOG-NOVITA.md` in linguaggio semplice. Solo italiano: il sito non ha
>   contenuti in altre lingue.
> - ⚠️ **Il push su `origin/main` fa partire il deploy di produzione su Vercel.** Va ripetuto
>   all'utente prima di eseguire, ogni volta.
> - `.claude/reviews/` è in `.gitignore`: gli artefatti di review non si committano.
> - Prima release: nessun tag, `getCurrentVersion()` legge `0.1.0` da `package.json`.
>
> **3.** ⚠️ **La regola del changelog "Novità" è cambiata** (`release`, §4b), e questo repo è quello
> che ne risente di più. Una voce entra **solo se un visitatore se ne accorgerebbe usando il sito**.
> Restano fuori: la causa tecnica di un bug, le istruzioni di supporto, il lavoro interno, e ogni
> frase che dica che non è cambiato niente. Un bugfix entra solo se l'utente vedeva il problema.
>
> Guardando le voci esistenti: cose come la sitemap che dichiarava date di modifica sbagliate, la
> copertina scaricata dieci volte più grande del necessario, o il refuso "priorita" senza accento
> **non sarebbero entrate** — sono vere e ben scritte, ma interessano a chi gestisce il sito, non a
> chi lo visita. Se quel file serve al titolare e non al visitatore, è una cosa che vale la pena
> decidere adesso e scrivere nel `CLAUDE.md`. Le voci già pubblicate **non si riscrivono**: la regola
> vale da adesso.
>
> Categorie ridotte a tre: `Nuovo` / `Migliorato` / `Corretto`. E quando non resta niente da dire, la
> versione compare comunque nell'elenco con numero e data, senza titolo e senza voci.
>
> **4.** Un commit solo. ⚠️ Il `CLAUDE.md` di questo repo ha **già una modifica non committata** (una
> riga, `git diff CLAUDE.md`): non è di questa migrazione. Guardala prima, chiedi all'utente se va
> dentro o fuori, e non farla finire per sbaglio nel commit.

---

## SuperPlane: la key del workspace (2026-11-18, plugin 3.4.0)

`/dnz:superplane` cerca nel `CLAUDE.md` del repo la key del workspace di SuperPlane. Se non la trova,
la ricava da `sp ws` o `sp find`, che funziona ma costa un giro a ogni sessione. Oggi i workspace sono
due: **ATALA** (Atala Portal) e **PER** (Perimetro). Il prompt è lo stesso per i due repo, cambia solo
la key. Prima di incollarlo, verifica con `/plugin` che `dnz` sia almeno alla 3.4.0.

**atala-portal** — ha già una sezione «SuperPlane» (riga 78 al 2026-11-18): la riga va lì.

> Aggiungi alla sezione «SuperPlane» del `CLAUDE.md` una riga: «Workspace SuperPlane: **ATALA**. Lo
> stato dei task si legge con `/dnz:superplane`». Prima controlla con `sp ws` che la key sia ancora
> `ATALA`: se è cambiata, vince quella. Nella stessa sezione, se dice ancora «skill
> `dnz-create-ticket-linear`», sostituiscilo con `/dnz:create-ticket-linear`. Non aggiungere chiavi,
> indirizzi o id di SuperPlane: la skill non deve averli.

**perimetro** — il `CLAUDE.md` non nomina né SuperPlane né Linear, ma il workspace PER esiste e ha
task (RAW-136 al 2026-11-18).

> Aggiungi al `CLAUDE.md` una sezione breve «SuperPlane»: i ticket Linear con l'etichetta `agents`
> li prende SuperPlane e li porta fino alla PR; il workspace è **PER**; lo stato dei task si legge con
> `/dnz:superplane`, e per agire si passa da Linear o dalla sessione di `~/admin`. Prima controlla con
> `sp ws` che la key sia ancora `PER`, e con `sp tasks PER all` che i ticket siano davvero di questo
> repo. Se il repo usa un team Linear suo, scrivilo nella stessa sezione. Non aggiungere chiavi,
> indirizzi o id di SuperPlane.

## atala: `dnz-sweep-epic` sale nel plugin (2026-11-21, plugin 3.5.0)

La skill di progetto `dnz-sweep-epic` è ora `/dnz:deferred-sweep-epic`, con lo script generalizzato:
il track da escludere non è più scritto dentro, lo dice il `CLAUDE.md` del repo. Prima di incollare il
prompt, verifica con `/plugin` che `dnz` sia almeno alla 3.5.0.

> La skill di progetto `.claude/skills/dnz-sweep-epic/` è salita nel plugin `dnz` come
> `/dnz:deferred-sweep-epic`. Nel `CLAUDE.md`, sezione sul registro dei rinvii, accanto alla riga sui
> due track, aggiungi: «Per `/dnz:deferred-sweep-epic` si esclude il track Alloggiati: `--exclude
> "track RAW-31"`. Il track `LEGACY presence-manager` è il principale e non si esclude.» Poi prova la
> skill nuova **senza lanciare lo sweep**: `/dnz:deferred-sweep-epic <un'epic chiusa>` fino alla
> conferma del §3, e confronta gli id con quelli della copia vecchia
> (`python3 -I .claude/skills/dnz-sweep-epic/select_deferred.py <N>`): devono esserci tutti, e le
> aggiunte sono voci con `Epic N` nell'`origin:` o nate da un rinvio (`[via DW-…]`). Se torna, togli
> la copia vecchia (`git rm -r .claude/skills/dnz-sweep-epic`), cerca altri rimandi vivi
> (`git grep -n dnz-sweep-epic`) e aggiornali; lascia com'è ciò che è storia: `deferred-work.md`, le
> retro, i changelog. Un commit: `chore(skills): dnz-sweep-epic sale nel plugin dnz`.

**Dalla 3.6.0** la skill sceglie le voci che valgono un giro e risolve le decisioni prima di
costruire; per farlo legge dal `CLAUDE.md` del repo le marcature e le regole di dominio. Prompt da
aggiungere, nella stessa sessione o dopo:

> Nel `CLAUDE.md`, sezione sul registro dei rinvii, aggiungi un blocco «Sweep dei rinvii di un'epic»
> per `/dnz:deferred-sweep-epic`: le marcature delle voci che usate («prima del rilascio» entra nello
> sweep; «prima del merge», cioè squash, chiusura delle epic, ui-check, si fa al merge del branch e
> resta fuori) e le **regole di dominio già decise** che rispondono da sole alle domande del triage
> (per esempio: un check-in inviato non si modifica; la data di nascita non si salva su presenza o
> meditatore). Scrivi solo regole che sono davvero decise, con dove sono state decise; nel dubbio
> lasciale fuori, la skill chiederà. Alla prima decisione vera in sospeso, prova
> `printf '<chiave>\n' | bmad-loop decisions` e controlla con `bmad-loop decisions --list` che sia
> sparita quella giusta; se non va, dillo nella sessione di `dnz`.

## tempio-portal: le prove che fermano i giri (2026-12-14, plugin 3.9.1)

Dalla 3.9.1 `resolve-epic-retro` non manda più al registro ciò che ferma i giri automatici. Le regole
per trovare e correggere una prova instabile invece non stanno nella skill: vanno nel `CLAUDE.md` di
tempio. Prompt da incollare nella sessione di tempio-portal:

> Due prove della retro di E03 sono instabili (leggono uno spazio di file finto condiviso, oltre i
> 20 s) e hanno fermato un giro di `bmad-loop`. La causa: lo spazio di prova è condiviso, non si svuota
> mai e contiene più di 10.000 file lasciati dalle prove.
>
> 1. Nel `CLAUDE.md`, aggiungi una sezione sulle prove con queste regole. Una prova instabile si
>    corregge subito, non si rinvia, perché ferma i giri automatici. La causa si cerca prima in uno
>    stato condiviso che le prove non puliscono (un contenitore che resta acceso, un database, uno
>    spazio di file, una casella di posta finta) e nelle date calcolate sull'ora del momento. Ogni
>    prova usa uno spazio suo (un prefisso o una cartella unica per giro) e alla fine lo pulisce.
>    Mai svuotare uno spazio condiviso: può rompere un giro che sta andando in un'altra cartella di
>    lavoro. Mai alzare i tempi o ripetere la prova: nascondono il problema.
> 2. Se le due voci sono nel registro dei rinvii, non chiuderle ora. Apri la correzione come storia,
>    o come punto della storia di correzione della retro, con lo strumento di BMAD. Chiudi le voci con
>    `/dnz:deferred-triage` quando la storia è fatta.
> 3. Un commit per il `CLAUDE.md`: `docs: regole per le prove che condividono stato`.

## atala: `dnz-run-loop-epic` sale nel plugin (2026-12-21, plugin 4.2.0)

La skill di progetto `dnz-run-loop-epic` è ora `/dnz:run-loop-epic`. I fatti di atala sono usciti:
il tetto di token la skill lo legge da `.bmad-loop/policy.toml`, il check-in alla Polizia è già in
`docs/bmad-workflow.md`, la regola sul lotto no. Prima di incollare il prompt, verifica con `/plugin`
che `dnz` sia almeno alla 4.2.0, e che nessuna run o sweep stia girando (`bmad-loop ls`).

> La skill di progetto `.claude/skills/dnz-run-loop-epic/` è salita nel plugin `dnz` come
> `/dnz:run-loop-epic`. Prima di toglierla, porta fuori l'unico fatto di dominio che solo lei
> conteneva: «il lotto nasce dall'import CALM, non dal Gantt». Verifica nel codice e nelle
> architetture che sia ancora vero e dove è stato deciso; se lo è, aggiungilo in
> `docs/bmad-workflow.md`, nella lista «Regole di dominio già decise» della sezione sullo sweep,
> accanto al check-in inviato alla Polizia, con la fonte. Se non trovi dove è stato deciso, chiedimelo
> invece di scriverlo. Poi togli la copia vecchia (`git rm -r .claude/skills/dnz-run-loop-epic`),
> cerca altri rimandi vivi (`git grep -n dnz-run-loop-epic`) e aggiornali al nome nuovo; lascia com'è
> ciò che è storia (retro, registro, changelog). Un commit:
> `chore(skills): dnz-run-loop-epic sale nel plugin dnz`. La prima epic con la skill nuova guardala:
> è il suo primo giro vero, e se qualcosa non va dillo nella sessione di `dnz`.

## Twenty: le regole comuni nella skill (2026-12-22, plugin 4.3.0)

Le regole su dove va cosa in Twenty stanno sia in `/dnz:twenty` sia nel `CLAUDE.md` di `clients`
(`madnz8/agent-clients`). Prima di incollare, verifica con `/plugin` che `dnz` sia almeno alla 4.3.0.

> La skill `/dnz:twenty` contiene ora le regole comuni su Twenty: dove vanno file, diario e attività, i
> file originali e completi, una sola attività aperta per opportunità, come si legge un allegato, lo
> script per caricarli. Confrontala con il `CLAUDE.md` di questo repo. Dove dicono la stessa cosa, qui
> resta un rimando alla skill. Resta scritto ciò che è solo di questo agente: scrittura libera, Scheda,
> persone e opportunità, la lettura delle mail a inizio sessione, i due diari, gli accessi. Se trovi una
> differenza di merito, chiedimi quale vale. Mostrami il testo prima di committare. Un commit:
> `agente: regole comuni di Twenty in dnz:twenty`.

**subtxt** ha `dnz` anche a livello di progetto, fermo alla 3.7.2: finché resta così la skill lì può non
arrivare. Prompt per la sessione di subtxt:

> Il plugin `dnz` è installato sia per l'utente sia per questo progetto, e la copia di progetto è ferma
> alla 3.7.2. Controlla con `claude plugin list` e dimmi se la copia di progetto serve ancora a qualcosa
> (per esempio ai worktree di `bmad-loop`). Se non serve proponimi di toglierla, altrimenti di
> aggiornarla. Non farlo prima del mio ok.

## Le tre copie a livello utente

`~/.claude/commands/dnz/` contiene ancora `journal.md`, `merge.md` e `release.md`, non versionate.
Dopo il sync dei repo **vanno tolte**: sono le uniche copie che non hanno né una fonte né una
history, e se restano continueranno a vincere nei repo che non hanno una copia propria — mostrando
la versione vecchia senza dirlo.

Stanno fuori da ogni repo, quindi non c'è un prompt da incollare: la cancellazione si fa una volta
sola, con l'utente presente, dopo che i quattro repo sopra sono migrati.

## subtxt

Non ha un prompt qui. La sua copia vecchia è `dnz-squash`, una **skill** in
`.claude/skills/dnz-squash/` (non in `commands/`: per questo il primo censimento l'aveva mancata), e
il suo ritiro è il punto 3 degli aperti in `DECISIONI.md`. Subtxt è anche il «mondo B» di
`deferred`, dove non è ancora stato fatto un giro vero.
