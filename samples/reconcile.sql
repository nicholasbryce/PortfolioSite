WITH dispositions AS (
    SELECT
        record_number,
        license_id,
        project_id,
        charge_cents,
        reason,
        CASE
            WHEN reason IS NOT NULL THEN 'REJECTED'
            WHEN project_id IS NULL THEN 'HELD'
            ELSE 'ACCEPTED'
        END AS status
    FROM staged_licenses
)
SELECT
    record_number,
    license_id,
    project_id,
    status,
    CASE WHEN status = 'HELD' THEN 'Project owner missing' ELSE reason END AS reason,
    charge_cents,
    CASE WHEN status = 'ACCEPTED' THEN charge_cents ELSE 0 END AS postable_cents
FROM dispositions
ORDER BY record_number;
