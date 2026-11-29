# Workflow

Status: done (green) · manual / study (red) · output (blue) · to do (grey) — updated 2026-11-30

## 1. Data pipeline (Phase 1-3)

```mermaid
flowchart TD
    classDef done fill:#d4edda,stroke:#28a745,color:#155724
    classDef manual fill:#f8d7da,stroke:#c82333,color:#721c24

    R1["Mock tests x5: PDF + mp3"]:::done
    R2["Official word list xlsx"]:::done
    R3["CC-CEDICT dictionary"]:::done

    S1["01 extract text: 25 txt"]:::done
    S2["02 listening scripts: 936 segments"]:::done
    S3["03 answer keys: 500, typo q34 printed 44"]:::done
    S4["04 booklets: 1,759 segments"]:::done
    S5["05 OCR pictures: 34 with text"]:::done
    M1["manual OCR corrections: CER 7.9%"]:::manual
    S6["06 vocab: 7,517 entries, Band A 1,226"]:::done
    S6B["06b CEDICT: 125,492 entries"]:::done
    S7["07 CKIP segmentation: 17,315 tokens"]:::done

    D1["SQL staging: 7 tables"]:::done
    D2["int_token_vocab: 98.4% matched"]:::done
    D3["dim_word, dim_item, fact_item_token, mart_word_freq"]:::done
    D4["int_word_gloss: Band A 99.8% glossed"]:::done
    D5["V1 checks: 12 passed"]:::done

    R1 --> S1
    S1 --> S2
    S1 --> S3
    S1 --> S4
    S3 --> S4
    S4 --> S5
    M1 --> S5
    R2 --> S6
    R3 --> S6B
    S2 --> S7
    S4 --> S7
    S5 --> S7
    S7 --> D1
    S6 --> D1
    S6B --> D1
    S3 --> D1
    D1 --> D2
    D2 --> D3
    D1 --> D4
    D3 --> D5
    D4 --> D5
```

## 2. Analysis, model, deck and study loop (Phase 4-7)

```mermaid
flowchart TD
    classDef done fill:#d4edda,stroke:#28a745,color:#155724
    classDef todo fill:#f1f3f5,stroke:#868e96,color:#343a40
    classDef manual fill:#f8d7da,stroke:#c82333,color:#721c24
    classDef out fill:#cce5ff,stroke:#0062cc,color:#003166

    MART["mart_word_freq + dim_item"]:::done

    E1["EDA: level coverage, L2 only 46% seen"]:::done
    E2["EDA: coverage curve, top 300 = 80%"]:::done
    E3["EDA: parts, 83 words above Band A"]:::done
    E4["EDA: carryover, 11% to 90%"]:::done
    T1["Cross-check TBCL 2026: lists agree"]:::done

    F1["Rankers: random, level, mock_freq, EB"]:::done
    F2["V2: LOSO, mock_freq 59% vs level 29% at top 100"]:::done
    F3["EB calibration: Brier 0.156 vs 0.247"]:::done

    G1["mart_deck: 1,309 cards, tiers A B C"]:::done
    G2["Anki deck: gloss, example, P next mock, zh-TW audio"]:::out
    G3["README, docs and 12 charts"]:::out
    G4["Public showcase via whitelist export"]:::out

    H1["Anki study, 10 new cards a day"]:::manual
    H2["timed mocks: mock01 late Dec to mock05"]:::manual
    I1["Phase 5b personal analytics, V3"]:::todo
    EXAM["TOCFL Band A, March 2027"]:::manual

    MART --> E1
    MART --> E2
    MART --> E3
    MART --> E4
    MART --> T1
    E1 --> F1
    E4 --> F1
    F1 --> F2
    F1 --> F3
    F2 --> G1
    E3 --> G1
    G1 --> G2
    F3 --> G2
    F2 --> G3
    G3 --> G4
    G2 --> H1
    H1 --> I1
    H2 --> I1
    I1 -->|adjust study plan| H1
    H2 --> EXAM
```
