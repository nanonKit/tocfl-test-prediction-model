-- vocabulary difficulty by test part

WITH token_level AS (
    SELECT
        f.section,
        f.part,
        f.item_id,
        w.level_order
    FROM fact_item_token AS f
    JOIN dim_word AS w
        ON w.entry_id = f.entry_id
)

SELECT
    t.section,
    t.part,
    i.part_name,
    i.option_mode,
    COUNT(DISTINCT t.item_id)                                              AS n_items,
    ROUND(COUNT(*) * 1.0 / COUNT(DISTINCT t.item_id), 1)                   AS tokens_per_item,
    ROUND(100.0 * COUNT(*) FILTER (WHERE t.level_order <= 2) / COUNT(*), 1) AS pct_novice,   -- N1, N2
    ROUND(100.0 * COUNT(*) FILTER (WHERE t.level_order = 3)  / COUNT(*), 1) AS pct_l1,
    ROUND(100.0 * COUNT(*) FILTER (WHERE t.level_order = 4)  / COUNT(*), 1) AS pct_l2,
    ROUND(100.0 * COUNT(*) FILTER (WHERE t.level_order >= 5) / COUNT(*), 1) AS pct_above_band_a
FROM token_level AS t
JOIN (SELECT DISTINCT section, part, part_name, option_mode FROM dim_item) AS i
    ON i.section = t.section AND i.part = t.part
GROUP BY t.section, t.part, i.part_name, i.option_mode
ORDER BY t.section, t.part;