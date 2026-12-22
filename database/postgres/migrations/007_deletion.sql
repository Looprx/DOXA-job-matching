-- A user deletion may clear actor_id before deleting that user's application
-- and its events. pg_restore can recreate these FK triggers in a different
-- order. Check the event's parent after all those changes have finished.
ALTER TABLE application_events
    ALTER CONSTRAINT application_events_application_id_fkey
    DEFERRABLE INITIALLY DEFERRED;
