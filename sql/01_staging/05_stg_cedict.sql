-- CC-CEDICT (CC BY-SA 4.0), parsed by src/06b_parse_cedict.py

CREATE OR REPLACE TABLE stg_cedict AS
SELECT
    cedict_id,
    trad,
    simp,
    pinyin_num,
    pinyin_mark,
    strip_accents(pinyin_mark)  AS pinyin_bare,     -- toneless: zhōngguó -> zhongguo (ü -> u)
    is_proper,
    is_reference_only,
    gloss
FROM read_csv(
    'data/interim/parsed/cedict.csv',
    header = true,
    columns = {
        'cedict_id': 'INTEGER', 'trad': 'VARCHAR', 'simp': 'VARCHAR', 'pinyin_num': 'VARCHAR',
        'pinyin_mark': 'VARCHAR', 'is_proper': 'BOOLEAN', 'is_reference_only': 'BOOLEAN', 'gloss': 'VARCHAR'
    }
);