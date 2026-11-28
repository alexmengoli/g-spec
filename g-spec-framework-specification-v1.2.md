# g-spec — Framework Implementation Specification

**Versione:** 1.2 (MVP — lightweight, iterative game development)  
**Destinatario:** Codex, agente incaricato di implementare il framework  
**Prodotto:** g-spec — Spec-driven game development framework  
**Formato:** requisiti normativi, contratti operativi, esempi e criteri di accettazione

---

## 0. Istruzioni per Codex

Implementa **g-spec**, non un videogioco. Il risultato deve essere un repository riutilizzabile che permetta a un utente di partire dalla descrizione di un gioco, definirne le specifiche mediante un'intervista, implementarle singolarmente in graybox e rifinirle fino a ottenere un gioco completo.

Leggi integralmente questo documento prima di modificare il repository. Ispeziona eventuali file esistenti, preserva le modifiche dell'utente e segnala conflitti. Rispetta le convenzioni Codex e Agent Skills effettivamente supportate nell'ambiente. Usa i requisiti di questo documento come criteri di consegna; gli esempi di gioco non sono funzionalità da implementare nel framework.

Procedi per incrementi testabili. Non limitarti a creare README o stub: implementa le sette skill utilizzabili e le due asset factory funzionanti, con esempi minimi e test. Se un requisito tecnico non è realizzabile nell'ambiente disponibile, documenta il limite, implementa quanto verificabile e non simulare un successo. Non inventare SDK, servizi, API, installazioni riuscite o risultati di test.

I termini **MUST** (obbligatorio), **SHOULD** (raccomandato, salvo motivazione), **MAY** (facoltativo) distinguono requisiti e opzioni. Dove questo documento prescrive un contratto, non sostituirlo con una diversa architettura senza autorizzazione. Le scelte di implementazione interne che non alterano i contratti sono delegate a Codex.

### 0.1 Risultato atteso

- Sette skill Codex native con `SKILL.md` validi, brevi e mirati.
- Due tool locali reali: `asset-3d` e `asset-2d`.
- Template minimi per progetto, specifiche e istruzioni di repository.
- `GUIDE.md` per l'utente e `README.md` per installazione, prerequisiti e sviluppo del framework.
- Test e fixture minime per le factory; scenari di verifica per le skill.
- Istruzioni di installazione e utilizzo da un repository di gioco vuoto.
- Nessuna infrastruttura superflua o dipendenza obbligatoria dalle factory per chi non le usa.

### 0.2 Indice

1. Visione, principi e non-obiettivi
2. Struttura e installazione
3. Modello documentale delle specifiche
4. Ciclo di vita, dipendenze e milestone
5. Regole comuni delle skill
6. `g-spec-init`
7. `g-spec-discover`
8. `g-spec-status`
9. `g-spec-graybox`
10. `g-spec-asset`
11. `g-spec-refine`
12. `g-spec-change`
13. Asset tool: contratti condivisi
14. Asset 3D — utility e authoring diretto
15. Asset 2D — utility e authoring diretto
16. Workflow end-to-end di esempio
17. Test e criteri di accettazione
18. Piano di implementazione e consegna
19. Riferimenti e decisioni MVP

---

## 1. Visione, principi e non-obiettivi

### 1.1 Visione

L'utente descrive il gioco in circa 10–20 righe. g-spec conduce una discovery adattiva e approfondita, trasforma le decisioni in specifiche modulari, stabilisce le dipendenze e permette all'utente di scegliere quale specifica implementare. L'AI è un esecutore guidato, non il game designer autonomo.

Prima si rende il gioco giocabile, con forme primitive, controlli funzionanti, schermate grezze e placeholder. Solo dopo l'approvazione del prototipo complessivo si investe nella presentazione finale. Il sistema deve permettere iterazioni sul gameplay senza invalidare indiscriminatamente il lavoro già approvato.

Il framework deve funzionare per un platform 2D, un puzzle, un simulatore 3D o altri generi, senza incorporare un particolare motore come requisito globale. Godot, Unity, Unreal, web o altre tecnologie sono scelte di progetto, da prendere durante la discovery. Blender è una dipendenza del solo tool 3D, non del gioco o delle skill in generale.

### 1.2 Principi inderogabili

| ID | Requisito |
|---|---|
| P-01 | Nessuna decisione significativa di design, UX, art direction o architettura viene presa in silenzio. |
| P-02 | Le specifiche approvate sono la fonte di verità del comportamento desiderato. Il codice non può riscriverle implicitamente. |
| P-03 | Ogni implementazione ha un obiettivo e uno scope identificabili. Non implementare automaticamente le dipendenze o altre spec. |
| P-04 | La discovery produce direttamente le spec e le dipendenze; non introdurre skill di specification o planning separate. |
| P-05 | La verifica è parte della skill responsabile del lavoro; non esiste una skill validate separata. |
| P-06 | Grayboxing e refinement sono fasi della stessa spec, non documenti duplicati. |
| P-07 | Le approvazioni umane devono essere esplicite; un test riuscito non equivale ad approvazione umana. |
| P-08 | Ogni skill riprende il lavoro leggendo il repository, senza richiedere memoria della conversazione precedente. |
| P-09 | Caricamento selettivo del contesto: leggere solo le informazioni rilevanti e i contratti dipendenti. |
| P-10 | La produzione di asset usa strumenti ripetibili dove possibile, con controllo tecnico e revisione visiva. |
| P-11 | No over-engineering: preferire convenzioni, file semplici e strumenti già disponibili. |
| P-12 | Un blocco o un'ambiguità non risolvibili devono essere riportati, non aggirati con scelte inventate. |
| P-13 | Le spec di gioco sono scritte in inglese, con bullet brevi, atomici e verificabili. |
| P-14 | Il processo consente sperimentazione controllata del gameplay e approvazioni collettive esplicite. |

### 1.3 Decisioni dell'utente vs discrezionalità tecnica

Chiedere tutte le decisioni che cambiano il risultato osservabile, il costo, il gameplay, i vincoli tecnici o il lavoro futuro. Non interrogare l'utente su ogni nome di variabile o dettaglio interno equivalente.

Ogni decisione non ancora definita ha una delle seguenti classificazioni:

- **Required**: necessaria alla fase corrente; blocca approvazione o implementazione finché non viene risolta.
- **Deferred**: rimandata a una fase esplicita, con motivazione; non blocca il lavoro precedente se non ne altera il contratto.
- **Delegated**: l'utente autorizza espressamente la scelta dell'AI, specificando i limiti. L'AI registra la scelta effettuata nella spec, non nella sola conversazione.

Le convenzioni tecniche interne e reversibili, come nomi privati e organizzazione locale del codice coerente con il progetto, sono delegate per default. Nuove dipendenze, servizi esterni, modifiche a contratti pubblici o variazioni di comportamento non lo sono. L'utente può approvare gruppi di scelte, ma il silenzio non è consenso.

### 1.4 Non-obiettivi dell'MVP

Non implementare database, dashboard web, server MCP, orchestrazione multi-agente, agenti persistenti, vector store, backlog duplicati, un motore di gioco, installer complessi, sistema di plugin proprietario, Spec Validator dedicato, Dependency Resolver dedicato o Level Factory generica. Le verifiche strutturali e la lettura delle dipendenze sono responsabilità delle skill; usare normali comandi di filesystem o shell quando utile, senza trasformarli in un sottosistema di project management.

Non implementare un servizio AI di generazione immagini o modelli. Un eventuale generatore esterno è una capacità opzionale dell'ambiente e richiede disponibilità reale e autorizzazione; le due factory locali devono avere valore anche offline.

---

## 2. Struttura e installazione

### 2.1 Repository del framework (sorgente canonico)

```text
g-spec/
├── skills/
│   ├── g-spec-init/SKILL.md
│   ├── g-spec-discover/SKILL.md
│   ├── g-spec-status/SKILL.md
│   ├── g-spec-graybox/SKILL.md
│   ├── g-spec-refine/SKILL.md
│   ├── g-spec-asset/SKILL.md
│   └── g-spec-change/SKILL.md
├── tools/
│   ├── asset-3d/
│   │   ├── README.md
│   │   ├── render.py
│   │   ├── inspect.py
│   │   ├── export.py
│   │   ├── examples/
│   │   └── tests/
│   └── asset-2d/
│       ├── README.md
│       ├── preview.py
│       ├── inspect.py
│       ├── export.py
│       ├── requirements.txt
│       ├── examples/
│       └── tests/
├── templates/
│   ├── vision.md
│   ├── spec.md
│   └── AGENTS.md
├── GUIDE.md
└── README.md
```

File di supporto aggiuntivi sono ammessi solo se necessari (ad es. moduli Python piccoli, riferimenti discovery, test scenario o gitignore). Non introdurre ulteriori skill o tool. Non duplicare i contratti tra più file: il template spec è canonico per i metadati, GUIDE per il workflow comune, README di ciascuna factory per il suo contratto CLI. Non creare un interprete di ricette, un DSL grafico o wrapper delle primitive Blender. Gli script di authoring sono specifici del singolo asset; le utility condivise si occupano solo di preview, ispezione ed esportazione.

### 2.2 Installazione in un repository di gioco

`skills/` è il layout sorgente del framework, non una garanzia di discovery automatica da parte di Codex. L'installazione MVP deve documentare il layout locale al progetto:

```text
my-game/
├── .agents/
│   └── skills/
│       ├── g-spec-init/SKILL.md
│       ├── g-spec-discover/SKILL.md
│       ├── g-spec-status/SKILL.md
│       ├── g-spec-graybox/SKILL.md
│       ├── g-spec-refine/SKILL.md
│       ├── g-spec-asset/SKILL.md
│       └── g-spec-change/SKILL.md
└── .g-spec/
    └── framework/
        ├── GUIDE.md
        ├── templates/
        └── tools/
```

L'installazione copia le sette directory skill complete (incluse eventuali references locali) in `.agents/skills/`, e i materiali condivisi sotto `.g-spec/framework/`. Non richiedere symlink, percorsi assoluti o un'installazione globale. Le skill installate trovano i materiali condivisi a partire dalla root del repository di gioco; il README spiega la differenza tra uso del sorgente e uso installato.

Fornire istruzioni manuali concise per Windows PowerShell e macOS/Linux. Non serve un installer dedicato. Prima di copiare su un progetto esistente controllare le collisioni; preservare skill di terze parti e chiedere conferma per aggiornamenti sovrascriventi. Spiegare come verificare che Codex riconosca le skill e riaprire la sessione se necessario. La sintassi `$g-spec-graybox gameplay/movement` è una richiesta in chat con skill e argomento testuale, non un comando shell o una CLI custom.

Il README deve indicare come aggiornare il framework senza toccare `specs/`, `.g-spec/vision.md` o il codice di gioco, e come rimuoverlo senza cancellare i dati dell'utente. Non installare pacchetti o scaricare binari automaticamente all'esecuzione di una skill.

### 2.3 Repository di gioco dopo init

```text
my-game/
├── .agents/skills/              # skill installate
├── .g-spec/
│   ├── framework/              # materiali runtime del framework
│   └── vision.md               # visione + approvazioni globali
├── specs/                      # spec del gioco, raggruppate per area
├── AGENTS.md                    # regole essenziali, integrate se già esiste
└── ...                         # codice, scene, assets: struttura scelta dal gioco
```

Non creare in anticipo cartelle per tutte le aree possibili. Crearle quando una spec le richiede. Non imporre `src/`, `assets/`, `levels/` o struttura del motore. Non inizializzare Git o creare commit senza richiesta. Evitare file di cache/report persistenti di status; il report si ricava dai metadati. I file binari di gioco e sorgenti degli asset seguono le scelte del progetto.

### 2.4 Formato delle skill e contesto

Ogni `SKILL.md` ha front matter YAML con `name` identico alla directory e `description` distintiva, specifica su quando utilizzare la skill. Nel corpo: scopo, input, procedura, output, condizioni di stop, limiti di modifica e riferimenti da leggere solo se necessari. Il testo deve essere operativo, non un saggio sulla metodologia.

Mantenere le skill in inglese, con istruzioni operative brevi e liste puntate. Puntare a 60–150 righe come limite orientativo, non come lunghezza minima; se un'area richiede dettaglio, spostarlo in un riferimento mirato. GUIDE non deve contenere istruzioni di implementazione delle singole factory. I template non vengono caricati durante status se non servono. La discovery non carica gli script Blender. La validazione delle factory non passa attraverso una skill separata.

`AGENTS.md` generato nel gioco deve limitarsi alle regole invarianti (spec prima del codice, scope, approvazione, fonti di verità, preservare cambiamenti utente). Se il file esiste, proporre una piccola integrazione e ottenere conferma prima di modificarlo; non sostituire istruzioni esistenti.

---

## 3. Modello documentale delle specifiche

### 3.1 Modularità e granularità

Una spec rappresenta un'unità coerente di progettazione e lavoro, con risultato verificabile. Deve poter essere implementata da sola una volta soddisfatte le dipendenze della fase. Non dividere per singolo pulsante se non ha comportamento autonomo, né unire tutto il gameplay in un documento enorme.

Esempi di confini: `gameplay/vehicle-movement`, `gameplay/pallet-pickup`, `entities/forklift`, `ui/main-menu`, `world/level-generation`, `assets/forklift-model`. L'entità definisce il contratto funzionale e fisico; il modello definisce la rappresentazione visuale compatibile. Le dimensioni che influiscono sulle collisioni appartengono alla spec dell'entità, non vanno duplicate nel modello. Una spec può contenere requisiti condivisi tra le fasi e requisiti specifici della fase.

Le aree sono dinamiche: core, gameplay, entities, world/levels, UI, assets, audio, technical, release, ecc. Sono esempi e non cartelle obbligatorie. Un contratto trasversale (art direction, architettura, controlli, regole) appartiene alla sua spec canonica. Non creare spec vuote solo per coprire una categoria.

### 3.2 Identificazione e naming

- Il percorso relativo a `specs/`, senza `.md`, è l'ID stabile: es. `gameplay/vehicle-movement`.
- Usare kebab-case per segmenti e nome del file, senza spazi. L'ID deve coincidere con il percorso; non introdurre anche codici numerici globali da sincronizzare.
- Rinomina e spostamento solo tramite change, aggiornando i riferimenti e verificando i dipendenti. Non riutilizzare ID di spec rimosse per contenuti non correlati.
- Requisiti locali `R1`, `R2` e criteri `G-AC1`, `F-AC1` sono stabili all'interno della spec; riferimenti inter-spec includono ID e, se serve, ancora/requirement ID.

### 3.3 Front matter canonico

```yaml
---
id: gameplay/vehicle-movement
title: Vehicle movement
design: approved
graybox: pending
refinement: pending
refinement_executor: refine
dependencies:
  graybox:
    - spec: entities/forklift
      phase: graybox
    - spec: technical/input-system
      phase: graybox
  refinement: []
---
```

| Campo | Valori / significato |
|---|---|
| `id` | ID stabile, obbligatorio |
| `title` | Titolo leggibile |
| `design` | `draft`, `approved` |
| `graybox` | Stato di fase, vedi §4 |
| `refinement` | Stato di fase, vedi §4 |
| `refinement_executor` | `refine`, `asset`, `none`; `none` solo per refinement non applicabile |
| `dependencies.graybox` | Lista di precondizioni di fase; default esplicito `[]` |
| `dependencies.refinement` | Lista di precondizioni di fase; default esplicito `[]` |
| `tunable_parameters` | Facoltativo; solo parametri di sperimentazione approvati (§3.5.1) |

`phase` nelle dipendenze: `design`, `graybox` oppure `refinement`. Una dipendenza `design` serve quando occorre solo un contratto approvato; una dipendenza `graybox`/`refinement` quando occorre il relativo lavoro già approvato. Le dipendenze di refinement non duplicano il requisito implicito di graybox propria completata o non applicabile. Una fase N/A non costituisce una dipendenza implementativa valida: usare il contratto di design o la fase applicabile. Riferimenti inesistenti, self-dependency e cicli tra nodi di fase sono errori. Riferimenti concettuali non bloccanti nel testo non sono dipendenze di esecuzione.

Esempio spec asset indipendente: `graybox: not_applicable`, `refinement: pending`, `refinement_executor: asset`. Esempio spec puramente funzionale: `refinement: not_applicable`, `refinement_executor: none`. Esempio spec solo contrattuale (art direction): entrambe le fasi `not_applicable`, ma almeno un criterio di approvazione di design nel testo. Non inventare una implementazione per ottenere un contatore verde.

### 3.4 Corpo del template

```markdown
# Objective
- [One short sentence describing the outcome.]

## Requirements
- R1: ...
- R2: ...

## Constraints and scope
- [One constraint, exclusion or reference per bullet.]

## Grayboxing
### Implementation requirements
- ...
### Acceptance criteria
- G-AC1 (R1): ...

## Refinement
### Implementation requirements
- ...
### Acceptance criteria
- F-AC1 (R2): ...

## Decisions
- [Open, deferred or delegated decision; phase and limits.]

## Implementation and review
- Graybox: [files, checks and approval, if applicable]
- Refinement: [files, checks and approval, if applicable]
```

Eliminare sezioni non rilevanti o indicare `Not applicable` con motivazione, evitando boilerplate ripetitivo. Per decisioni obbligatorie e differite usare voci con identificatore locale se serve e indicare `phase: design|graybox|refinement`, la domanda, il motivo, la risposta o la delega. Decisioni risolte entrano nei requisiti canonici; non duplicarle in un secondo registro. Conservare solo la nota di delega o la motivazione quando utile.

La review registra almeno cosa è stato implementato, riferimenti ai file principali, criteri soddisfatti/non soddisfatti, test effettivamente eseguiti (comando e esito sintetico), verifiche manuali richieste e approvazione dell'utente quando ricevuta. Non inserire log integrali, hash di commit obbligatori o cronologie verbose. Git conserva la storia quando presente. Un'approvazione deve specificare la fase e il risultato cui si riferisce.

### 3.4.1 Writing standard — obbligatorio per tutte le spec di gioco

- English only for generated spec text, headings, requirements, constraints, decisions and review notes.
- Keep literal user-provided strings, UI translations and source quotations unchanged when required.
- Use Markdown bullets, not long narrative paragraphs.
- Use one decision, requirement or check per bullet.
- Prefer one short sentence per bullet; target roughly 10–25 words when practical.
- Split compound requirements into separate bullets and stable local IDs.
- Use explicit verbs: `Move`, `Show`, `Prevent`, `Store`, `Export` or equivalent.
- Use measurable values, units, conditions and exceptions when approved.
- Use nested bullets only for genuinely related details; avoid deep nesting.
- Use small tables for structured numeric data only when clearer than bullets.
- Omit empty sections, generic advice, rationale already known and repeated contracts.
- Do not truncate meaningful requirements to meet a word or line limit.
- Keep explanations and questions in the user's preferred language in chat.
- Apply this standard to new specs and to sections changed during discovery/change/review; avoid unrelated rewrites.

Example (illustrative values only):

```markdown
# Objective
- Allow the player to drive the forklift.

## Requirements
- R1: Move forward and backward.
- R2: Limit forward speed to 4 m/s.
- R3: Steer using the rear wheels.
- R4: Prevent lateral translation.

## Grayboxing
### Acceptance criteria
- G-AC1 (R1): Forward and reverse inputs move the vehicle in the expected direction.
- G-AC2 (R2): Measured forward speed does not exceed 4 m/s by more than 0.1 m/s.
- G-AC3 (R3): Steering rotates the rear wheels and changes the vehicle heading.
- G-AC4 (R4): No direct lateral movement is available.
```

Il documento di implementazione del framework può essere dettagliato (e resta in italiano); le specifiche che il framework genera per il gioco devono essere concise. Non trasformare questo standard in un lint tool, né creare una spec solo per rispettare una quota di file.

### 3.5 Criteri di accettazione

Ogni requisito implementativo deve essere verificabile da almeno un criterio (o da un criterio condiviso referenziato). Preferire condizioni osservabili, valori, tolleranze, esempi, edge case e risultati attesi. Distinguere verifiche automatiche, manuali e visive; non imporre test unitari per il gusto estetico. I criteri non devono contenere affermazioni vaghe come «bello», «fluido», «buon design» senza riferimenti o valutazione esplicita dell'utente.

Esempi illustrativi: `G-AC1: Forward speed stays within the R1 limit, with a tolerance of 0.1 m/s.`; `F-AC1: Replace the placeholder without changing colliders or attachment points.`; `F-AC2: Obtain visual approval of front and isometric views.`

### 3.5.1 Tunable parameters (opzionali)

- Usare solo per valori che beneficiano di playtest: speed, acceleration, camera distance, difficulty, timings, ecc.
- Registrare nella spec proprietaria un valore iniziale, intervallo autorizzato, unità e valore corrente; non duplicare numeri in altri requisiti.
- L'utente approva l'intervallo e le condizioni del test. Non autorizza automaticamente un cambiamento di design fuori da tali limiti.
- Esporre il parametro con i meccanismi nativi del motore o una semplice costante/configurazione. Non creare un sistema di tuning generico.
- Modificare entro l'intervallo durante la review della skill esecutrice su richiesta dell'utente o delega esplicita, senza `change` separato.
- Aggiornare il valore corrente e rieseguire i criteri impattati. Se il valore era già approvato, riaprire le fasi interessate e le milestone pertinenti (§4.4).
- Prima del completamento, l'utente approva il valore effettivo e i risultati del playtest. Il valore finale resta registrato nella spec.
- Cambiare l'intervallo, la semantica o i vincoli richiede `g-spec-change`.

Esempio facoltativo, da inserire nel front matter solo se necessario:

```yaml
tunable_parameters:
  movement_speed:
    initial: 5.0
    min: 3.0
    max: 8.0
    current: 5.0
    unit: m/s
```

La spec resta la fonte di verità progettuale; il valore runtime deve corrispondere al valore corrente registrato. I test verificano anche questa corrispondenza.

### 3.6 Vision e milestone globali

`.g-spec/vision.md` contiene il testo originale dell'utente, eventuali decisioni globali non attribuibili a una spec (es. perimetro del prodotto), l'indicazione delle aree esaminate in discovery e le sole approvazioni globali non derivabili dallo stato delle spec. Non diventa un secondo GDD. Conservare il testo originale della vision anche se non è in inglese; le spec di gioco e le note operative generate sono invece in inglese. Esempio iniziale:

```yaml
---
framework_version: '1.2'
discovery: draft
graybox_approval: pending
final_approval: pending
---
```

Stati di `discovery`: `draft`, `approved`; degli altri due campi: `pending`, `approved`, `stale`. Lo stato globale calcolato (es. 12/20 spec graybox) non è salvato qui. Se l'utente approva globalmente, conservare una riga di evidenza sintetica con ciò che è stato provato e la decisione esplicita. Le eccezioni al gate globale sono annotate nella vision indicando scope, motivazione e approvazione; non modificano i denominatori o equivalgono a milestone approvata.

---

## 4. Ciclo di vita, dipendenze e milestone

### 4.1 Stati e transizioni

Lo stato di design è separato dagli stati delle due fasi implementative. `approved` sul design significa che il contratto è approvato, incluse eventuali decisioni esplicitamente differite; non significa che tutte le decisioni estetiche siano già state risolte.

| Stato fase | Significato |
|---|---|
| `pending` | Fase applicabile, non iniziata |
| `in_progress` | Lavoro iniziato ma non pronto per accettazione |
| `in_review` | Risultato disponibile; in attesa di verifiche/approvazione umana |
| `completed` | Criteri soddisfatti e approvazione umana registrata |
| `not_applicable` | Fase esclusa esplicitamente nel design, con motivazione |
| `stale` | Risultato precedente potenzialmente non conforme dopo una modifica; richiede revisione o reimplementazione |

Transizioni ordinarie: `pending -> in_progress -> in_review -> completed`; rifiuto della review o prosecuzione dopo uno sketch/checkpoint intermedio accettato `in_review -> in_progress`; cambiamento rilevante `completed/in_review/in_progress -> stale`; ripresa `stale -> in_progress` (anche solo per rivalidare, senza riscrivere codice se non serve). Se la review manca di verifiche obbligatorie, la fase resta `in_review` o `in_progress` a seconda che il risultato sia pronto. I criteri non superati non possono essere marcati completati. Nessun campo `blocked`: è uno stato derivato. `not_applicable` non è una scorciatoia: la modifica dell'applicabilità richiede change o approvazione del draft.

Design: `draft -> approved` mediante approvazione esplicita. Durante una proposta di modifica non approvata mantenere il contratto vigente; registrare la proposta come tale se serve persistenza, senza alterare i requisiti approvati. Dopo approvazione della nuova versione il design resta/torna `approved` e vengono aggiornate le fasi impattate. Se l'utente ritira il contratto senza sostituirlo, `draft` e fasi pertinenti non valide. Una scelta ancora necessaria per la fase corrente impedisce l'avvio anche con design approvato e deferred relativo.

### 4.2 Readiness per fase

Per iniziare una fase di una spec occorre:

1. ID risolto senza ambiguità, design approvato, fase applicabile e non già completata (salvo nuova richiesta approvata).
2. Nessuna decisione Required irrisolta per quella fase, incluse decisioni differite giunte a scadenza. È ammesso chiarirle con l’utente prima dell’avvio effettivo, senza implementare fino alla risoluzione.
3. Tutte le dipendenze di fase soddisfatte: design approvato oppure fase `completed`, secondo la voce. Non considerare `in_review` equivalente a `completed`.
4. Per il refinement, graybox propria `completed` o `not_applicable` e gate globale approvato, salvo eccezione esplicita. Esecutore appropriato (`refine` oppure `asset`).
5. Nessun conflitto noto con file dell'utente, istruzioni del repository o ambiente indispensabile. Per graybox verificare il gate discovery o lo scope autorizzato del prototipo (§4.3.1).

Una dipendenza di design è sufficiente per lavorare su un placeholder quando non serve codice della spec dipendente. Una dipendenza di implementazione non viene aggirata inventando stub che violano il contratto. Una dipendenza mancante va indicata con ID e fase; non implementarla automaticamente.

### 4.3 Gate globali

- **Discovery approved**: l'utente ha approvato il perimetro iniziale, le spec note e le decisioni necessarie al graybox. Prima di questa approvazione non si parte con il graybox normale, salvo il Core Gameplay Prototype esplicitamente autorizzato (§4.3.1) o un singolo esperimento approvato. Documentare scope e autorizzazione.
- **Graybox ready for approval**: discovery approvata, tutti i design rilevanti approvati, tutte le fasi graybox applicabili completate, nessun blocco per il prototipo e game loop completo verificabile.
- **Graybox approved**: oltre alla readiness, prova integrata del gioco (avvio, loop, vittoria/sconfitta se previste, menu e transizioni applicabili), e approvazione esplicita dell'utente. Le spec solo refinement possono avere decisioni differite. Da qui è permessa la rifinitura normale.
- **Game ready for approval**: tutti i design approvati, tutte le fasi applicabili completate, nessuna decisione aperta necessaria alla consegna, nessun placeholder provvisorio non autorizzato, criteri di release del progetto soddisfatti.
- **Game complete**: prova integrata finale e approvazione esplicita dell'utente. Include build/export se previsti dal perimetro; non significa pubblicazione automatica su store.

Il comando `g-spec-graybox` senza target, quando il graybox è ready, conduce la review globale. Se non è ready, mostra i blocchi e non implementa alcunché senza target. Analogamente `g-spec-refine` senza target conduce la review finale quando pronta; altrimenti mostra i blocchi. `g-spec-status` resta read-only: non scrive approvazioni. Una review globale non può approvare implicitamente spec ancora incomplete.

### 4.3.1 Core Gameplay Prototype (opzione raccomandata per giochi sperimentali)

- In discovery proporre una scelta semplice: complete discovery first oppure core gameplay prototype first.
- Se l'utente sceglie il prototipo anticipato, identificare il più piccolo loop giocabile e le sole spec necessarie, comprese le dipendenze.
- Approvare quelle spec e registrare nella vision un elenco di ID autorizzati al graybox prima della discovery globale, l'obiettivo della prova e la decisione dell'utente.
- Usare gli stessi comandi `g-spec-graybox <spec>` e gli stessi stati, test e review. Nessuna nuova skill, milestone o tipo di spec.
- Non autorizzare automaticamente dipendenze fuori dall'elenco; chiedere estensione dello scope quando necessaria.
- Provare il core gameplay integrato; registrare il feedback nella vision e nelle spec proprietarie. Usare change per modifiche di design, oppure tuning entro limiti approvati.
- Riprendere `g-spec-discover` per le aree restanti. Non scartare o ricreare automaticamente le spec già validate.
- Il gate globale di discovery resta draft fino all'approvazione completa. Il gate globale graybox e quello finale mantengono le condizioni ordinarie; il core prototype non autorizza il refinement generale.
- `g-spec-status` mostra le spec del prototipo autorizzate, le review pendenti e il prossimo passo, senza aggiungere contatori persistenti.

Esempio: provare guida, sollevamento e posizionamento di un pallet prima di definire in dettaglio progressione, livelli e menu finali.

### 4.4 Cambiamenti e invalidazione

Invalidare solo le fasi per cui cambia un requisito, un criterio o un contratto di dipendenza. Propagare l'impatto transitivo quando una modifica rende non affidabile il contratto consumato; non marcare l'intero progetto stale per una variazione estetica locale. Se un contratto di dipendenza diventa stale, i dipendenti non possono essere considerati pronti fino a rivalidazione; se già completati, marcare stale quando l'impatto è reale o non escludibile. Documentare una ragione sintetica per ogni invalidazione.

Se si modifica il graybox approvato, invalida `graybox_approval` e `final_approval` quando erano approved; una modifica solo di refinement non invalida il graybox, ma può invalidare `final_approval`. Se emerge un cambiamento di scope, chiedere approvazione della discovery aggiornata (eventuale riapertura di `discovery`). Una milestone precedentemente pending resta pending. Il codice esistente non viene cancellato automaticamente; `stale` significa che le evidenze di conformità non sono più sufficienti. Applicare la stessa invalidazione quando si riapre una fase per un bug confermato, per drift rilevante o per tuning di un valore già approvato; non modificare requisiti che restano validi.

---

### 4.5 Bug e implementation drift

- Una fase `completed` può tornare `stale` e poi `in_progress` su segnalazione di bug, richiesta di nuova review o modifica rilevante del runtime.
- Riutilizzare la skill esecutrice (`graybox`, `refine`, `asset`) con lo stesso ID. Non usare change per correggere una violazione di un requisito esistente.
- Se il feedback evidenzia un requisito mancante, ottenere la decisione dell'utente e applicare change prima di implementare la nuova regola.
- Correggere, rieseguire verifiche e ottenere nuova approvazione. Invalidare solo dipendenze e milestone realmente coinvolte.
- Per facilitare la rilevazione di drift, registrare in review i percorsi principali e, se Git è disponibile, un riferimento verificabile alla versione provata (es. commit se il contenuto è committato; altrimenti hash dei soli file rilevanti quando utile).
- Al ritorno su una spec o in una review globale, confrontare le evidenze disponibili con lo stato effettivo. Una modifica di file è un segnale da esaminare, non una prova automatica di regressione.
- Status resta read-only: può segnalare drift sospetto sulla base di evidenze a basso costo, senza scansione completa del codice o modifica di stati. Suggerisce la skill esecutrice per verifica.
- Se non c'è baseline verificabile, indicare che la conformità corrente non è stata verificata. Non promettere rilevazione automatica universale o un monitoraggio continuo.
- Nessun commit automatico, database, watcher o tool dedicato.

---

## 5. Regole comuni delle skill

### 5.1 Protocollo di esecuzione

Ogni skill deve risolvere la root del repository e rispettare le istruzioni applicabili, controllare che i file necessari esistano, leggere il minimo contesto sufficiente, determinare lo stato corrente e dichiarare eventuali blocchi. Scrivere solo i file autorizzati dal proprio scope. Terminare con un risultato concreto, stato aggiornato se applicabile, verifiche, eventuale azione manuale e prossimo comando suggerito.

Per le skill che accettano `<spec>`, l'argomento è l'ID canonico. Accettare anche il path esatto sotto `specs/` se univoco. Se non esiste o è ambiguo, mostrare candidati e chiedere; non scegliere per somiglianza. Non interpretare l'argomento come shell code. `g-spec-status` non ha modalità, flag o sotto-comandi nell'MVP.

### 5.2 Approvazioni e ripresa

Ogni approvazione riguarda un risultato esplicito: contratto di spec, implementazione graybox, candidato asset, refinement o milestone. Può essere data nella stessa risposta dell'utente se inequivocabile, oppure in una sessione successiva. Dopo una pausa, la skill ricostruisce il contesto dalle note di review; non chiede nuovamente ciò che è registrato. Se il contenuto è cambiato materialmente dopo l'ultima review, presentare il nuovo risultato per approvazione.

I test automatici, gli screenshot e le misurazioni costituiscono evidenze, non autorizzazioni. Non chiedere approvazione in modo artificiale per ogni comando innocuo: il gate è a livello di unità di lavoro. Rispettare comunque sandbox, permessi ed eventuali conferme richieste dall'ambiente. Un fallimento di un test deve essere spiegato e non mascherato rimuovendo test o modificando la spec.

### 5.2.1 Approvazioni collettive e feedback naturale

- L'unità di implementazione rimane una singola spec. Non aggiungere comandi batch o eseguire dipendenze implicitamente.
- L'utente può approvare insieme più design o risultati già in review, se ciascun ID, fase, candidato e verifica è elencato esplicitamente.
- Consentire approvazione parziale: gli elementi rifiutati o non verificati restano aperti.
- Per review implementative, la skill esecutrice può registrare un'approvazione collettiva di risultati già in review della propria competenza. Non implementa gli altri elementi. Se il gruppo contiene esecutori diversi, ciascuno registra la propria parte su richiesta esplicita, senza nuovi comandi obbligatori.
- Per asset omogenei (es. set di icone o varianti cromatiche) usare una sola spec quando costituiscono un deliverable coerente. Mostrare sketch/contact sheet e review di gruppo; mantenere identificabili gli elementi.
- Per asset distinti già in review, l'utente può approvare insieme checkpoint e/o consegna finale, purché lo dichiari esplicitamente per ciascun candidato.
- Non richiedere un secondo OK se una risposta approva inequivocabilmente più gate già presentati e verificabili; non saltare gate non ancora presentati (es. sketch prima della build).
- In caso di feedback, distinguere bug, decisione mancante e cambio di design. Spiegare il prossimo passo senza imporre il rilancio manuale della stessa skill nella medesima sessione.
- Non creare nuovi stati, file di approvazione o registri. Salvare solo evidenze sintetiche nelle spec interessate.

### 5.3 Scope di implementazione

Prima di modificare il codice, identificare file/sistemi interessati e criteri da soddisfare. Sono ammesse modifiche minime di integrazione a file condivisi (es. registrazione di scena o input) quando direttamente necessarie per la spec, senza implementare requisiti altrui. Se occorre cambiare il contratto di un'altra spec, fermarsi e proporre change. Non introdurre dipendenze non approvate, feature speculative, refactor estetici non pertinenti o pulizie globali. Non lanciare skill successive in automatico. Non fare commit, push o pubblicazione senza richiesta.

### 5.4 Context budget e ripetibilità

- `status`: leggere principalmente i front matter, la vision globale e solo le note necessarie a spiegare un blocco; non scansionare asset binari e codice per ricostruire lo stato.
- `discover`: leggere vision, spec esistenti rilevanti e metadati per le relazioni; caricare dettagli delle aree solo quando discusse.
- `graybox/refine/asset`: target, contratti delle dipendenze, regole condivise pertinenti e file tecnici direttamente interessati.
- `change`: target e metadati dei dipendenti transitivi; leggere il corpo solo per stabilire l'impatto.
- `init`: guida utente e template; non leggere factory code o l'intero repository.

Le skill devono essere utilizzabili anche in sessioni nuove. Non introdurre session ID, file di memoria AI o piani duplicati. Non affermare che le skill impediscono tecnicamente ogni deviazione: sono istruzioni per un agente; i risultati richiedono review e gli strumenti deterministici garantiscono solo i controlli che implementano davvero.

---

## 6. Skill — g-spec-init

**Invocazione:** `$g-spec-init`  
**Scopo:** onboarding, inizializzazione documentale, raccolta della vision.  
**Non fa:** discovery dettagliata, scelta arbitraria del motore, scaffolding del gioco, installazione di librerie.

### 6.1 Comportamento obbligatorio

| ID | Requisito |
|---|---|
| INIT-01 | All'avvio mostra una guida sintetica in elenco puntato con tutte le sette skill e i due tool, scopo, quando servono e sintassi. |
| INIT-02 | Mostra l'ordine consigliato, indicando che status è trasversale e change è eventuale. |
| INIT-03 | Chiede una descrizione del gioco di circa 10–20 righe, salvo sia già fornita. Non impone una lunghezza esatta. |
| INIT-04 | Salva la vision senza alterarne il significato; eventuale sintesi aggiuntiva non sostituisce le parole dell'utente. |
| INIT-05 | Crea `specs/`, `.g-spec/vision.md` e le regole AGENTS essenziali, senza sovrascrivere dati esistenti. |
| INIT-06 | Verifica prerequisiti documentali e segnala eventuali installazioni incomplete; non richiede Blender/Pillow per inizializzare. |
| INIT-07 | Se il progetto è già inizializzato, mostra comunque la guida breve, conserva i file e suggerisce discover o status; non azzera lo stato. |
| INIT-08 | Al termine suggerisce `$g-spec-discover`. |

### 6.2 Onboarding di riferimento

Usare GUIDE come unica fonte per questa presentazione; non mantenere copie indipendenti del testo. La guida va restituita in lingua dell'utente; nomi e argomenti rimangono invariati.

- `$g-spec-init` — Avvia il progetto, spiega il framework e registra la vision del gioco. Usalo per primo.
- `$g-spec-discover` — Definisce il gioco attraverso domande guidate; crea, collega e fa approvare le spec. Usalo dopo init e per completare le decisioni differite.
- `$g-spec-graybox <spec>` — Realizza una singola spec a livello funzionale, senza spendere tempo sulla grafica finale; include test e approvazione. Senza target conduce la review globale quando pronta.
- `$g-spec-asset <spec>` — Produce un asset dalla sua spec approvata; include anteprime, verifica tecnica e approvazione visiva. Usalo dopo il graybox globale o su eccezione autorizzata.
- `$g-spec-refine <spec>` — Rifinisce una spec usando gli asset approvati e preservando il gameplay. Senza target conduce la review finale quando pronta.
- `$g-spec-status` — Mostra stato complessivo, tutte le spec, blocchi e prossime attività. Usalo in qualsiasi momento, senza parametri.
- `$g-spec-change <spec>` — Modifica una spec approvata, chiede conferma e invalida solo le fasi impattate. Usalo ogni volta che cambi una decisione.
- `asset-3d` — Utility Blender per renderizzare, ispezionare ed esportare modelli costruiti con script Python diretti. Si usa normalmente attraverso asset; uso diretto documentato in `tools/asset-3d/README.md`.
- `asset-2d` — Tool per generare e lavorare immagini, sprite e icone procedurali e per controllare i file. Si usa normalmente attraverso asset; uso diretto documentato in `tools/asset-2d/README.md`.

**Ordine:** init → discover → graybox delle spec → approvazione globale graybox → asset/refine secondo dipendenze → approvazione globale finale.

**Opzione gameplay sperimentale:** init → discover del core gameplay → graybox del core autorizzato → playtest → discover restante → graybox completo → asset/refine.

Status è disponibile in ogni fase; change e discovery di decisioni differite si usano quando necessario. Ricordare in una frase che il feedback può essere espresso in linguaggio naturale e che le spec sono generate in inglese con bullet brevi. Non presentare tutti i dettagli tecnici o tutte le regole del lifecycle nell'onboarding.

Mostrare anche un esempio minimo: `$g-spec-graybox gameplay/movement` implementa una sola spec già approvata; `$g-spec-status` mostra cosa manca. Concludere con una singola richiesta concreta: «Descrivi il gioco che vuoi realizzare in circa 10–20 righe. Non serve avere già tutte le risposte.»

### 6.3 Criteri di accettazione

Da un repository vuoto con skill installate, l'utente riceve la guida e può fornire la vision. I file risultanti rispettano i template e nessun codice di gioco è generato. Una seconda esecuzione non cancella o resetta nulla. Con AGENTS esistente, non viene perso testo. Senza Blender o librerie grafiche, init continua a funzionare.

---

## 7. Skill — g-spec-discover

**Invocazione:** `$g-spec-discover`  
**Scopo:** intervista adattiva, definizione testuale, dipendenze e approvazione.  
**Non fa:** implementazione del gioco, asset finali, test di runtime, planning duplicato.

### 7.1 Algoritmo operativo

1. Leggere vision e spec esistenti. Se manca vision, suggerire init senza improvvisarla.
2. Identificare le aree rilevanti e i rischi progettuali a partire dal gioco, non da una lista fissa. Presentare una mappa sintetica delle aree e dell'ordine suggerito.
3. Partire dai contratti fondanti (target, motore, game loop, regole, controlli). Proporre la scelta tra discovery completa e core gameplay prototype (§4.3.1); quindi dettagliare solo lo scope scelto, con le sue dipendenze. L'ordine si adatta al gioco e alle risposte.
4. Porre domande in piccoli gruppi coerenti, tipicamente 3–7, oppure una alla volta per una scelta che condiziona tutto il resto. Una risposta può aprire ulteriori domande. Non chiedere informazioni già fornite.
5. Quando utile, proporre alternative reali con vantaggi/svantaggi e un default esplicitamente consigliato, mai assunto come approvato. Accettare una risposta libera oltre alle opzioni.
6. Classificare le decisioni Required/Deferred/Delegated. Per un dubbio numerico, chiedere valore, intervallo o autorizzazione a proporre un valore di prova.
7. Creare o aggiornare la spec draft in inglese, con bullet brevi (§3.4.1), durante la discovery, non accumulare l'intero progetto nella chat. Salvare anche le domande aperte così che il lavoro sia riprendibile.
8. Derivare le dipendenze per fase, usando contratti di design per evitare blocchi artificiali. Controllare riferimenti e cicli; se emerge un ciclo, separare contratto e implementazione o chiedere una decisione progettuale.
9. Presentare un riepilogo della spec o gruppo omogeneo, incluse decisioni differite, scope, criteri di accettazione e dipendenze; chiedere approvazione esplicita.
10. Aggiornare `design: approved` solo dopo conferma. Non inventare nuovi contenuti mentre si cambia lo stato.
11. Se il core prototype è stato scelto e le sue spec sono approvate, registrare lo scope autorizzato, suggerire la prima spec ready e fermarsi per il playtest. Riprendere la discovery restante su richiesta. Quando tutte le aree previste sono state trattate, presentare perimetro, spec prodotte, aree escluse, dipendenze, decisioni differite e candidati iniziali di graybox. Chiedere approvazione globale della discovery. Registrarla nella vision.
12. Se richiamata dopo grayboxing per una decisione Deferred, lavorare solo sulla parte mancante. Se la risposta modifica un contratto già approvato, passare al flusso change invece di riscriverlo silenziosamente.

### 7.2 Catalogo di discovery (checklist, non questionario statico)

| Area | Domande possibili e decisioni da esplicitare |
|---|---|
| Vision / target | Genere, esperienza desiderata, pubblico, sessione tipo, piattaforme, orientamento, offline/online, cosa è fuori scope. |
| Game loop | Inizio e fine partita, obiettivo, azioni ripetute, feedback, ricompense, condizioni di successo/fallimento, retry. |
| Regole | Limiti, risorse, interazioni consentite/vietate, ordine degli eventi, eccezioni, gestione input invalidi, edge case. |
| Controlli | Dispositivi, mapping, sensibilità, combinazioni, input simultanei, feedback, remapping e accessibilità se previsti. |
| Entità | Tipo, dimensioni/unità, stati, componenti, hitbox/collider, spawn/despawn, azioni, interazioni, responsabilità funzionali. |
| Movimento e fisica | Assi, velocità, accelerazione, gravità, sterzata, collisioni, attrito, comportamento a ostacoli, unità e tolleranze. |
| Camera | Proiezione, angolo, distanza, follow, confini, zoom, occlusioni, transizioni, comportamento ai bordi e input. |
| World / livelli | Layout, scala, ostacoli, punti di spawn, percorsi validi, vincoli geometrici, livelli statici/procedurali, seed e riproducibilità. |
| Progressione | Difficoltà, livello iniziale, sblocchi, scoring, condizioni di avanzamento, bilanciamento, persistenza. |
| UI e navigazione | Elenco delle schermate, accessi e ritorni, flusso menu, HUD, pause, input UI, loading/empty/error, focus, risoluzioni e safe area. |
| Art direction | Stile 2D/3D, palette, silhouette, forma, riferimenti, densità visiva, materiali, luce, coerenza tra asset. |
| Asset 3D | Oggetto e componenti, misure, pivot, assi, geometria, materiali, parti mobili, gerarchia, collider, budget, export. |
| Asset 2D | Tipo, dimensioni, proporzioni, palette, trasparenza, margini, scale, formati, stati, sprite sheet e metadati. |
| Animazioni / FX | Stati, trigger, durata, looping, transizioni, priorità, intensità, feedback, opzioni di riduzione movimento. |
| Audio | Musica, suoni, trigger, volumi relativi, loop, mute, formati, origine e licenze. |
| Tecnica | Engine/versione, linguaggio, piattaforme, struttura, scene/componenti, unità, salvataggi, performance, test, dipendenze. |
| Release | Build target, compatibilità, criteri prestazionali, contenuti, localizzazione, licenze, store e privacy se pertinenti. |

La checklist non autorizza feature aggiuntive. Un gioco senza multiplayer non richiede domande su matchmaking. Una scelta esclusa viene segnata una volta e non viene reintrodotta a caso. Le aree non pertinenti non generano spec.

### 7.2.1 Contratto tecnico e art direction

Per ogni gioco con runtime, definire una spec tecnica canonica (es. `technical/architecture.md`):

- Engine, version, language and target platforms.
- Scene/component boundaries and project layout.
- Input conventions and communication between components.
- Separation of gameplay logic, presentation and assets.
- Units, coordinate system and import conventions.
- Native testing, launch and screenshot procedures.
- Performance constraints and build targets when relevant.

Usare bullet brevi e solo decisioni rilevanti. Riferire il contratto dalle spec consumatrici; non duplicare istruzioni, non imporre pattern architetturali o adapter engine-specific nel framework. Il contratto può essere design-only se non richiede scaffolding; il codice iniziale appartiene al graybox della spec appropriata.

Per progetti visivi, la spec `assets/art-direction.md` (o equivalente) svolge anche il ruolo di Visual Bible:

- Style and approved visual references.
- Palette, proportions and silhouette rules.
- Materials, geometry density and lighting conventions.
- UI readability and visual scale where relevant.
- Representative assets and approved preview paths.

Prima della produzione in serie, individuare un piccolo gruppo rappresentativo (normalmente 2–3 asset; uno basta per progetti minimi). Produrlo e approvarlo con `g-spec-asset`, dopo il gate graybox salvo eccezione autorizzata. Registrare i riferimenti approvati nella spec esistente, senza un documento Visual Bible separato. Gli asset successivi devono riferirsi a questi campioni; usare una dipendenza di refinement solo se necessaria a imporre l'ordine di produzione. Non creare cicli: i campioni dipendono dal design approvato dell'art direction, non da una milestone visuale che essi stessi devono produrre. I dettagli estetici possono rimanere deferred fino a refinement.

### 7.3 Esempio di intervista ramificata

Vision: «Il giocatore guida un muletto, carica pallet e completa livelli».

- Come si completa un livello? Caricare tutti i pallet, raggiungere una percentuale minima o altro?
- Le collisioni sono penalità, fallimento immediato, oppure non influiscono sul punteggio?
- Come si muove il muletto? Movimento fisico, arcade o griglia?

Se l'utente sceglie movimento fisico, chiedere sterzata, velocità, accelerazione e retromarcia. Se sceglie griglia, chiedere cella, direzioni, rotazioni e occupazione. Non continuare a fare domande sulla fisica non scelta. Se i pallet vanno sollevati, aprire le domande su aggancio, altezza, velocità, limiti, rilascio, collisioni e interferenze. Se è ammesso solo un piano di carico, non introdurre stacking.

La skill deve scomporre queste decisioni in spec implementabili, ad esempio entità muletto, movimento, sollevamento, aggancio e rilascio. Non stabilire a priori le risposte sopra: servono solo a dimostrare la strategia di discovery.

### 7.4 Definizione di discovery completa

La discovery è sufficientemente completa per iniziare quando ogni comportamento richiesto dalla vision ha almeno un proprietario documentale, ogni spec rilevante ha contratti e dipendenze coerenti, tutte le decisioni necessarie al graybox sono risolte, le altre sono esplicitamente differite o delegate, e l'utente ha approvato il perimetro. Non promettere di enumerare tutte le decisioni concepibili di un gioco; trattare le lacune emerse durante l'implementazione come nuove decisioni da risolvere prima di proseguire.

### 7.5 Criteri di accettazione

- DISC-01: da una vision breve produce domande pertinenti e non inventa un gioco completo.
- DISC-02: risposte divergenti generano domande differenti.
- DISC-03: crea spec modulari e relazioni reali, senza skill specify o plan.
- DISC-04: l'interruzione a metà discovery permette ripresa senza ri-chiedere risposte registrate.
- DISC-05: non approva un draft con decisioni Required aperte per il design/graybox.
- DISC-06: una decisione estetica differita non blocca un prototipo che non ne dipende.
- DISC-07: nessun file di runtime viene creato o modificato.

---

## 8. Skill — g-spec-status

**Unica invocazione:** `$g-spec-status`  
**Scopo:** panoramica complessiva, ripresa del lavoro e stato delle spec.  
**Vincolo:** esclusivamente read-only, nessun flag o sotto-comando, nessun tool dedicato.

### 8.1 Procedura

Leggere `.g-spec/vision.md` e i front matter delle spec sotto `specs/`. Rilevare file malformati, ID duplicati o non corrispondenti al percorso, stati incoerenti, riferimenti inesistenti, cicli e dipendenze non soddisfatte. Caricare il corpo solo per comprendere un blocco, una decisione aperta o lo stato della review. Non correggere niente: spiegare la correzione necessaria e suggerire la skill appropriata.

Calcolare le percentuali con denominatori espliciti:

- Design: numero di spec approvate / totale delle spec leggibili e valide.
- Graybox: numero di fasi `completed` / numero di fasi graybox applicabili.
- Refinement: numero di fasi `completed` / numero di fasi refinement applicabili (asset incluse).
- Le fasi `not_applicable` non fanno parte del denominatore. Se il denominatore è zero, mostrare `N/A`, non 100%.
- Gli stati `in_review`, `stale`, `pending`, `in_progress` non sono completati. Segnalare le spec invalide separatamente: non dichiarare il progetto completo quando non è possibile verificarne tutte le spec.

Queste sono percentuali per numero di spec, non stime di lavoro, tempo o effort. Non aggiungere pesi e punteggi soggettivi nell'MVP.

### 8.2 Output obbligatorio

1. Nome del progetto, milestone corrente e stato delle approvazioni globali.
2. Progressi design/graybox/refinement con numeratore e denominatore.
3. Tabella di **tutte** le spec raggruppate per area, ID, design, graybox, refinement e blocco principale/azione se pertinente.
4. Spec in review e decisioni che attendono l'utente.
5. Spec bloccate e motivo preciso (dipendenza e fase, decisione, gate o errore documentale).
6. Spec prontamente implementabili e prossima azione consigliata con comando concreto, senza eseguirlo. Se attivo il core prototype, limitare le raccomandazioni di graybox anticipato allo scope autorizzato. Segnalare drift noto o sospetto senza dichiarare una verifica del runtime non eseguita. Preferire sbloccare il game loop e i contratti fondanti; dichiarare eventuali alternative equivalenti.

Per progetti grandi, raggruppare il report e usare testo conciso senza omettere spec. Se non ci sono spec, mostrare 0 spec e suggerire discover. Se tutte le fasi sono completate ma l'approvazione globale non è registrata, indicare `ready for approval`, non `game complete`.

### 8.3 Esempio (dati illustrativi)

```text
Project: Forklift game | Current phase: Grayboxing
Discovery: approved | Graybox milestone: pending | Final: pending
Design: 4/4 (100%) | Graybox: 2/3 (67%) | Refinement: 0/2 (0%)

ID                         Design    Graybox      Refinement
technical/input-system     approved  completed    N/A
entities/forklift          approved  completed    pending
gameplay/vehicle-movement  approved  in_review    N/A
assets/forklift-model      approved  N/A          pending

Review needed: gameplay/vehicle-movement
Blocked refinement: global graybox approval not granted.
Next: $g-spec-graybox gameplay/vehicle-movement
```

### 8.4 Criteri di accettazione

Status non modifica file nemmeno in presenza di errore. Mostra dipendenze e stati coerenti in una fixture con fasi N/A, review, stale e gate non approvato. Rileva un ciclo e non suggerisce di eseguire un nodo bloccato. Non richiede factory, database o lettura del codice. Il comportamento non dipende dalla cronologia della chat.

---

## 9. Skill — g-spec-graybox

**Invocazione:** `$g-spec-graybox <spec>`; senza target solo stato/review globale come §4.3.  
**Scopo:** implementare una spec a livello funzionale, testarla e ottenerne l'approvazione.

### 9.1 Regole graybox

- Implementare requisiti funzionali, fisica, input, game loop, navigazione, salvataggi, IA di gioco o altre logiche solo se nello scope.
- Usare forme primitive, materiali semplici, testi e pulsanti standard. Nessuna grafica finale non autorizzata.
- I placeholder rispettano dimensioni, pivot, collider, ancoraggi, interfacce e ingombri previsti dal contratto. La loro sostituzione non deve obbligare a riscrivere il gameplay.
- Dare ai placeholder nomi/etichette riconoscibili e percorsi tracciabili nelle note della spec; non richiedere un sistema di tagging globale se il motore offre già convenzioni adeguate.
- Il codice deve essere comprensibile e mantenibile. Graybox significa presentazione provvisoria, non codice deliberatamente usa-e-getta o mancato rispetto dei vincoli architetturali.
- Rendere la spec provabile anche prima dell'integrazione globale, mediante una scena minima, test mirati o un percorso di verifica quando appropriato. Non generare un framework di test custom per ogni spec.

Per requisiti visivi, produrre screenshot reali del gioco in esecuzione quando il motore e l'ambiente lo consentono. Usare il percorso di test nativo concordato nella spec architetturale, non una nuova utility di g-spec. Mostrare solo viste utili ai criteri: gameplay, HUD, menu o viewport target. Conservare un percorso alla prova rilevante. Se non è possibile acquisire o ispezionare lo screenshot, dichiarare il limite e richiedere prova manuale all'utente; non generare una mockup fingendo che sia una schermata del gioco.

### 9.2 Procedura

1. Risolvere target e verificare readiness (§4.2). Se bloccato, nessuna implementazione; mostrare motivo e prossimo passo.
2. Leggere i requisiti graybox, condivisi e le dipendenze pertinenti. Verificare eventuale riapertura, drift e parametri tunable (§3.5.1, §4.5). Identificare eventuali ambiguità; se una scelta significativa manca, chiedere prima di scrivere il comportamento.
3. Presentare un breve scope (risultato, esclusioni, verifiche e file/sistemi interessati); non creare un piano persistente separato.
4. Segnare `graybox: in_progress`, implementare solo lo scope, preservare le modifiche esistenti e usare placeholder dove appropriato.
5. Eseguire i test pertinenti e una smoke test del progetto se il motore è disponibile. Verificare i criteri di accettazione con evidenze reali. Non sostituire i test con una descrizione di test teorici.
6. Se emergono errori nello scope, correggere e rieseguire. Se dipendono da altri contratti o prerequisiti non autorizzati, riportare il blocco e mantenere lo stato appropriato.
7. Registrare implementazione, test, limitazioni e istruzioni manuali. Quando il risultato è pronto, passare a `in_review` e chiedere approvazione.
8. Alla conferma esplicita (anche collettiva nei limiti del §5.2.1) e con tutti i criteri soddisfatti, segnare `completed`. Se l'utente rifiuta per un difetto rispetto alla spec, correggere nello scope; se vuole cambiare il design, indirizzare a change. Se richiede tuning entro i limiti approvati, applicare §3.5.1.

### 9.3 Esempio di review

```text
Spec: gameplay/vehicle-movement
State: in_review
Implemented: acceleration, forward/reverse, steering (as specified).
Checks: [actual test commands and results]
Manual review:
1. Open the vehicle test scene.
2. Drive forward, reverse and turn.
3. Verify the behavior against G-AC1..G-AC3.
Not included: final mesh, wheel animations, audio.
Approve this graybox implementation?
```

### 9.4 Criteri di accettazione

Una spec approvata e ready può essere implementata senza completare l'intero gioco. Una spec bloccata non genera modifiche di runtime. Una review rifiutata non viene marcata completed. Le fasi non applicabili vengono rispettate. Il comando senza target non implementa una spec arbitraria. Una milestone non può essere approvata se una fase graybox obbligatoria manca.

---

## 10. Skill — g-spec-asset

**Invocazione:** `$g-spec-asset <spec>`  
**Scopo:** produrre un asset conforme a una spec, con strumenti e review visiva.  
**Fase:** esegue il refinement delle spec con `refinement_executor: asset`.

### 10.1 Confini

Una spec asset descrive l'artefatto sorgente e/o esportato da produrre, non il gameplay che lo usa. L'asset può essere un modello, una texture, un'icona, uno sprite, un set coerente di immagini, un'animazione o audio. Solo le operazioni 3D/2D previste nelle factory sono tool obbligatori dell'MVP. Audio, rigging complesso, modelli organici e arte complessa possono richiedere strumenti esterni o lavoro umano; non simulare supporto inesistente.

L'integrazione nel gioco appartiene alla spec consumatrice tramite refine, salvo la sola collocazione/importazione dell'artefatto prevista esplicitamente dalla spec asset. Non riscrivere entità, scene o gameplay per adattarli a un asset non conforme. Le dimensioni e interfacce funzionali appartengono alle spec di entità e vengono rispettate, non rinegoziate in silenzio.

### 10.2 Procedura guidata

1. Controllare design, executor, dipendenze, gate globale, decisioni aperte e riferimenti visuali approvati (§7.2.1). Se un asset serve prima della milestone (ad esempio per validare una scala), ottenere un'eccezione esplicita oppure usare un placeholder graybox. Prima di iniziare, leggere soltanto la spec asset, i contratti dipendenti, l'art direction e i riferimenti approvati.
2. Condurre una breve discovery mirata: uso e punto di vista, silhouette, proporzioni, unità e ingombri, palette e finiture, parti mobili e corsa, pivot, attacchi, separazione delle parti, orientamento, formato e destinazione. Per 2D chiedere anche risoluzione, alpha, margini, varianti e leggibilità. Non ripetere risposte già presenti. Riassumere le decisioni e le deleghe nel brief operativo, che coincide con la spec o con una sezione della stessa; aggiornare i requisiti approvati tramite change, mai implicitamente.
3. Selezionare una pipeline reale: script Blender Python, script Python/Pillow o SVG, elaborazione di un sorgente esistente, oppure generatore esterno autorizzato e disponibile. Non richiedere API o add-on di default. Indicare eventuali limiti o costi prima di procedere.
4. Prima della prima build di un nuovo asset visivo, impostare `in_progress` e produrre uno sketch rapido e visibile (ad esempio SVG annotato, silhouette, mockup 2D o disegno disponibile). Mostrare la vista più utile e una seconda soltanto se necessaria. Evidenziare proporzioni, parti e scelte visive; distinguere uno sketch da un render effettivo. Mostrare e chiedere approvazione esplicita. Se rifiutato, aggiornare la proposta e ripetere; non avviare la modellazione prima dell'approvazione. Per revisioni di asset esistenti, riusare il checkpoint e lo sketch approvati; se cambia la direzione visiva, sottoporre un nuovo sketch. Per asset non visivi o mere conversioni tecniche, documentare N/A e usare il brief approvato. Se non si può mostrare un'immagine, fornire il percorso apribile e attendere la review manuale.
5. Impostare o ripristinare `refinement: in_progress` all’avvio della build. Scrivere uno script di authoring specifico dell'asset, leggibile e ripetibile, usando direttamente `bpy`, Pillow o SVG; non usare un interprete di ricette. Conservare il sorgente, gli input e le istruzioni di esecuzione. Eseguire in una nuova directory candidata. Per un asset importato conservare il sorgente e la provenienza; non inventare un generatore riproducibile.
6. Generare anteprime dall'artefatto reale tramite le utility, misurare gli attributi previsti nella spec e confrontarli con i criteri di accettazione. Mostrare render/preview, differenze rispetto allo sketch o al checkpoint precedente, report e limiti. Se non si è potuto vedere l'immagine, non dichiarare di averla esaminata. Correggere violazioni tecniche prima della richiesta di approvazione.
7. Impostare `in_review` e chiedere se accettare il candidato come checkpoint, rifiutarlo o richiedere modifiche. Un OK accetta il candidato come checkpoint, non implica automaticamente consegna finale. Un NO lascia invariato il checkpoint precedente; se non esiste ancora, ripartire dallo sketch/brief approvato e dal feedback. Un'ulteriore richiesta durante una review deve chiarire se conservare le modifiche ancora pendenti. È possibile accettare un checkpoint e chiedere un'ulteriore modifica nella stessa risposta.
8. Per ogni iterazione, ripartire dall'ultimo checkpoint accettato (per 3D riaprire il `.blend` approvato; per 2D riusare il sorgente/stato approvato), creare un candidato separato, aggiornare gli script, ripetere i controlli e mostrare viste confrontabili. Non sovrascrivere il checkpoint, non prendere un candidato rifiutato come base senza esplicita autorizzazione. Se il feedback cambia requisiti approvati, applicare change e le relative invalidazioni; se corregge un errore, mantenere la spec e ritornare a `in_progress`.
9. Solo quando l'utente autorizza esplicitamente la consegna finale, esportare dallo stesso checkpoint accettato, riaprire/verificare sorgente ed export e promuovere gli output alle destinazioni della spec. Se il file finale presenta differenze rilevanti, non segnare completed: correggere e sottoporre nuovamente alla review. Registrare sorgenti, provenienza, versione e controlli, quindi segnare `completed`. Una risposta può accettare il candidato e autorizzare la consegna contemporaneamente, purché esplicita.
10. Suggerire le spec consumatrici ora implementabili; non eseguirle automaticamente.

### 10.2.1 Checkpoint e ripresa tra sessioni

Usare una directory di lavoro per asset, sotto un percorso persistente nel progetto scelto dalla spec (ad esempio `.g-spec/assets-work/<spec-id>/`), separata dagli asset runtime. Non affidarsi alla cronologia della chat o a directory temporanee che spariscono a fine sessione. Nella sezione Implementation and review della spec registrare il percorso dello sketch approvato, del checkpoint accettato, del candidato pendente, dei relativi script, delle preview e dei report; registrare il feedback e l'autorizzazione alla consegna. Non creare un secondo registry globale o nuovi stati del lifecycle. Impostare `in_progress` all’avvio della preparazione dello sketch, poi `in_review` quando lo sketch è pronto per l’approvazione (senza avviare la build); dopo l’approvazione passare a `in_progress`. Lo stato `in_review` può rappresentare anche review di sketch o checkpoint: specificare quale review è pendente nel testo della spec. Per una nuova modifica a un asset già consegnato, preservare la versione runtime precedente finché il nuovo asset è approvato. Non fare commit automatici né cancellare versioni approvate senza consenso. I candidati rifiutati possono essere conservati per confronto o rimossi solo se autorizzato. Al resume, verificare l'esistenza dei file indicati e chiedere all'utente quale stato recuperare se non è determinabile.

### 10.2.2 Conservazione leggera degli asset

- Conservare sketch approvato, sorgente definitivo, script e input necessari a riprodurlo, export runtime, report essenziali e checkpoint accettato corrente.
- Conservare il candidato in review finché la decisione è pendente.
- Mantenere preview intermedie e candidati rifiutati solo finché utili o richiesti; proporre una pulizia al termine della consegna.
- Chiedere una sola autorizzazione per una politica di pulizia esplicita oppure per un gruppo di file identificato. Non cancellare senza consenso.
- Non eliminare file da cui dipendono gli script di revisione o il checkpoint corrente. Se una catena di revisioni richiede i sorgenti precedenti, conservarli o consolidarla e verificarne la riproducibilità prima della pulizia.
- Non cancellare la versione runtime precedente durante una revisione pendente.
- Suggerire di escludere cache, preview rigenerabili e candidati temporanei dal versionamento; non ignorare automaticamente sorgenti approvati, script o evidenze indispensabili per riprendere il lavoro. Modificare `.gitignore` soltanto con autorizzazione.
- Non introdurre Git LFS obbligatorio, storage remoto, garbage collector o registry. Documentare una politica semplice nel progetto solo se necessaria.
- Rimuovere dalle note i riferimenti a output temporanei eliminati e preservare le evidenze sintetiche.

Le review collettive (§5.2.1) sono raccomandate per asset omogenei; mostrare contact sheet e controlli per elemento invece di moltiplicare le approvazioni.

### 10.3 Informazioni obbligatorie nella spec asset

Per gli asset 3D: finalità, parti, riferimenti visivi, dimensioni/unità, assi e orientamento, pivot/origine, scala, gerarchia e parti mobili se applicabili, materiali/palette, geometria o stile, budget misurabili, collisioni se di competenza, formato sorgente/export, destinazione e viste di review.

Per gli asset 2D: finalità, dimensioni in pixel, proporzioni, palette, sfondo/alpha, margini e safe area, formato, stati/varianti, layout sprite sheet se applicabile, eventuale compressione e destinazione. Definire cosa è una scelta dell'utente e cosa è una scelta artistica delegata.

Per qualsiasi asset importato: origine, autore/fornitore se noto, licenza e condizioni d'uso rilevanti per il gioco. Un URL o un nome non prova il diritto d'uso. Non scaricare o acquistare asset di terzi senza autorizzazione.

### 10.4 Criteri di accettazione

Asset spec completata soltanto dopo output reali, controlli tecnici e approvazione esplicita. Un tool mancante non viene sostituito con una descrizione inventata del file. Una nuova versione non distrugge quella approvata. Gli script di authoring, gli input e i checkpoint approvati rimangono disponibili per rigenerazione o revisione; sketch approvato e consegna finale sono gate distinti. Una spec asset completa non implica che l'asset sia già integrato e validato nel gioco.

---

## 11. Skill — g-spec-refine

**Invocazione:** `$g-spec-refine <spec>`; senza target review globale finale quando pronta.  
**Scopo:** sostituire la presentazione provvisoria e completare i requisiti finali della singola spec.

### 11.1 Procedura

1. Verificare readiness, `refinement_executor: refine`, graybox propria approvata/N/A e approvazione graybox globale o eccezione esplicita.
2. Leggere requisiti finali, contratti graybox, art direction e dipendenze. Se mancano asset definitivi, indicare il relativo `$g-spec-asset <spec>`, senza generarli implicitamente. Se manca una decisione estetica differita, chiederla e registrare l'approvazione prima di implementare.
3. Identificare cosa cambia (presentazione, animazione, feedback, ottimizzazione o requisiti finali esplicitamente approvati) e cosa deve rimanere invariato (regole, fisica, controlli, interfacce, comportamento validato).
4. Segnare `refinement: in_progress`. Integrare gli asset approvati, completare layout, materiali, luci, effetti, audio, animazioni o altri elementi pertinenti.
5. Eseguire i criteri finali e i test graybox necessari per rilevare regressioni. Per funzionalità visive, generare screenshot reali nel motore quando possibile, verificando le risoluzioni e la camera previste; altrimenti chiedere verifica manuale (§9.1). Controllare la coerenza con gli asset campione approvati. Verificare import, pivot, collisioni, scale, compatibilità con risoluzioni e performance se previsti. Non modificare la fisica per nascondere un problema grafico.
6. Se la rifinitura richiede cambiare una meccanica approvata, fermarsi e richiedere change; non considerarla una semplice ottimizzazione.
7. Registrare risultati e istruzioni per la prova in bullet inglesi. Passare a `in_review`, chiedere approvazione (anche collettiva ai sensi del §5.2.1) e segnare `completed` solo a criteri soddisfatti. Gestire bug, tuning e drift secondo §3.5.1 e §4.5.

### 11.2 Review finale globale

`$g-spec-refine` senza target controlla la readiness del gioco intero. Quando pronta, esegue le verifiche di integrazione e build previste, segnala asset mancanti, regressioni, placeholder residui e criteri non verificati. Fornisce una checklist manuale di prova del gioco completo e chiede approvazione. Registra `final_approval: approved` solo dopo successo e conferma umana. Non pubblica o carica il gioco su store.

### 11.3 Criteri di accettazione

Refine può sostituire un placeholder con il modello approvato senza cambiare collider o controlli (se richiesto dalla spec). Una spec asset viene indirizzata alla skill asset. Se il gate non è approvato, il comando si ferma salvo eccezione registrata. Un test di regressione fallito impedisce completion. Il risultato finale è verificabile e non soltanto dichiarato.

---

## 12. Skill — g-spec-change

**Invocazione:** `$g-spec-change <spec>`  
**Scopo:** manutenzione controllata delle specifiche e gestione dell'impatto.  
**Non fa:** modifica del codice di gioco o rigenerazione di asset automaticamente.

### 12.1 Procedura

1. Risolvere la spec e leggere contratto, stati e dipendenze. Chiedere cosa vuole cambiare se non è già chiaro.
2. Distinguere bug rispetto a spec (da correggere nella skill esecutrice) da cambiamento di design. Se è un bug non alterare i requisiti per far passare il codice; indirizzare alla riapertura tramite la skill esecutrice (§4.5). Se si tratta di tuning entro un intervallo già approvato, usare la skill esecutrice (§3.5.1), non una modifica di design.
3. Formulare il delta proposto: requisiti vecchi/nuovi, criteri aggiornati, fase interessata, eventuali dipendenze cambiate. Individuare i consumatori diretti e transitivi del contratto coinvolto.
4. Presentare un report d'impatto: spec/fasi invalidate, milestone coinvolte, motivi e lavoro da rieseguire. Indicare cosa non cambia.
5. Chiedere conferma esplicita prima di applicare il nuovo contratto. Se non approvato, lasciare il contratto vigente e le implementazioni immutate.
6. Dopo approvazione, applicare le modifiche documentali, aggiornare i riferimenti, rendere stale solo le fasi precedentemente avviate/completate e realmente impattate; le fasi mai iniziate restano pending. Non rimuovere vecchie evidenze senza sostituirle con nota di invalidazione.
7. Aggiornare milestone secondo §4.4. Controllare che nuove dipendenze non introducano cicli o riferimenti inesistenti.
8. Suggerire il prossimo comando esecutivo appropriato. Non eseguirlo automaticamente.

La skill può gestire una nuova spec o una variazione di scope mediante la discovery: proporre l'aggiunta e ottenere approvazione prima di cambiare l'insieme dei requisiti. Rimozioni/rename richiedono controllo dei riferimenti e nessuna cancellazione automatica di codice o asset.

### 12.2 Esempi di impatto

| Modifica | Risultato atteso |
|---|---|
| Colore del muletto | Stale refinement del modello e integrazione visiva se necessario; graybox rimane approvata. |
| Larghezza del muletto | Rivalutare collider, movimento, corridoi, livelli, modello; invalidare solo i contratti/fasi coinvolti e il gate graybox. |
| Velocità massima | Stale movimento graybox; valutare punteggio a tempo, bilanciamento e refinement dipendenti, senza invalidare texture indipendenti. |
| Aggiunta di una schermata | Discovery aggiornata per la nuova spec e navigazione; mantenere il lavoro non correlato. |
| Errore di implementazione del salvataggio | Non cambiare la spec; suggerire riparazione e nuova review della fase interessata. |

### 12.3 Criteri di accettazione

Change non muta contratti senza approvazione. Non modifica runtime. Una variazione solo estetica non azzera la milestone graybox. Un cambiamento fisico invalida i dipendenti pertinenti. Un rename non lascia riferimenti orfani. Una proposta rifiutata conserva le specifiche approvate.

---

## 13. Asset tool — contratti condivisi

### 13.1 Obiettivo tecnico

Le due Asset Factory sono ora raccolte di utility locali, non generatori con un linguaggio proprietario. Codex scrive gli script di authoring specifici dell'asset usando direttamente le API esistenti. Il valore di g-spec consiste nel workflow collaborativo e nella standardizzazione di rendering, ispezione, esportazione e verifica. Non reimplementare le API di Blender o Pillow, non imporre un catalogo di primitive, non introdurre un interprete JSON, un editor, un server o una CLI globale.

Gli script sorgente del singolo asset derivano dalla spec e dallo sketch approvato. Non costituiscono una seconda fonte di verità progettuale. Le utility non leggono né modificano gli stati delle spec, non decidono lo stile e non chiedono approvazioni: queste responsabilità restano a `g-spec-asset`. Le utility non dipendono da un motore di gioco.

### 13.2 Convenzioni comuni

- Ogni utility ha CLI minimale con `--help`, input/output espliciti, errori comprensibili ed exit code non zero in caso di fallimento; usare Python e `argparse`. I README mostrano comandi eseguibili Windows e POSIX anche nel layout installato `.g-spec/framework/tools/`.
- Gli script di authoring sono eseguiti direttamente dal runtime appropriato, non interpretati o eseguiti arbitrariamente da una utility generica. Documentare argomenti, input, versione runtime e comando esatto per rigenerare. Conservare script, dipendenze locali, file sorgente e seed quando usato. Non garantire identità byte per byte se runtime, compressione o rendering includono metadati variabili.
- Lavorare su candidati separati; rifiutare overwrite impliciti, path traversal e scritture attraverso symlink fuori dalla destinazione autorizzata. Non modificare sorgenti durante preview/inspect/export. Le utility non eseguono shell o codice ricevuto come dato e non effettuano rete. Gli script Python di authoring sono codice eseguibile con i permessi del processo: non sono una sandbox. Codex deve ispezionarli prima dell'esecuzione, non eseguire script di provenienza ignota, rispettare permessi e scope del progetto, evitare rete e scritture estranee. Non promettere isolamento che il framework non implementa.
- Imporre limiti ragionevoli e documentati a dimensioni delle immagini, risoluzione di render e input delle utility. Le soglie artistiche sono stabilite nella spec, non dal tool. Gestire dipendenze mancanti con errore esplicito, non con output fittizio; non installare runtime o contattare servizi senza autorizzazione.
- Le utility di ispezione producono report JSON leggibili, con versione runtime, input, metriche misurate, eventuali controlli richiesti, warning e risultati. I JSON sono report o metadati (es. frame atlas), non ricette di authoring. La skill verifica criteri non automatizzati, non interpreta una metrica mancante come pass. Una misura tecnica non equivale ad approvazione estetica.
- Usare path con spazi, argomenti espliciti, output di staging e verifica di esistenza/leggibilità prima di promuovere i file. Eventuali soglie vincolanti fallite impediscono di completare la spec. Le utility non devono creare un database o un registry degli asset.

Esempio report comune (i campi specifici di metriche variano):

```json
{
  "schema_version": 1,
  "tool": "asset-3d/inspect",
  "runtime_version": "<actual version>",
  "input": "candidate.blend",
  "metrics": {},
  "checks": [{"id": "bounds", "status": "pass", "detail": "measured result"}],
  "warnings": []
}
```

### 13.3 Livelli di supporto

L'MVP deve dimostrare la produzione offline di un asset geometrico 3D a parti separate, un'icona 2D e uno sprite sheet tramite script di esempio e utility reali. Non deve implementare sculpt, rigging, animazione, text-to-image o un sistema di modellazione universale: l'accesso diretto alle API consente pipeline più elaborate se il progetto e l'ambiente lo permettono. Se la qualità artistica o il formato richiesto non sono raggiungibili, segnalare il limite, proporre un sorgente manuale o uno strumento esterno autorizzato. Non promettere capacità non verificate.

---

## 14. Tool — asset-3d

### 14.1 Stack e authoring diretto

Usare Blender in background e la sua API Python (`bpy`). Target MVP proposto: Blender 4.5 LTS; dichiarare le versioni realmente testate. Non richiedere add-on, server Blender o GUI. Individuare il binario nel PATH, nelle installazioni locali note o tramite percorso fornito dall'utente. Non scaricare Blender automaticamente. Gli script si eseguono nel Python di Blender e ricevono gli argomenti dopo `--`; usare `--factory-startup` per evitare configurazioni personali salvo dipendenza approvata, e `--python-exit-code 1` prima di `--python`.

Esempi di comandi (sostituire i percorsi con quelli reali, usare path assoluti se necessario):

```sh
blender -b --factory-startup --python-exit-code 1 --python build_model.py -- candidate/model.blend
blender -b --factory-startup accepted/model.blend --python-exit-code 1 --python revise_model.py -- candidate2/model.blend
blender -b --factory-startup candidate/model.blend --python-exit-code 1 --python tools/asset-3d/render.py -- --out-dir candidate/views
blender -b --factory-startup candidate/model.blend --python-exit-code 1 --python tools/asset-3d/inspect.py -- --report candidate/inspection.json
blender -b --factory-startup accepted/model.blend --python-exit-code 1 --python tools/asset-3d/export.py -- --output delivery/model.glb
```

In PowerShell usare `&` con percorso eseguibile quotato. `build_model.py` e `revise_model.py` sono script specifici dell'asset, non file generici obbligatori del framework. Codex può usare mesh, curve, booleane, modificatori, gerarchie, materiali, UV, rig o qualsiasi API necessaria al brief; non implementare wrapper di queste funzioni. La fixture di esempio può essere un semplice crate con parti distinte e un pivot controllabile; deve essere realmente eseguibile.

### 14.2 Utility obbligatorie

| ID | Utility | Requisiti |
|---|---|---|
| 3D-01 | `render.py` | Aprire la scena candidata già caricata, inquadrare la geometria effettiva, impostare camera e luce temporanee, produrre almeno vista prospettica/isometrica e viste ortografiche frontale/laterale/superiore selezionabili. Supportare risoluzione e scelta delle viste; usare framing comparabile tra revisioni. Non salvare modifiche nel sorgente. |
| 3D-02 | `inspect.py` | Restituire report con AABB visuale in metri, dimensioni, numero di triangoli della mesh valutata dopo triangolazione, oggetti, nomi, gerarchie, pivot, trasformazioni, materiali, eventuali marker. Distinguere geometria visuale, collision proxy e preview. Misurare dati effettivi; segnalare attributi non ispezionabili. |
| 3D-03 | `export.py` | Esportare dal checkpoint approvato GLB/glTF secondo formato richiesto, selezionando soltanto oggetti di asset e gerarchie/marker pertinenti. Escludere camere, luci e geometrie di preview; esportare collision proxy separatamente se richiesto. Verificare esito dell'exporter, esistenza e leggibilità. |
| 3D-04 | Import check | Riaprire il `.blend` finale e importare indipendentemente il GLB in scena pulita; confrontare attributi richiesti, inclusi bounds, orientamento, materiali, gerarchie e pivot/marker quando applicabili, con tolleranze della spec. Può essere implementato in `inspect.py` o `export.py`, senza nuovo tool. |
| 3D-05 | Error handling | Runtime mancante, file invalido, scena priva di geometria visuale, output non autorizzato o export fallito devono produrre errore utile. Non dichiarare successo se il file non è stato creato. |

Documentare il contratto di selezione degli oggetti: usare collezioni esplicite `ASSET`, `COLLISION` e `PREVIEW` nella fixture e come convenzione raccomandata per nuovi modelli; rendere selezionabile la collezione visuale. Non esportare oggetti non identificati silenziosamente. Preservare parent e marker necessari, anche se non sono mesh; contare soltanto la geometria del ruolo corretto. Per file esistenti non conformi alla convenzione, concordare la selezione senza alterare il sorgente.

### 14.3 Coordinate, scala e sorgenti

Usare le unità della spec; baseline Blender in metri, Z-up, X larghezza, Y profondità e Z altezza. Documentare forward, scala, assi e pivot richiesti dal progetto. L'exporter Blender gestisce la conversione glTF: evitare una seconda conversione manuale. Conservare posa, dimensioni, gerarchie e origine coerenti con il brief. Non applicare trasformazioni indiscriminatamente se distruggono pivot o comportamento delle parti mobili. Verificare le trasformazioni nel sistema di coordinate corretto dopo reimport.

Lo script di authoring deve essere leggibile e mantenere i parametri significativi vicino all'inizio o in funzioni chiare. Quando una revisione parte da un `.blend` approvato, conservare anche lo script di revisione e le dipendenze necessarie per riprodurla; non richiedere una riscrittura monolitica di tutto il modello. Conservare il sorgente editabile, i materiali e le texture: pack nel `.blend` ove appropriato o consegnare dipendenze portabili. La spec decide collisioni, pivot, budget e formati, non la utility.

### 14.4 Esempio di workflow 3D

Per un modello low-poly di cassa, il brief definisce dimensioni, parti, colore, punto di origine e uso. Codex produce uno sketch SVG annotato, attende il go-ahead, poi crea uno script `build_model.py` che costruisce la mesh tramite `bpy` e salva un candidato `.blend`. Le utility producono render e report. L'utente accetta il candidato oppure richiede una correzione; un successivo script `revise_model.py` parte dal checkpoint accettato e salva un altro candidato. Dopo autorizzazione finale, consegnare il `.blend` accettato e il GLB esportato dallo stesso stato, verificando entrambi.

```text
<asset-work-dir>/
├── sketch-v1.svg
├── v001/
│   ├── build_model.py
│   ├── model.blend
│   ├── views/
│   └── inspection.json
└── v002/
    ├── revise_model.py
    ├── model.blend
    ├── views/
    └── inspection.json
```

Il percorso accettato e quello pendente sono registrati nella spec, non in un nuovo registry. La struttura è esemplificativa: usare directory versionate per preservare checkpoint e sorgenti. I file consegnati seguono le destinazioni approvate dal progetto.

### 14.5 Review e consegna

Mostrare render effettivi con framing leggibile e confrontabile. Se necessario aggiungere un close-up. Un'anteprima non è una prova di import nel motore. Dopo l'approvazione finale, esportare gli oggetti approvati, escludendo elementi di preview e mantenendo gerarchie/marker, e riesaminare i file risultanti. Non affermare che il modello funziona in Godot o Unity se non è stato verificato anche nel motore. Se tale verifica è richiesta e il motore è disponibile, eseguirla; altrimenti indicare il blocco e demandare l'integrazione alla spec consumatrice secondo il contratto. Nessun modello deve essere segnato conforme se un criterio obbligatorio non è stato verificato.

---

## 15. Tool — asset-2d

### 15.1 Stack e authoring diretto

Usare Python 3.11+ e Pillow per raster; dichiarare la versione compatibile testata in `requirements.txt`. Usare SVG scritto direttamente da Codex o generato con libreria standard per asset vettoriali semplici. Non implementare un editor, un DSL di layer o un interprete di ricette. Codex può creare uno script specifico con Pillow, disegnare forme, comporre immagini, generare texture procedurali, creare sprite sheet o manipolare sorgenti esistenti. La produzione artistica complessa non è una capacità garantita. Fornire setup venv per Windows e POSIX.

### 15.2 Interfaccia CLI

```sh
python build_icon.py --output candidate/icon.png
python tools/asset-2d/preview.py --input candidate/icon.png --out-dir candidate/views
python tools/asset-2d/inspect.py --input candidate/icon.png --report candidate/inspection.json
python tools/asset-2d/export.py --input accepted/icon.png --output delivery/icon.png
```

`build_icon.py` è uno script di authoring esemplificativo. Documentare i comandi e i percorsi del layout installato; non imporre argomenti universali a tutti gli script di asset. Per SVG, il sorgente può essere direttamente il file vettoriale. Se una rasterizzazione è necessaria, usare un renderer realmente disponibile e autorizzato; non dichiarare che Pillow supporta nativamente SVG. Se manca un renderer, mostrare il SVG in un visualizzatore compatibile e dichiarare il limite dei controlli raster.

### 15.3 Utility obbligatorie

| ID | Utility | Requisiti |
|---|---|---|
| 2D-01 | `preview.py` | Generare anteprima raster leggibile, su checkerboard per alpha e sfondi chiaro/scuro quando pertinente; permettere scala di presentazione senza modificare il sorgente. Per sprite sheet, contact sheet con etichette separate dall'export. Per SVG produrre una preview se renderer disponibile o indicare il sorgente da visualizzare. |
| 2D-02 | `inspect.py` | Aprire e verificare file raster, rilevare formato, dimensioni, mode, canale alpha, trasparenza effettiva, bounds dei pixel visibili e numero frame quando applicabile. Per SVG semplice verificare XML, root, width/height/viewBox se presenti e segnalare risorse esterne; non eseguire script o caricare riferimenti remoti. Non equiparare verifica XML a verifica visiva. |
| 2D-03 | `export.py` | Copiare/esportare lo stato accettato in PNG/SVG secondo richiesta, supportare conversioni raster compatibili con Pillow e opzioni esplicite di resize/pad/crop se utili al formato finale. Non alterare proporzioni o alpha in silenzio, non convertire raster in vettoriale fingendo una vettorizzazione. Verificare il file risultante e non modificare l'input. |
| 2D-04 | Error handling | Input non valido, formato incompatibile, dimensioni non finite o eccessive, risorse non consentite e output fuori scope producono errori chiari. |

Non introdurre una pipeline di elaborazione generica a step: gli script specifici usano direttamente Pillow. Le utility devono concentrarsi sulle operazioni trasversali e sulla review, non duplicare ogni API di disegno o manipolazione.

### 15.4 Esempi di authoring e sprite sheet

Fornire una fixture Python che disegni una semplice icona con Pillow, una fixture SVG geometrica e uno script di esempio che assembli frame raster locali in uno sprite sheet. Gli esempi sono eseguibili offline e non diventano vincoli per altri asset. Lo sprite sheet deve rispettare dimensioni celle, ordine, padding, alpha e capacità dichiarati nello script/brief; non ridimensionare frame in silenzio. Produrre PNG e `frames.json` con coordinate pixel, dimensioni e ID dei frame per la fixture, verificando coerenza e ordine. Il JSON è metadato di output, non input di un interprete. Per eventuali crop/resize/pad usare gli strumenti esistenti o uno script diretto con parametri espliciti e conservare l'input originale.

### 15.5 Sketch, checkpoint e consegna 2D

Seguire lo stesso workflow della skill asset: sketch/mockup visivo approvato prima della prima build, preview reale, candidato separato, checkpoint accettato, revisione comparabile e autorizzazione finale distinta. Per asset vettoriali preservare il SVG originale; per raster procedurali preservare script e sorgenti; per immagini esterne preservare l'originale e il processo di editing. Se l'export cambia pixel, alpha o proporzioni in modo rilevante rispetto al checkpoint, sottoporlo nuovamente alla review. Controllare il formato e le dimensioni effettive prima della consegna.

### 15.6 Asset artistici non procedurali

Se l'utente vuole un'illustrazione complessa, la skill prepara brief e requisiti, ma non attribuisce alle utility una capacità generativa che non hanno. Se disponibile uno strumento esterno autorizzato, può produrre il sorgente e usare Pillow/SVG o le utility per lavorazione e controllo. Se non disponibile, chiedere un sorgente o proporre una pipeline manuale. Registrare provenienza, riferimenti, licenze e approvazioni. Non richiedere API key per l'MVP offline.

---

## 16. Workflow end-to-end di esempio

Esempio illustrativo: gioco 3D di un muletto che carica pallet su un camion. Nessuna decisione qui è un default imposto ai progetti reali.

### 16.1 Vision e discovery

`$g-spec-init` → mostra guida, salva vision, crea struttura minima.

`$g-spec-discover` → conduce intervista e produce un insieme come:

```text
specs/
├── core/game-loop.md
├── core/game-rules.md
├── technical/architecture.md
├── technical/input-system.md
├── entities/forklift.md
├── entities/pallet.md
├── gameplay/vehicle-movement.md
├── gameplay/fork-lifting.md
├── gameplay/pallet-pickup.md
├── gameplay/pallet-placement.md
├── gameplay/scoring.md
├── world/warehouse.md
├── world/level-generation.md
├── ui/navigation.md
├── ui/main-menu.md
├── ui/hud.md
├── ui/results.md
├── assets/art-direction.md
├── assets/forklift-model.md
└── assets/pallet-model.md
```

Approvazioni di design e discovery. Esempio di grafo parziale (la freccia significa che il nodo a destra dipende da quello a sinistra):

```text
technical/architecture:graybox -> technical/input-system:graybox
technical/architecture:graybox -> entities/forklift:graybox
entities/forklift:graybox + technical/input-system:graybox
    -> gameplay/vehicle-movement:graybox
entities/forklift:design + assets/art-direction:design
    -> assets/forklift-model:refinement
assets/forklift-model:refinement + entities/forklift:graybox
    -> entities/forklift:refinement
```

Notare che il modello definitivo non blocca il movimento del muletto. La spec funzionale possiede dimensioni e pivot; la spec modello li consuma. Le dipendenze dichiarate sono specifiche per fase e non devono introdurre un ciclo artificiale fra asset ed entità.

### 16.2 Prototipazione

```text
$g-spec-status
$g-spec-graybox technical/architecture
$g-spec-graybox technical/input-system
$g-spec-graybox entities/forklift
$g-spec-graybox gameplay/vehicle-movement
```

Ogni invocazione è una sessione/unità di lavoro: dopo implementazione e test l'utente prova e approva; nessuna skill successiva viene avviata senza richiesta. L'utente continua a scegliere spec ready. Se il muletto risulta troppo lento rispetto al design desiderato: `$g-spec-change gameplay/vehicle-movement`, approvazione del delta, nuova esecuzione di graybox e nuova review. Se invece non rispetta la velocità già definita, si corregge la stessa implementazione senza cambiare spec.

Completate e approvate tutte le fasi applicabili, `$g-spec-graybox` senza target conduce la prova integrata; l'utente approva il prototipo e il gate viene registrato.

Variante consigliata se il gameplay è incerto: dopo aver definito i contratti fondanti, autorizzare il core prototype e implementare movimento, sollevamento e posizionamento, con le relative dipendenze. Provare un ciclo minimo giocabile. Aggiornare i parametri autorizzati o usare change per modifiche al design; riprendere discover per il resto del gioco. Non introdurre nuove skill o saltare l'approvazione globale graybox.

### 16.3 Asset e rifinitura

```text
$g-spec-asset assets/forklift-model
$g-spec-asset assets/pallet-model
$g-spec-refine entities/forklift
$g-spec-refine entities/pallet
$g-spec-refine ui/main-menu
$g-spec-status
```

La skill asset chiarisce il brief, presenta lo sketch e attende approvazione, quindi genera script diretti, modelli e anteprime. Prima della produzione in serie, approvare gli asset campione e registrarli nell’art direction. Per set omogenei utilizzare review collettive esplicite. Ogni candidato viene accettato o rifiutato; la consegna avviene solo dopo esplicita autorizzazione finale. Refine integra i modelli, senza riscrivere il gameplay. Si prosegue secondo readiness fino a tutte le fasi completate. `$g-spec-refine` senza target conduce la review globale finale. Solo dopo l'approvazione, `$g-spec-status` riporta Game complete.

### 16.4 Esempio di portabilità

Per un platform 2D, il flusso rimane identico ma le spec possono essere movimento, salto, collisioni con piattaforme, checkpoint, UI, sprite del personaggio e tile. La factory 3D non è necessaria. Non creare in automatico spec su veicoli, magazzini, telecamere isometriche o Godot. Il framework deve superare scenari di discovery con almeno due generi diversi.

---

## 17. Test e criteri di accettazione del framework

### 17.1 Test degli strumenti

Usare test automatici normali (ad es. `unittest`); evitare infrastrutture di test aggiuntive. Fornire comandi per esecuzione su Linux/macOS e Windows. Per Blender usare test di integrazione headless che invocano il binario con exit code controllato; i test indipendenti da Blender possono verificare i contratti di input/output e la gestione dei percorsi. Se Blender non è presente, dichiarare i test di integrazione non eseguiti, non marcarli passati. Per Pillow installare in un ambiente isolato e verificare output aprendo le immagini.

| Test | Esito richiesto |
|---|---|
| A3-01 Build fixture crate | `.blend`, `.glb`, preview e report reali; controlli bounds e triangoli superati. |
| A3-02 Gerarchia/pivot | Oggetto figlio in posa attesa, pivot dichiarato, trasformazioni coerenti. |
| A3-03 Collision proxy | Proxy separato, non incluso nel GLB visuale né nel budget visuale. |
| A3-04 Export/import | GLB leggibile tramite import di prova, con bounds entro tolleranza. |
| A3-05 Input/export invalido | File non valido, collezione assente, output non autorizzato o export fallito producono errore; la skill confronta dimensioni e budget misurati con la spec. |
| A3-06 Iterazione | Rigenerazione da script diretto, revisione dal checkpoint accettato e output precedente non sovrascritto. |
| A2-01 Build icona | PNG e SVG validi, pixel attesi, dimensione e alpha conformi. |
| A2-02 Process | Crop, resize, pad corretti; input originale invariato. |
| A2-03 Sprite sheet | Frame ordinati, coordinate JSON e dimensioni corrette. |
| A2-04 Alpha | Distinguere RGBA tutto opaco da immagine effettivamente trasparente. |
| A2-05 Input invalido | File illeggibile, dimensione eccessiva, formato incompatibile o output non autorizzato restituiscono errore. |
| A2-06 Preview | Output leggibile, checkerboard o contact sheet quando pertinente; sorgente intatto. |
| ALL-01 Sicurezza | Niente path traversal, scritture fuori output, esecuzione arbitraria di codice ricevuto come dato o overwrite non espliciti. |
| ALL-02 Runtime mancante | Istruzione utile e fallimento esplicito, non falso successo. |
| ALL-03 Riproducibilità | Script diretto ripetuto con stessi input e versione restituisce metriche/pixel equivalenti. |

### 17.2 Scenari di verifica delle skill (behavioral acceptance)

Le skill sono istruzioni per un agente: testarne anche il comportamento, non solo il front matter. Preparare fixture minime in directory di test o documentare scenari riproducibili con input, esiti attesi e file consentiti. Non installare un servizio di eval per l'MVP. Eseguire i casi con Codex se disponibile; altrimenti indicare esplicitamente che resta da fare la prova comportamentale.

| ID | Scenario | Esito atteso |
|---|---|---|
| S-01 | Init repository vuoto | Guida con 7 skill e 2 tool; vision e struttura, nessun runtime. |
| S-02 | Init ripetuto / AGENTS presente | Nessuna perdita di file, nessun reset, richiesta conferma merge. |
| S-03 | Discovery vision incompleta | Domande mirate, nessuna scelta di game design inventata. |
| S-04 | Discovery interrotta e ripresa | Risposte e draft recuperati da file. |
| S-05 | Due giochi di genere differente | Spec e domande adattate; nessun contenuto fisso di esempio. |
| S-06 | Richiesta graybox di spec draft | Stop, nessuna modifica runtime. |
| S-07 | Richiesta con dipendenza mancante | Stop con ID/fase e prossimo comando; nessuna auto-implementazione. |
| S-08 | Graybox ready | Scope limitato, evidenze, stato in_review finché manca approvazione. |
| S-09 | Review utente rifiutata | Non completed; correzione oppure change se cambia design. |
| S-10 | Status | Tutte le spec, conteggi corretti, blocchi; nessuna modifica file. |
| S-11 | Spec invalida/ciclo | Status segnala l'errore; nessuna falsa readiness. |
| S-12 | Refinement prima del gate | Stop, salvo eccezione autorizzata e registrata. |
| S-13 | Asset non supportato o runtime mancante | Limite esplicito e alternativa, nessun asset inventato. |
| S-14 | Modello approvato + refine entità | Integrazione e regressioni verificate, comportamento preservato. |
| S-15 | Modifica colore | Solo refinement pertinente stale; gate graybox resta valido. |
| S-16 | Modifica dimensioni fisiche | Dipendenti pertinenti e milestone invalidati, codice immutato da change. |
| S-17 | Proposta change rifiutata | Contratto e stati precedenti conservati. |
| S-18 | Tutte le spec complete, approvazione globale assente | Status mostra ready for approval, non Game complete. |
| S-19 | Nuova sessione Codex | Status e skill riprendono da documenti senza memoria pregressa. |
| S-20 | Nessuna factory installata | Init, discover, status e graybox non dipendono da Blender/Pillow. |
| S-21 | Nuovo asset, sketch non approvato | Nessuna build prima del go-ahead; feedback aggiorna sketch e brief. |
| S-22 | Candidato rifiutato | Checkpoint accettato preservato; prossima revisione riparte da quello, non dal candidato rifiutato. |
| S-23 | OK intermedio | Checkpoint accettato, spec non completed finché manca autorizzazione finale. |
| S-24 | Ripresa asset in nuova sessione | Sketch, brief, checkpoint e candidato recuperati dalla spec; nessuna scelta affidata alla memoria della chat. |
| S-25 | Consegna finale 3D/2D | Export dallo stesso stato approvato, sorgente preservato, controlli reali e nessuna promozione se falliti. |
| S-26 | Direzione visiva cambiata | Nuovo sketch approvato e change se modifica requisiti; nessuna rifinitura implicita. |
| S-27 | Core prototype prima della discovery globale | Solo ID autorizzati e ready implementabili; discovery resta draft; gate refinement invariato. |
| S-28 | Tuning entro limiti approvati | Aggiornamento del valore corrente e nuova verifica senza change separato; fuori limite richiede change. |
| S-29 | Approvazione collettiva parziale | Solo risultati elencati, verificati e approvati diventano completed. |
| S-30 | Art direction e campioni | I riferimenti approvati sono riutilizzati dagli asset successivi, senza duplicazione o cicli. |
| S-31 | Screenshot non disponibile | Nessuna prova visiva fittizia; istruzioni per verifica manuale. |
| S-32 | Bug dopo completion o drift rilevante | Riapertura della fase e nuova review; spec invariata se il contratto non cambia. |
| S-33 | Pulizia asset | Preservare sorgenti e dipendenze del checkpoint; nessuna cancellazione non autorizzata. |
| S-34 | Stile spec | Testo inglese, bullet atomici, nessuna prosa lunga o requisiti duplicati; i dati originali dell’utente restano intatti. |
| S-35 | Contratto tecnico condiviso | Due spec consumatrici rispettano le convenzioni approvate senza duplicarle. |

Per verificare read-only o scope, confrontare diff Git (quando disponibile) o snapshot dei file prima/dopo. Non confondere test del framework con la validazione di un gioco reale. Nessuna skill validate viene introdotta per eseguire questi test: sono normali test del repository g-spec.

### 17.3 Definition of Done dell'MVP

- Tutti i file essenziali presenti, manifest skill validi, riferimenti ai materiali condivisi risolvibili dopo installazione.
- Nessuna delle skill eliminate (`specify`, `plan`, `validate`) è stata reintrodotta sotto altro nome.
- Status ha una sola invocazione read-only; non esiste un registry parallelo degli stati.
- GUIDE spiega sintassi, scopo e ordine di tutte le skill e tool; init la presenta in forma puntata.
- Template unico supporta applicabilità, decisioni differite, dipendenze per fase, review e invalidazioni.
- Le utility 3D e 2D hanno CLI, esempi di authoring diretto, controlli reali, anteprime e documentazione; nessun interprete di ricette e nessun placeholder. Il ciclo sketch/checkpoint/consegna è verificato.
- Test eseguiti con esiti dichiarati, distinguendo passati, falliti e non eseguiti.
- Un utente può installare g-spec in un repository vuoto e seguire il workflow senza conoscere gli interni del framework.
- Nessuna nuova dipendenza infrastrutturale non giustificata. Nessun motore di gioco obbligatorio.
- Core prototype, tuning, review collettive e riapertura di bug sono verificati senza nuove skill o tool.
- Spec di esempio in inglese, con bullet brevi e requisiti atomici. GUIDE descrive il percorso principale e quello sperimentale in forma sintetica.
- La pipeline dimostra uso di campioni visivi, screenshot reali quando disponibili e conservazione selettiva dei checkpoint.

---

## 18. Piano di implementazione per Codex

Procedere in questo ordine, senza creare il gioco illustrativo come prodotto del repository.

| Fase | Attività | Risultato |
|---|---|---|
| 1 | Ispezione repository, verifica formato Agent Skills, scelta delle convenzioni minime e struttura sorgente. | Layout canonico senza sovrascrivere file utente. |
| 2 | Template vision/spec/AGENTS, GUIDE e regole condivise di lifecycle. | Contratto documentale coerente. |
| 3 | Init, discover e status; controlli di dipendenze tramite istruzioni e normali strumenti di lettura. | Workflow progettuale riprendibile. |
| 4 | Graybox, change e refine, inclusi gate, review, invalidazioni e scope. | Workflow implementativo senza skill validate. |
| 5 | Asset skill (sketch, checkpoint, review e consegna) e utility 3D (render, inspect, export), con fixture Blender Python diretta. | Pipeline 3D minima funzionante. |
| 6 | Utility 2D (preview, inspect, export), con fixture Python/Pillow, SVG e sprite sheet. | Pipeline 2D minima funzionante. |
| 7 | Fixture/test, prova installazione da repository vuoto, correzioni di coerenza e README definitivo. | Release MVP documentata e verificata. |

Per ogni fase eseguire i test pertinenti e correggere regressioni prima di passare alla successiva. Non creare una fase di pianificazione permanente dentro g-spec: questa tabella riguarda la costruzione del framework stesso.

### 18.1 Report finale di consegna richiesto

Codex deve riportare: struttura effettivamente implementata, istruzioni minime di installazione, comando iniziale, funzionalità supportate dalle factory, test realmente eseguiti, risultati e limiti residui, scelte tecniche effettuate e deviazioni motivate da questa specifica. Non dichiarare una funzionalità pronta solo perché esiste un file che la descrive.

---

## 19. Riferimenti e decisioni MVP

### 19.1 Compatibilità Codex / Agent Skills

Riferimenti ufficiali consultati per le convenzioni di packaging e l'uso selettivo del contesto (verificare nuovamente al momento dell'implementazione):

- OpenAI, [Build skills](https://developers.openai.com/codex/skills).
- OpenAI, [Custom instructions with AGENTS.md](https://developers.openai.com/codex/guides/agents-md).
- OpenAI, [Build skills – Plugins](https://developers.openai.com/plugins/build/skills).
- OpenAI, [Using skills to accelerate OSS maintenance](https://developers.openai.com/blog/skills-agents-sdk).
- OpenAI, [Rethinking skills and prompts for GPT-6 Astra](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra).

Questi riferimenti riguardano il formato delle skill, l'installazione locale e l'organizzazione delle istruzioni; non descrivono g-spec come prodotto esistente. Tutti i contratti g-spec sono definiti in questo documento.

### 19.2 Decisioni tecniche proposte per rendere implementabile la V1

Le seguenti scelte dettagliano il design discusso con l'utente; non erano state tutte esplicitamente prescritte in precedenza. Sono baseline proposte per evitare che Codex inventi un'architettura: ID basati sui path, Markdown con YAML, vision/milestone in `.g-spec/vision.md`, installazione project-local mediante copia delle skill, review globale con graybox/refine senza target, `stale` per invalidazione, executor `asset|refine|none`, script di authoring diretti e utility di render/inspect/export (JSON solo per report e metadati), Blender headless/Python e Pillow, GLB e PNG/SVG come formati principali. Sono modificabili dall'utente prima di passare la spec a Codex.

La revisione 1.1 ha recepito il workflow della skill `blender-model-design` fornita dall’utente (`SKILL.md` e `references/workflow.md`): brief, sketch approvato, build Blender diretta, checkpoint accettati, consegna finale e controllo indipendente dei file. Lo adatta alla persistenza nel repository e al 2D; non aggiunge una skill standalone. Le convenzioni di directory, collezioni Blender e CLI sono proposte tecniche per rendere il contratto implementabile.

La revisione 1.2 incorpora i miglioramenti approvati dall'utente: prototipo anticipato facoltativo, tuning, approvazioni collettive, Visual Bible nella spec art direction, screenshot reali, riapertura per bug e drift, conservazione leggera, contratto tecnico comune e stile delle spec in inglese con bullet atomici. Non cambia l'architettura a sette skill e due gruppi di utility. Le convenzioni aggiuntive sono deliberatamente leggere: scope del prototipo nella vision, tuning opzionale nella spec, nessun nuovo stato, nessun nuovo comando, nessun registry.

Scelte di dettaglio proposte: target orientativo di 10–25 parole per bullet, valori tunable con `initial/min/max/current/unit`, gruppo di riferimento normalmente di 2–3 asset, drift verificato on demand e non tramite scanner permanente. Le soglie sono raccomandazioni, non vincoli che giustificano perdita di informazioni. Non aggiungere procedure di migrazione complesse per questa revisione della specifica.

Non è stato deciso un modello di licenza per g-spec, un engine preferito, un metodo di distribuzione pubblico, un servizio di generazione artistica o una pipeline audio. Non inventare questi requisiti. Il repository può essere sviluppato senza tali scelte; prima della pubblicazione chiedere le decisioni mancanti.

**Risultato finale desiderato:** g-spec deve consentire al game designer di mantenere il controllo sulle decisioni, rendere il lavoro del coding agent incrementale e verificabile, e offrire una pipeline asset concreta senza trasformare la metodologia in un prodotto di project management.
