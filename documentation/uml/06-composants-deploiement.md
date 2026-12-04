# UML 06 — Diagrammes de composants et de déploiement

## 1. Diagramme de composants

```mermaid
flowchart TB
    subgraph CLIENTS["Clients"]
        WEB["«composant» SPA React (PWA)<br/>features/*, offline/"]
        MOB["«composant» App Flutter<br/>data/, sync/"]
    end
    subgraph BACK["«sous-système» Monolithe modulaire Django"]
        direction TB
        GW["«interface» API REST /api/v1<br/>(OpenAPI)"]
        subgraph TRANS["Transverse"]
            CORE["core<br/>tenant · authz · outbox"]
            AUD["audit"]
            NOT["notifications"]
            EXP["exports"]
            FIL["files"]
        end
        subgraph REF["Référentiel"]
            ACC["accounts"]
            INS["institutions"]
            ACA["academic"]
        end
        subgraph DOCS["Documentaire"]
            DOCM["documents"]
            TPL["doc_templates"]
            WFL["workflows"]
            SHA["sharing"]
            SRC["search"]
            ARC["archives"]
        end
        subgraph EVALS["Évaluation"]
            EXS["exam_security"]
            ASS["assessments"]
            GRD["grading"]
        end
        subgraph COMM["Commercial"]
            CAT["catalog"]
            PAY["payments"]
        end
        AI["ai"]
        ANA["analytics"]
        INT["integrations"]
    end
    subgraph PORTS["«interfaces» Adaptateurs externes"]
        IPAY["PaymentProvider"]
        IAI["AIProvider"]
        ISMS["SmsGateway"]
        ISSO["SsoProvider"]
        IST["ObjectStorage (S3)"]
    end
    WEB --> GW
    MOB --> GW
    GW --> REF & DOCS & EVALS & COMM & AI & ANA & INT
    REF --> CORE
    DOCS --> CORE & FIL
    EVALS --> CORE & FIL & DOCS
    COMM --> CORE & DOCS
    AI --> CORE & EVALS
    ANA --> DOCS & EVALS & COMM
    PAY --> IPAY
    AI --> IAI
    NOT --> ISMS
    ACC --> ISSO
    FIL --> IST
    CORE --> AUD
```

## 2. Diagramme de déploiement (production, pilote)

```mermaid
flowchart TB
    INET(("Internet"))
    subgraph DMZ["Zone exposée"]
        LB["«nœud» Nginx / répartiteur<br/>TLS 1.2+, HSTS, limitation de débit<br/>ports 80/443 uniquement"]
    end
    subgraph APPNET["Réseau applicatif privé"]
        APP1["«nœud» Conteneur web ×N<br/>Gunicorn + Django"]
        WRK["«nœud» Workers Celery ×N<br/>files : default, fichiers, index,<br/>notifications, paiements, ia"]
        BEAT["«nœud» Celery Beat ×1"]
        CLAM["«nœud» ClamAV"]
        CONV["«nœud» Conversion<br/>LibreOffice, Tesseract"]
    end
    subgraph DATANET["Réseau données privé — jamais exposé"]
        MDBP[("MariaDB primaire")]
        MDBR[("MariaDB réplique<br/>(lecture, préparée HA)")]
        RDS[("Redis")]
        OBJ[("Stockage objet S3")]
        OSN[("OpenSearch ×3")]
    end
    subgraph OPS["Exploitation"]
        MON["Prometheus, Grafana, Loki"]
        BAK["Sauvegardes chiffrées<br/>quotidiennes, 30 jours"]
        OFF[("Copie hors site")]
        VAULT["Gestionnaire de secrets / clés"]
    end
    EXT["Agrégateurs de paiement,<br/>passerelle SMS, e-mail, services IA"]
    INET --> LB --> APP1
    APP1 --> MDBP & RDS & OBJ & OSN
    WRK --> MDBP & RDS & OBJ & OSN & CLAM & CONV
    BEAT --> RDS
    MDBP -- réplication --> MDBR
    APP1 & WRK --> VAULT
    WRK --> EXT
    EXT -- webhooks --> LB
    MDBP --> BAK
    OBJ --> BAK
    BAK --> OFF
    APP1 & WRK & MDBP --> MON
```

**Notes de déploiement**

- Pilote : un seul hôte (ou deux) avec Docker Compose suffit ; la cible de 10 000 utilisateurs simultanés exige plusieurs conteneurs web et workers derrière le répartiteur, et OpenSearch en grappe de 3 nœuds.
- Les conteneurs applicatifs sont **sans état** (sessions et caches dans Redis, fichiers dans le stockage objet) : la montée en charge horizontale consiste à ajouter des conteneurs.
- Hébergement national privilégié (ENF-02) : à arbitrer (AMB-07).
