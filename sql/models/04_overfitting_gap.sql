-- title: CNN 5 and CNN 6 memorised the training photos
-- chart: grouped | model | final_train_pct, final_val_pct
-- Question: how far apart are training and validation at the last epoch?
-- CNN 5 and 6 also validated on photos of an emotion missing from training, which widens the gap.
WITH last_epoch AS (
    SELECT
        *,
        ROW_NUMBER() OVER (PARTITION BY model ORDER BY epoch DESC) AS from_end
    FROM training_history
)
SELECT
    model,
    epoch AS epochs,
    train_accuracy_pct AS final_train_pct,
    val_accuracy_pct AS final_val_pct,
    ROUND(train_accuracy_pct - val_accuracy_pct, 1) AS gap_points
FROM last_epoch
WHERE from_end = 1
ORDER BY gap_points DESC;
