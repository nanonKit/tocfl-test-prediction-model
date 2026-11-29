# Data modeling

## Star schema (DuckDB)

```mermaid
erDiagram
    dim_word ||--o{ fact_item_token : "entry_id"
    dim_item ||--o{ fact_item_token : "item_id"
    dim_word ||--|| mart_word_freq : "entry_id"
    dim_word ||--o| int_word_gloss : "entry_id"
    mart_word_freq ||--o| mart_deck : "entry_id"
    stg_cedict ||--o{ int_word_gloss : "cedict_id"

    dim_word {
        int entry_id PK
        string headword
        string pinyin
        string level
        bool is_band_a
        string topic
    }
    dim_item {
        string item_id PK
        string set_id
        string section
        int part
        string option_mode
        int n_vocab_tokens
    }
    fact_item_token {
        string item_id FK
        int entry_id FK
        string token
        string match_method
    }
    mart_word_freq {
        int entry_id PK
        int n_sets
        int n_tokens
        int mvp_rank
    }
    int_word_gloss {
        int entry_id PK
        int cedict_id FK
        string match_method
        string gloss
    }
    stg_cedict {
        int cedict_id PK
        string trad
        string pinyin_mark
        string gloss
    }
    mart_deck {
        int deck_rank PK
        int entry_id FK
        string tier
        string gloss_en
        string example_zh
    }
```

| Layer | Tables | Grain |
|---|---|---|
| Staging | `stg_vocab_entries`, `stg_vocab_forms`, `stg_answer_keys`, `stg_segments`, `stg_booklet_segments`, `stg_tokens`, `stg_cedict` | one row per source record, typed, no logic |
| Intermediate | `int_token_vocab` (token → official entry), `int_word_gloss` (entry → CEDICT gloss) | one row per match |
| Dimensions | `dim_word` (7,517 entries), `dim_item` (500 questions) | one row per word / question |
| Fact | `fact_item_token` (14,673 rows) | one row per vocabulary occurrence in a question |
| Marts | `mart_word_freq` (frequencies + `mvp_rank`), `mart_deck` (1,309 cards) | one row per word / card |

`sql/02_marts/99_v1_checks.sql` runs 12 checks on these tables and stops the build if any fails
(row counts reconcile, keys unique, ≥ 97% of word tokens matched, every card has a gloss).

## Data-quality funnel

![Tokens kept at each pipeline step](data_quality_funnel.png)

Every drop is a rule, not a loss: punctuation, names (王小明), numbers and Latin strings are not vocabulary to learn.
Of the remaining word tokens, **98.4%** match the official list (exact form or a two-part split of a compound);
the 1.6% left are mostly rare compounds and names CKIP did not tag as names.
