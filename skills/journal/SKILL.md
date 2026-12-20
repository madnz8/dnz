---
name: journal
description: "Tiene il diario di bordo di un progetto (decisioni, fatti e correzioni di ogni sessione) e l'elenco delle cose aperte, da cui una sessione nuova riprende. Invocarla accende la scrittura per tutta la chat, non è un'azione una tantum."
hooks:
  PostToolUse:
    - matcher: "Write|Edit"
      hooks:
        - type: command
          command: 'bash "${CLAUDE_PLUGIN_ROOT}/skills/journal/check-entry.sh"'
---

# dnz:journal

Tiene il **diario di bordo** di un progetto di ragionamento o di lavoro con l'utente: un file
`journal.md` in cui ogni sessione lascia il **succo** di quello che ci si è detti — decisioni,
fatti portati dall'utente, correzioni, e il ragionamento quando è rilevante. È la metà della
memoria che nessun file di lavoro può ricostruire: quello che è successo parlando.

Accanto al diario tiene `open-items.md`, **le cose aperte**: cosa resta da decidere, da fare o in
attesa di qualcuno (§4). Il diario dice cosa è successo e cresce soltanto; gli aperti dicono da dove
si riparte e si riscrivono, perché una cosa chiusa ne esce.

Invocarla vuol dire: **da adesso, in questa chat, il diario si scrive.** Non è un'azione una tantum.
Una chat ripresa dopo un riavvio (`claude --resume`) va riaccesa invocandola di nuovo: il controllo
del §2 si registra all'invocazione, regge alla compattazione ma non al riavvio.

> **Non è la memoria dell'agente, ed è facile confonderle.** La memoria salva **fatti atomici e
> durevoli** — chi è l'utente, come vuole che si lavori — e vale per qualunque conversazione, anche
> di un altro progetto. Il diario tiene la **cronologia di un progetto**: quando una cosa è stata
> decisa, cosa l'ha fatta cambiare, cosa si è scoperto per strada. Una decisione superata esce dalla
> memoria e **resta** nel diario, con la data. Se una riga vale per ogni progetto, va in memoria; se
> vale per questo e ha una data, va qui.
>
> **Lo stato del lavoro non va in memoria**: una priorità, un seguito da fare, una risposta che si
> aspetta. In memoria non scade e resta su una macchina sola. Va negli aperti.

## 0 — Trova il diario, o crealo

**Rileva, non presumere.** Nell'ordine:

1. Se il `CLAUDE.md` del progetto dice dove sta il diario, o dove stanno i diari, **vale quello**.
2. `journal.md` nella radice del progetto, oppure `docs/journal.md` se il repo ha già un `docs/`
   con quel file. Se esiste, **si usa quello e la sua forma**.
3. Se non esiste, si crea `journal.md` nella radice con le regole di questa skill in testa
   (poche righe, non questa pagina intera) e la prima voce.

**Un diario per tema, non per sessione.** Un tema con una cartella sua che finisce per riempire il
diario del progetto si prende un `journal.md` suo, dentro quella cartella. Si separa d'accordo con
l'utente, e il `CLAUDE.md` del progetto lo dice, così la prossima sessione lo trova dal punto 1. Una
sessione scrive nel diario del tema su cui lavora; se ne tocca due, ciascuna parte va nel suo.

**Gli aperti stanno accanto al diario**: `open-items.md` nella stessa cartella di ogni `journal.md`,
salvo che il `CLAUDE.md` del progetto dica altro. Se non c'è, si crea alla prima cosa aperta (§4).

Prima di scrivere qualunque cosa, **leggi gli aperti per intero e le ultime due voci**. Gli aperti
dicono da dove si riparte; le voci servono a non ripetere una
decisione già presa e a non contraddirla senza dirlo.

## 1 — La data, prima di tutto

```bash
date +%F
```

Ogni voce ha in testa la data presa **dal sistema**, mai dedotta dalla conversazione, e
nell'intestazione la si scrive come la dà `date +%F` (`AAAA-MM-GG`): è la forma che il controllo del
§2 riconosce. Dentro il diario **non esistono «oggi», «ieri», «la volta scorsa»**: si scrive la data.
Il modello sbaglia spesso i riferimenti relativi al tempo, anche dentro la stessa chat nella stessa
giornata, e un «ieri» scritto in un file resta sbagliato per sempre.

## 2 — Una voce per sessione: append tra sessioni, riscrittura dentro

- **Sessione = una chat.** Se la stessa chat viene ripresa in un giorno diverso, la voce vecchia
  è chiusa e se ne apre una nuova con la data nuova. Nel dubbio sulla data: `date`, non memoria.
- **Le voci delle sessioni chiuse non si toccano mai.** Una decisione superata si registra in
  fondo, nella voce corrente, con «supera quella del <data>». Non si cancella la vecchia.
- **La voce della sessione aperta si riscrive di volta in volta.** Le oscillazioni intermedie
  spariscono. Sopravvive una riga solo quando un cambio di posizione nasce da un **dato** — allora
  resta il dato, non il ripensamento: «i contatti sono 100, non 657: il campione non regge», e basta.
- **Tetto: 20 righe, e si comprime appena lo supera**, non a fine sessione. La passata finale
  spesso non arriva — la chat si compatta o si interrompe — ed è così che nascono le voci da 167
  righe. Dopo ogni Write o Edit su un `journal.md` un controllo conta le righe non vuote della voce
  con la data di oggi e, sopra 20 righe o 300 parole, chiede di riscriverla: la si riscrive subito,
  tenendo il succo. Allungare le righe non è comprimere.

## 3 — Cosa entra

Tre tipi di riga, marcati in grassetto in testa. Snelle: la conclusione, e il perché in una riga.

- **Decisione** — con chi l'ha presa, perché conta: «Perimetro si prende, a perimetro fisso
  (utente)». Una decisione dell'agente non ancora confermata dall'utente **non è una decisione**:
  è una proposta, e si scrive come tale.
- **Fatto** — numeri, risposte di terzi, cose successe fuori dalla chat. Sono la materia che
  l'agente non può ricostruire e da cui dipende tutto il resto. Vale anche ciò che non ha cambiato
  niente: «chiesto X a Y, nessuna risposta» è un fatto che altrimenti sparisce.
- **Correzione** — dove un'analisi dell'agente era sbagliata e **su quale dato**. Serve all'utente
  per fidarsi al punto giusto e all'agente per non rifare lo stesso errore.

Il ragionamento entra **quando è parte del succo**: un'obiezione accolta con il suo argomento, un
compromesso e il perché regge. Il ragionamento lungo resta nella chat.

## 4 — Le cose aperte

`open-items.md` è una lista sola, una riga per cosa aperta, con il tipo in grassetto in testa e,
fra parentesi, chi deve muoversi:

- **Da decidere** (chi decide) — la domanda, con le opzioni se ci sono.
- **Proposta** (agente) — cosa propone l'agente; aspetta l'ok dell'utente.
- **Da fare** (chi) — un passo concordato e non ancora fatto.
- **In attesa** (di chi) — una risposta o un evento fuori dalla chat.

Ogni riga finisce con «aperta il AAAA-MM-GG» (da `date +%F`, come al §1) e, se serve, con dove
leggere il resto: un documento, una voce del diario. In testa al file, come nel diario, poche righe
di regole.

```md
- **Da decidere** (utente) — formato dell'export mensile: CSV o Excel. Aperta il 2026-12-20, `analisi.md` 4.2.
```

- **Si scrive quando nasce**: una proposta dell'agente, una domanda rimasta senza risposta, un passo
  rimandato. Il diario racconta, se è parte del succo, che è nata; la cosa da chiudere sta qui.
- **Chi la chiude la toglie, subito**: una decisione presa, un passo fatto, una risposta arrivata.
  La riga esce dagli aperti e la chiusura va nella voce del diario di quella sessione, come
  Decisione o Fatto, con «chiude l'aperto del <data>». Gli aperti non tengono storia: la storia è
  il diario. Una proposta lasciata cadere esce allo stesso modo, ma solo dopo l'ok dell'utente,
  perché lasciarla cadere è una scelta.
- **Niente stati intermedi**: se la cosa cambia, si riscrive la riga.
- **A inizio sessione** si nominano all'utente gli aperti che toccano il lavoro di oggi.
- **Primo impianto.** Se il file non c'è e il diario ha già righe Proposta o «da decidere», prima
  di crearlo si raccolgono quelle che nessuna voce successiva ha chiuso, si mostrano all'utente e si
  scrivono quelle che conferma ancora aperte. Lo stesso per lo stato del lavoro di questo progetto
  trovato in memoria: si propone di spostarlo qui e, dopo l'ok, si toglie dalla memoria.

## 5 — Quando si scrive, e come

**Durante la sessione, non alla fine.** A ogni risposta si valuta se c'è una decisione, un fatto o
una correzione nuova, e si aggiorna la voce subito: una sessione interrotta a metà deve aver già
lasciato traccia. Se la sessione chiude in modo ordinato, un'ultima passata per il succo.

**Si scrive con Edit o Write, mai dalla shell** (`cat >>`, `sed`, heredoc): il controllo del §2
guarda solo quei due strumenti, e una voce scritta da shell non la misura nessuno.

**Mentre un giro automatico lavora sullo stesso ramo, diario e aperti non si toccano.** Un giro come
`bmad-loop` costruisce ogni storia in una copia a parte del repo, e la storia scrive anche lei nel
diario; poi riunisce il suo ramo a quello dell'epic. Se intanto la cartella principale ha scritto
nello stesso file, git trova due aggiunte nello stesso punto e il giro si ferma. Il segnale è lo
strumento del giro (`bmad-loop ls`: nessun giro `running` o `paused`); intanto le righe si tengono
da parte e si scrivono a giro finito.

## 6 — Cosa resta fuori

- Il lavoro **sugli strumenti** della chat stessa — creare o modificare questa skill, sistemare
  file di configurazione, permessi. Il diario racconta il progetto, non il cantiere.
- I **dettagli operativi**: ID di esecuzione, orari al secondo, hash, versioni, percorsi di backup.
  Stanno nei file di lavoro, e il diario li linka. Se file di lavoro non ce ne sono, non entrano.
- Le cose aperte: in un diario cronologico si perdono, e stanno negli aperti (§4). Negli aperti a
  sua volta non va il racconto: una riga per cosa, il resto nel diario o nei documenti.
- Il verbale: il tetto è al §2.
