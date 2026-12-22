-- The migration is general. Examples and tests are restricted to the lab.
\set ON_ERROR_STOP on
DO $$
BEGIN
    IF current_database() NOT IN ('doxa_lab', 'doxa_restore') THEN
        RAISE EXCEPTION 'Use an isolated doxa_lab or doxa_restore database';
    END IF;
END $$;
