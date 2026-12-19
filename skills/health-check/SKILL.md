---
name: health-check
description: "Valutazione completa dello stato di salute di un repo prima che cresca ancora: architettura e confini fra moduli, duplicazioni, database, sicurezza, test, dipendenze, allineamento fra documenti e codice, prontezza per nuovi moduli e revisione del CLAUDE.md. Produce un report datato con problemi provati (file:riga), piano a fasi e proposta di CLAUDE.md riscritto. Usala prima di un nuovo modulo o di una nuova iniziativa, o dopo un cambio di architettura. Sola analisi e costosa (subagent in parallelo su tutto il repo): non corregge niente, non fa il triage dei rinvii e non è una code review di un diff."
---

# dnz:health-check

Valutazione **completa** dello stato di salute di un repo: com'è messo il codice, se la struttura
regge i moduli in arrivo, cosa conviene sistemare prima e cosa può aspettare. Produce un **report
datato** con problemi provati, un piano a fasi e una proposta di `CLAUDE.md` riscritto.

Si lancia **di rado e per un motivo**: prima di aggiungere un modulo o di aprire un'iniziativa, dopo
un cambio di architettura, o quando il repo è cresciuto molto dall'ultima volta. Guarda **tutto il
repo**, ogni volta.

> **Cosa non è.** Non è una code review: quella guarda un diff, questa i file, e trova ciò che un
> diff non mostra (una regola violata in un file che nessuno tocca da mesi, un indice mai aggiunto).
> Non fa il triage del registro dei rinvii, che è di `/dnz:deferred-triage`.

## Regole: è sola analisi

- **Non si modifica niente, non si committa, non si installa.** Gli unici file che la skill crea sono
  il report e la proposta di `CLAUDE.md` (§5). Trovi una cosa da tre righe: va nel piano, non in un
  diff.
- **I comandi di verifica che il repo ha già si lanciano** (`typecheck`, `lint`, `test`, `build`), se
  le dipendenze sono installate: «i test girano» si misura, non si deduce. Mai i test che scrivono su
  servizi veri. Se le dipendenze mancano non si installano: lo si scrive fra i limiti.
- **Niente database veri, niente produzione.** Ciò che riguarda lo stato reale (indici presenti,
  impostazioni dell'hosting) si segna «da verificare».
- **Nel report non entrano segreti né dati personali**: si cita `file:riga`, non il valore.

## 0 — Orientati

**Rileva, non presumere:**

- **Stack e dimensioni**, misurate adesso: file e righe di codice e di test, modelli, migrazioni,
  rotte, o ciò che in quel repo conta. Vanno in testa al report.
- **Commit analizzato** e branch. Se il clone è parziale (`git rev-parse --is-shallow-repository`),
  dillo: i conteggi storici non valgono.
- **Comando di verifica** e cosa gira in CI.
- **File di istruzioni per agenti**: `CLAUDE.md`, `AGENTS.md`, `.claude/rules/`, e ogni altro file
  caricato a ogni sessione. Di ciascuno, il peso in byte.
- **Documenti di pianificazione**: PRD, architettura, epic e storie. Con BMAD stanno in posti diversi
  secondo la versione (v6: gli artefatti di pianificazione con `epics.md`; v7: la cartella
  dell'initiative con `tickets/`). Se il repo non ne ha, l'area «documenti e codice» si salta, e il
  report lo dice in una riga.
- **Database**: schema, migrazioni, policy. Se non c'è, l'area si salta allo stesso modo.
- **Dove vivono i report.** Prima il `CLAUDE.md` del repo, se lo dice. Poi una serie che c'è già:
  i report di questa skill hanno in prima riga il titolo «Stato di salute — <repo>», quelli nati dal
  prompt da cui viene si chiamano di solito `docs/audit/AUDIT-<data>.md`. Si continua lì e si legge
  l'ultimo: i suoi interventi aperti si ri-verificano (§6). Altrimenti
  `docs/health-check/health-check-YYYY-MM-DD.md`.
- **Cosa è già noto**: il registro dei rinvii e i report di review o di audit che il repo conserva,
  se ci sono. Servono a non riscoprire: un problema che ha già una voce si cita con il suo id (§6).

## 1 — Domande, prima di partire

In **un messaggio solo**, ciò che serve per giudicare bene e che il repo non dice:

- **Cosa sta per arrivare**: quali moduli, quanto diversi da quelli che ci sono. Il giudizio sulla
  scalabilità (§4) dipende da questo.
- **Cosa è fuori perimetro**, e se c'è una parte che l'utente sa già fragile.

Se l'utente l'ha già detto, non si richiede. Nello stesso messaggio dichiara il perimetro, le aree
che si saltano e quanti subagent partono, e **aspetta l'ok**: è un giro costoso su tutto il repo, e
nessun subagent parte prima. Vale anche quando non c'è niente da chiedere.

## 2 — Analisi per aree

Subagent in parallelo, **uno per area**, lanciati in un messaggio solo. In un repo piccolo si fa
tutto nella sessione principale. Le aree, da raggruppare secondo le dimensioni:

1. **Architettura e confini**: dipendenze circolari, logica di business in UI o rotte, accoppiamenti
   che ogni modulo nuovo dovrebbe attraversare.
2. **Duplicazioni e incoerenze**: la stessa cosa fatta in modi diversi in punti diversi.
3. **Tipi**: `any`, cast forzati, tipi duplicati, schema e tipi che non coincidono.
4. **Database**: schema, **ogni migrazione riga per riga**, policy di sicurezza, indici per le query
   che esistono.
5. **Sicurezza**: segreti, autenticazione e autorizzazione, validazione dell'input, superficie
   esposta. Si ragiona per scenario (un anonimo sulla superficie HTTP, un utente che prova a leggere i
   dati di un altro, un valore ostile rigiocato, un leak nei log), non per elenco di file.
6. **Errori e logging.**
7. **Test**: cosa è coperto, cosa di critico non lo è, se girano, se i contratti sono provati sul
   servizio vero o solo su un fake.
8. **Dipendenze**: obsolete, inutilizzate, vulnerabili. Un advisory conta solo se il modulo
   vulnerabile è davvero importato dal codice che gira: il conteggio dello strumento è rumore.
9. **Codice morto**, file orfani, TODO accumulati.
10. **Documenti e codice**: cosa dicono PRD, architettura e storie che il codice non fa, e viceversa.
    E **gli stati**: ogni storia, epic o azione non chiusa si verifica **contro git** (`git log`,
    le PR), mai contro un altro file di stato, che eredita lo stesso errore e lo conferma. Quei file
    sbagliano quasi sempre in una direzione: dicono «aperto» per lavoro fatto e rilasciato, e la
    pianificazione dopo lo eredita. Nel report è un elenco: voce, stato scritto, stato vero, prova.
11. **File di istruzioni** (§5).
12. **Il resto**: configurazione, CI, deploy, script, struttura delle cartelle.

**A ogni subagent, nel prompt:** sola lettura; ogni problema con una prova (`file:riga` o il comando
eseguito con il suo output); problema reale e preferenza di stile tenuti separati; lo scenario in cui
il problema fa danno, non l'etichetta; e **cosa non ha guardato**.

## 3 — Verifica: niente che non sia confermato

I subagent raccolgono, la sessione principale **verifica**. Si riapre il file e si rilegge la prova
di:

- ogni problema di gravità **Critica** o **Alta**;
- ogni problema che entra nella Fase 1 del piano.

Nel report, la prova riverificata porta un **✔**. Un problema senza ✔ resta solo se la prova del
subagent è precisa, e la legenda lo dice. Un problema ipotetico («potrebbe», «se un giorno») esce.

**Un problema critico confermato si dice subito all'utente**, senza aspettare il report. Se è di
sicurezza e si può riprodurre, proponi la prova: in un ambiente isolato, con dati inventati, mai in
produzione, e **solo dopo l'ok**, perché esce dalla sola analisi (installa e avvia).

## 4 — Scalabilità verso nuovi moduli

Con le risposte del §1:

- **C'è un pattern ripetibile** per aggiungere un modulo (cartelle, rotte, accesso ai dati, permessi,
  test)? Prendi il modulo più recente e controlla se ha seguito il precedente o ne ha inventato uno.
- **Quali parti condivise tocca ogni modulo nuovo**, e quali di queste sono fragili.
- **Cosa va sistemato prima** del prossimo modulo e **cosa può aspettare**: è la divisione fra Fase 2
  e Fase 3 del piano.

## 5 — File di istruzioni

Per `CLAUDE.md` e gli altri file rilevati al §0:

- **Incongruenze con il codice**: ogni comando, percorso e convenzione citati si controllano. Un
  comando si prova, un percorso si cerca.
- **Regole contraddittorie, ripetute**, o già scritte nei documenti di pianificazione o nelle skill.
- **Cosa manca**: gli errori che i commit e le review mostrano ripetersi.
- **Peso**: cosa si può accorciare, e cosa spostare in file caricati solo quando servono.

La **versione riscritta, intera**, va in un file a sé accanto al report
(`<report>-CLAUDE-proposto.md`), non dentro: così il report resta leggibile e la proposta si confronta
con `diff`. Nel report va cosa cambia: byte prima e dopo, e **ogni regola tolta con la sua
destinazione** (in quale file va, o perché non serve più). Una regola che ha un perché non sparisce
in silenzio.

## 6 — Report

1. **Intestazione**: il titolo, sempre `# Stato di salute — <repo>` (è da quello che il giro dopo
   riconosce il report); poi data, commit, metodo, **limiti** (cosa non è stato eseguito o guardato),
   dimensioni del §0, legenda del ✔.
2. **Stato degli interventi**: una tabella, una riga per intervento del piano: ID, stato, data,
   commit o PR. Nasce tutta «aperto». È l'unica parte che si aggiorna dopo (vedi sotto).
3. **Verdetto**, 5-10 righe: stato generale e le tre cose più importanti. Anche ciò che va bene.
4. **Interventi del giro prima**, se c'è un report precedente: chiusi (con l'evidenza) e ancora
   aperti, **ri-verificati sul codice**, non ricopiati.
5. **Problemi**, in tabella: ID, area, descrizione, prova, gravità (Critica / Alta / Media / Bassa),
   complessità del fix (S ore / M giorni / L settimane), perché conta. Gli ID hanno un prefisso
   d'area e non cambiano più (`S-01`, `A-02`): li citeranno commit e PR. Le **preferenze di stile**
   stanno in una tabella a parte, dichiarate come tali.
6. **Scalabilità** (§4).
7. **Piano a fasi**: 1 critici e quick win; 2 da fare prima di nuovi moduli; 3 refactor strutturali;
   4 miglioramenti nel tempo. Per ogni intervento: cosa fare, file coinvolti, da quali altri dipende,
   come si verifica che sia riuscito.
8. **Cosa non conviene toccare adesso**, e perché.
9. **File di istruzioni**: cosa cambia, e il puntatore alla proposta (§5).

**Il piano contiene solo ciò che è emerso qui.** Un problema che ha già una voce nel registro dei
rinvii si cita con il suo id e non si riscrive; le voci del registro non si ricopiano nel piano, e
la skill nel registro non scrive. Due elenchi delle stesse cose divergono al primo aggiornamento.

**Il report è una fotografia, non un diario.** Chi poi chiude un intervento aggiorna la sua riga
nella tabella di stato, e basta: il racconto di come è andata sta nel commit e nella PR.

## 7 — Consegna

I due file restano **non committati**, e lo si dice; si committano se l'utente lo chiede, nel modo
del repo.

All'utente: il verdetto in poche frasi, le tre cose più importanti, la prima da fare, e i percorsi.
I fix partono dopo, dal piano, in sessioni e branch loro.

---

## Trappole note

**Un subagent con un'ipotesi in mano la conferma.** Dagli l'area, non il sospetto; e ciò che torna
«grave» si rilegge (§3).

**«Non ho trovato problemi» e «non ho guardato» si somigliano.** Ogni area dice cosa ha coperto; i
limiti stanno in testa al report, non in fondo.

**Il verdetto non è una lista di difetti.** Un repo sano con tre problemi veri si descrive così: chi
legge deve poter decidere se partire col modulo nuovo.

**La proposta di `CLAUDE.md` non è un riassunto.** Più corto non vuol dire migliore: si misura da
quante regole con un perché sono rimaste raggiungibili.

**Se GateGuard è attivo**, il primo `Bash` e la prima scrittura di ogni file chiedono di presentare
i fatti: mettilo in conto.
