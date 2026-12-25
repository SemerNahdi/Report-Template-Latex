# Diagrammes de CallGuard

Sources Mermaid des figures du rapport. Pour régénérer un PDF depuis ce dossier :

```bash
npx -p @mermaid-js/mermaid-cli mmdc -i 04-architecture.mmd -o ../Figures/diagrammes/04-architecture.pdf -c config-mermaid.json
```

Après modification d'un fichier `.mmd`, reporter le changement ici.

## Processus actuel de contrôle des qualifications

Fichier : `01-processus-actuel.mmd`

```mermaid
flowchart TB
    subgraph L1["Production de l'appel"]
        direction LR
        A([Appel terminé]) --> B[L'agent saisit<br/>une qualification] --> C[(Enregistrements<br/>et fichier d'appels)]
    end
    subgraph L2["Contrôle par le manager"]
        direction LR
        D[Choix de<br/>quelques appels] --> E[Recherche manuelle<br/>de l'enregistrement] --> F[Écoute<br/>intégrale] --> G{Qualification<br/>exacte ?}
    end
    L1 -->|moins de 1 % des appels| L2
    L1 -.->|plus de 99 % des appels| K([Jamais vérifiés])
    L2 -->|exacte| H[Aucune trace<br/>systématique]
    L2 -->|inexacte| I[Note ou remarque orale,<br/>puis coaching ponctuel]
```

## Processus cible, de l'enregistrement à la décision

Fichier : `02-processus-cible.mmd`

```mermaid
flowchart TB
    subgraph L1["1 · Ingestion"]
        direction LR
        A([Enregistrement<br/>+ tag agent]) --> B[Empreinte<br/>SHA-256] --> C[Copie connue :<br/>écartée, journalisée]
    end
    subgraph L2["2 · Préparation locale"]
        direction LR
        E[ffmpeg<br/>16 kHz, niveau] --> F[Silero VAD<br/>durée de parole] --> G[Filtre<br/>acoustique]
    end
    subgraph L3["3 · Compréhension"]
        direction LR
        H[faster-whisper<br/>transcription] --> I[Diarisation<br/>et rôle agent] --> J[Règles<br/>taxonomy.yaml]
    end
    subgraph L4["4 · Audit IA sous quota"]
        direction LR
        K[Échantillon<br/>par risque] --> L[Masquage des<br/>données] --> M[Modèle aveugle<br/>au tag agent]
    end
    subgraph L5["5 · Décision humaine"]
        direction LR
        N[Comparaison<br/>par code] --> O[Manager : approuve<br/>ou corrige] --> P[(Historique en<br/>ajout seul)]
    end
    L1 -->|nouvel appel| L2
    L2 -->|appel exploitable| L3
    L3 -->|indécis| L4
    L4 -->|code, confiance, preuve| L5
    L2 -->|silence, tonalité| L5
    L3 -->|tranché sans quota| L5
```

## Cascade de décision avant l'appel à un modèle

Fichier : `03-cascade-regles.mmd`

```mermaid
flowchart TB
    S([Appel préparé]) --> L1
    subgraph L1["Signal et cohérence du tag"]
        direction LR
        R1["1 · Écarté par le<br/>filtre acoustique ?<br/><b>oui</b> : sans réponse<br/>ou raccroché"] -->|non| R2["2 · Annonce de<br/>l'opérateur ?<br/><b>oui</b> : FAUX_NUMERO"] -->|non| R3["3 · Tag impossible<br/>pour cet appel ?<br/><b>oui</b> : écart établi"]
    end
    subgraph L2["Texte de la conversation"]
        direction LR
        R4["4 et 5 · Aucun mot,<br/>ou répondeur ?<br/><b>oui</b> : sans réponse<br/>ou REPONDEUR"] -->|non| R5["6 · Phrase explicite<br/>du client ?<br/><b>oui</b> : tag confirmé"] -->|non| R6["Réponse déjà<br/>en cache ?<br/><b>oui</b> : réutilisée"]
    end
    L1 -->|non| L2
    L2 -->|non, quota libre| M([Appel au modèle])
    L2 -->|non, quota épuisé| P([Report sans perte])
```

## Architecture cible et frontière de confiance

Fichier : `04-architecture.mmd`

```mermaid
flowchart TB
    subgraph SI["Périmètre interne"]
        direction TB
        subgraph A1["Accès"]
            direction LR
            U([Manager,<br/>Administrateur]) --> WEB[Next.js 16<br/>TypeScript] -->|jeton| API[API FastAPI<br/>rôles, périmètres]
        end
        subgraph A2["Traitement"]
            direction LR
            W[Ordonnanceur<br/>créneaux, quotas] --> PAR[Chaîne parole<br/>ffmpeg, VAD,<br/>faster-whisper,<br/>SpeechBrain] --> RG[Règles<br/>taxonomy.yaml] -->|indécis| MASK[Masquage<br/>des données]
        end
        subgraph A3["Stockage"]
            direction LR
            DB[(SQLite<br/>mode WAL)] ~~~ FS[(Audio et<br/>transcriptions)]
        end
        A1 -->|lance et consulte| A2
        A2 -->|résultats, fichiers| A3
    end
    SI -->|texte masqué uniquement| LLM([Modèles de langage externes, sous contrat])
```

## États d'un appel et de sa revue

Fichier : `05-etats-audit.mmd`

```mermaid
stateDiagram-v2
    direction TB
    state "Enregistré" as E
    state "Doublon" as D
    state "Transcrit" as T
    state "Reporté" as P
    state "Audité (règle ou IA)" as A
    state "Approuvé" as V
    state "Corrigé" as C
    state "À revoir" as R
    [*] --> E
    E --> D : même empreinte
    E --> T : audio traité
    E --> A : filtre acoustique
    T --> A : règle ou modèle
    T --> P : quota épuisé
    P --> A : quota rétabli
    A --> V : APPROVE
    A --> C : CORRECT
    V --> R : audit divergent
    C --> R : audit divergent
    R --> V : APPROVE
    R --> C : CORRECT
```

## Feuille de route sur 12 semaines, avant le pilote

Fichier : `06-feuille-de-route.mmd`

```mermaid
gantt
    dateFormat YYYY-MM-DD
    todayMarker off
    axisFormat S%W
    tickInterval 2week
    section Sprint 1
    Ingestion et empreintes          :a1, 2027-01-04, 14d
    Préparation audio et VAD         :a2, 2027-01-11, 14d
    Règles et taxonomie              :a3, 2027-01-18, 14d
    Revue S4                         :milestone, m1, 2027-01-31, 0d
    section Sprint 2
    Transcription et diarisation     :b1, 2027-02-01, 14d
    Quotas, masquage, audit IA       :b2, 2027-02-08, 21d
    Jeu de référence annoté          :b3, 2027-02-01, 28d
    Revue S8                         :milestone, m2, 2027-02-28, 0d
    section Sprint 3
    Revue humaine et historique      :c1, 2027-03-01, 14d
    Vues Manager et Administrateur   :c2, 2027-03-08, 14d
    Conservation, charge, conformité :c3, 2027-03-08, 21d
    Décision de déploiement          :milestone, m3, 2027-03-28, 0d
    section Ensuite
    Pilote puis généralisation       :d1, 2027-03-29, 28d
```

## Sprint 1 : diagramme de cas d'utilisation

Fichier : `s1-cas-utilisation.mmd`

```mermaid
flowchart LR
    AD([Administrateur])
    SYS([Dossier surveillé])
    subgraph S[CallGuard · Sprint 1]
        direction TB
        U1(["S'authentifier"])
        U2(["Importer des enregistrements"])
        U3(["Déposer un lot d'appels"])
        U4(["Vérifier l'unicité SHA-256"])
        U5(["Normaliser et mesurer la parole"])
        U6(["Modifier la taxonomie"])
        U7(["Appliquer les règles sans IA"])
        U8(["Suivre la file de traitement"])
    end
    AD --- U1
    AD --- U2
    AD --- U6
    AD --- U8
    SYS --- U3
    U2 -.->|include| U4
    U3 -.->|include| U4
    U3 -.->|include| U5
    U7 -.->|include| U5
```

## Sprint 1 : diagramme de classes

Fichier : `s1-classes.mmd`

```mermaid
classDiagram
    direction TB
    class Call {
        +int id
        +str call_ref
        +str agent_id
        +str agent_tag
        +float duration_s
        +str file_sha256
        +str pcm_sha256
        +int duplicate_of
    }
    class Duplicate {
        +str source
        +str kind
        +str moved_to
    }
    class ScreenResult {
        +str kind
        +float speech_s
        +list tone_runs
    }
    class Taxonomy {
        +list codes
        +resolve(tag) str
        +value(code) int
        +equivalent(a, b) bool
    }
    class PlausibilityRule {
        +list tags
        +float max_duration_s
        +float max_speech_s
        +str decide
    }
    class AnchorRule {
        +list any_of
        +str speaker
        +str decide
    }
    class Decision {
        +dict cls
        +str model
        +list flags
        +decided() bool
    }
    class User {
        +str username
        +str role
        +bool disabled
    }
    class Session {
        +str token_hash
        +str expires_at
    }
    Call "1" --> "0..*" Duplicate : copies écartées
    Call "1" --> "0..1" ScreenResult : mesuré par
    Taxonomy "1" *-- "0..*" PlausibilityRule
    Taxonomy "1" *-- "0..*" AnchorRule
    Call "1" --> "0..1" Decision : tranché par
    Decision ..> Taxonomy : applique
    User "1" --> "0..*" Session
```

## Sprint 1 : de l'arrivée d'un fichier à la décision par règle

Fichier : `s1-sequence.mmd`

```mermaid
sequenceDiagram
    autonumber
    participant W as Dossier surveillé
    participant D as Déduplication
    participant B as SQLite
    participant P as ffmpeg + VAD
    participant R as Règles
    W->>D: fichier stable depuis 3 s
    D->>D: SHA-256 des octets
    D->>B: empreinte déjà connue ?
    alt copie exacte
        B-->>D: appel d'origine
        D->>W: déplacer vers .duplicates/
        D->>B: journaliser le doublon
    else nouvel appel
        D->>B: enregistrer l'appel et le tag
        B-->>P: appel à préparer
        P->>P: 16 kHz mono, normalisation
        P->>B: SHA-256 du son décodé
        P->>R: durée, parole, tonalités
        alt silence, tonalité, aucune voix
            R->>B: audit par règle, sans quota
        else appel exploitable
            R->>B: en attente de transcription
        end
    end
```

## Sprint 2 : diagramme de cas d'utilisation

Fichier : `s2-cas-utilisation.mmd`

```mermaid
flowchart LR
    AD([Administrateur])
    AN([Annotateur métier])
    LLM([Fournisseur de modèle])
    subgraph S[CallGuard · Sprint 2]
        direction TB
        U1(["Lancer ou arrêter un traitement"])
        U2(["Transcrire et séparer les voix"])
        U3(["Corriger les rôles agent / client"])
        U4(["Auditer sans voir le tag"])
        U5(["Masquer les données personnelles"])
        U6(["Réserver le quota"])
        U7(["Configurer moteurs et quotas"])
        U8(["Annoter le jeu de référence"])
        U9(["Mesurer la calibration"])
    end
    AD --- U1
    AD --- U3
    AD --- U7
    AD --- U9
    AN --- U8
    U1 -.->|include| U2
    U1 -.->|include| U4
    U4 -.->|include| U5
    U4 -.->|include| U6
    U9 -.->|include| U8
    LLM --- U4
```

## Sprint 2 : diagramme de classes

Fichier : `s2-classes.mmd`

```mermaid
classDiagram
    direction TB
    class Transcript {
        +int call_id
        +json segments
        +str asr_model
        +str roles_by
        +str roles_confidence
    }
    class Voiceprint {
        +str id_tv
        +str model
        +blob agent
        +str source
    }
    class Audit {
        +str real_outcome
        +str status
        +str mismatch_kind
        +str evidence
        +float confidence
        +str prompt_version
        +json flags
    }
    class AuditCache {
        +str key
        +json result
        +int hits
    }
    class Sampler {
        +float rate
        +float high_risk_rate
        +int min_history
        +why(call_ref, agent_id) str
    }
    class ResourceManager {
        +dict slots
        +dict limits
        +acquire(preferences) Lease
        +settle(real_cost)
        +cooldown(delay)
    }
    class Ledger {
        +reserve(cost)
        +usage(window) float
    }
    class LLMRouter {
        +list chain
        +classify(context) dict
    }
    class PiiMasker {
        +mask_pii(text) str
    }
    Transcript "1" --> "0..1" Audit : produit
    Transcript "1" --> "0..1" Voiceprint : conserve
    LLMRouter ..> Audit : renseigne
    AuditCache <-- LLMRouter : consulte
    PiiMasker <-- LLMRouter : masque avant envoi
    LLMRouter --> ResourceManager : demande un créneau
    ResourceManager --> Ledger : compte
    Sampler ..> Audit : lit le risque
```

## Sprint 2 : audit d'un appel sous quota

Fichier : `s2-sequence.mmd`

```mermaid
sequenceDiagram
    autonumber
    participant O as Ordonnanceur
    participant T as Parole
    participant R as Règles
    participant Q as Quotas
    participant L as Modèle
    participant B as SQLite
    O->>T: appel exploitable
    T->>T: mots, voix, ancrage « local. »
    T->>B: transcription et rôles
    O->>R: transcription + tag agent
    alt règle décisive
        R->>B: audit par règle, sans quota
    else indécis et retenu par l'échantillon
        O->>Q: réserver jetons et requête
        alt quota disponible
            Q-->>O: créneau accordé
            O->>L: texte masqué, sans le tag
            L-->>O: code, confiance, preuve (JSON)
            O->>Q: solder le coût réel
            O->>O: comparer au tag par code
            O->>B: MATCH, MISMATCH ou REVIEW
        else quota épuisé
            Q-->>O: délai avant réouverture
            O->>B: appel reporté, rien n'est perdu
        end
    end
```

## Sprint 3 : diagramme de cas d'utilisation

Fichier : `s3-cas-utilisation.mmd`

```mermaid
flowchart LR
    MG([Manager])
    AD([Administrateur])
    DP([Référent données])
    subgraph S[CallGuard · Sprint 3]
        direction TB
        U1(["Consulter indicateurs et agents"])
        U2(["Écouter le passage de preuve"])
        U3(["Approuver ou corriger"])
        U4(["Consigner la décision"])
        U5(["Relancer un audit"])
        U6(["Gérer comptes et périmètres"])
        U7(["Consulter le journal d'usage"])
        U8(["Régler les durées de conservation"])
        U9(["Purger et tracer la purge"])
    end
    MG --- U1
    MG --- U2
    MG --- U3
    U3 -.->|include| U4
    AD --- U5
    AD --- U6
    AD --- U7
    DP --- U7
    DP --- U8
    U8 -.->|include| U9
```

## Sprint 3 : diagramme de classes

Fichier : `s3-classes.mmd`

```mermaid
classDiagram
    direction TB
    class Audit {
        +str ai_outcome
        +str ai_status
        +str real_outcome
        +str status
        +str review_state
    }
    class Review {
        <<ajout seul>>
        +str action
        +str ai_outcome
        +str outcome
        +str status_before
        +str status_after
        +str username
        +str note
        +str created_at
    }
    class User {
        +str username
        +str role
    }
    class UserAgent {
        +int user_id
        +str agent_id
    }
    class ActivitySession {
        +str started_at
        +str end_reason
        +float active_s
    }
    class ActivityEvent {
        +str action_type
        +str target_id
        +int repeats
    }
    class RetentionPolicy {
        <<à réaliser>>
        +str category
        +int days
        +purge() int
    }
    class PurgeLog {
        <<à réaliser>>
        +str category
        +int rows
        +str at
    }
    Audit "1" --> "0..*" Review : historique
    User "1" --> "0..*" Review : décide
    User "1" --> "0..*" UserAgent : périmètre
    User "1" --> "0..*" ActivitySession
    ActivitySession "1" *-- "0..*" ActivityEvent
    RetentionPolicy "1" --> "0..*" PurgeLog : trace
    RetentionPolicy ..> ActivitySession : borne
    RetentionPolicy ..> Audit : borne
```

## Sprint 3 : revue d'un appel par un manager

Fichier : `s3-sequence.mmd`

```mermaid
sequenceDiagram
    autonumber
    actor M as Manager
    participant N as Next.js
    participant A as API FastAPI
    participant B as SQLite
    participant J as Journal d'usage
    M->>N: ouvrir un appel signalé
    N->>A: GET /calls/id
    A->>B: agent dans son périmètre ?
    alt hors périmètre
        A-->>N: 404, comme inexistant
    else autorisé
        A-->>N: audit, preuve, transcription
        M->>N: écouter le passage
        N->>A: GET audio (Range)
        A-->>N: 206, extrait demandé
        M->>N: corriger avec une note
        N->>A: PATCH /calls/id/review
        A->>B: recalcul du statut
        A->>B: INSERT reviews (ajout seul)
        A->>J: décision consignée côté serveur
        A-->>N: nouvel état affiché
    end
```
