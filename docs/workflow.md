# Workflow

Status: done (green) · next (yellow) · to do (grey) · manual / study (red) · output (blue) — updated 2026-11-28

## 1. Data pipeline (Phase 1-3)

```mermaid
flowchart TD
    classDef done fill:#d4edda,stroke:#28a745,color:#155724
    classDef manual fill:#f8d7da,stroke:#c82333,color:#721c24
    classDef out fill:#cce5ff,stroke:#0062cc,color:#003166

    R1["Mock tests x5: PDF + mp3"]:::done
    R2["Official word list xlsx"]:::done

    S1["01 extract text: 25 txt"]:::done
    S2["02 listening scripts: 936 segments"]:::done
    S3["03 answer keys: 500, typo q34 printed 44"]:::done
    S4["04 booklets: 1,759 segments"]:::done
    S5["05 OCR pictures: 34 with text"]:::done
    M1["manual OCR corrections: CER 7.9%"]:::manual
    S6["06 vocab: 7,517 entries, Band A 1,226"]:::done
    S7["07 CKIP segmentation: 17,315 tokens"]:::done

    D1["SQL staging: 6 tables"]:::done
    D2["int_token_vocab: 98.4% matched"]:::done
    D3["dim_word, dim_item, fact_item_token, mart_word_freq"]:::done
    D4["V1 checks: 10 passed"]:::done
    MVP["MVP deck: mvp_rank"]:::out

    R1 --> S1
    S1 --> S2
    S1 --> S3
    S1 --> S4
    S3 --> S4
    S4 --> S5
    M1 --> S5
    R2 --> S6
    S2 --> S7
    S4 --> S7
    S5 --> S7
    S7 --> D1
    S6 --> D1
    S3 --> D1
    D1 --> D2
    D2 --> D3
    D3 --> D4
    D3 --> MVP
```

## 2. Analysis, model and study loop (Phase 4-7)

```mermaid
flowchart TD
    classDef done fill:#d4edda,stroke:#28a745,color:#155724
    classDef wip fill:#fff3cd,stroke:#d39e00,color:#5c4400
    classDef todo fill:#f1f3f5,stroke:#868e96,color:#343a40
    classDef manual fill:#f8d7da,stroke:#c82333,color:#721c24
    classDef out fill:#cce5ff,stroke:#0062cc,color:#003166

    MART["mart_word_freq + dim_item"]:::done

    E1["EDA 1: level coverage, N1-L1 87-96% vs L2 46%"]:::done
    E2["EDA 2: coverage curve, top 300 = 80%"]:::done
    E3["EDA 3: parts + 83 words above Band A"]:::done
    E4["EDA 4: topic weak, picture vs text nouns equal"]:::done
    E5["EDA 5: carryover k=0 11% to k=4 90%"]:::done

    F0["baselines: random, level, corpus, mock-freq"]:::wip
    F1["Empirical Bayes, prior by level"]:::wip
    F2["V2: leave-one-set-out, recall at K"]:::todo
    F3["priority score, tiers A B C"]:::todo
    G1["Anki deck + priority list"]:::out

    H1["Anki study, 12 new words a day"]:::manual
    H2["timed mocks: mock01 late Dec to mock05"]:::manual
    I1["Phase 5b personal analytics"]:::todo
    J1["Phase 7 README"]:::todo
    EXAM["TOCFL Band A, March 2027"]:::manual

    MART --> E1
    MART --> E2
    MART --> E3
    MART --> E4
    MART --> E5
    E1 --> F0
    E5 --> F1
    F0 --> F2
    F1 --> F2
    F2 --> F3
    F3 --> G1
    E3 --> G1
    G1 --> H1
    H1 --> I1
    H2 --> I1
    I1 -->|adjust study time| H1
    F2 --> J1
    I1 --> J1
    H2 --> EXAM
```
