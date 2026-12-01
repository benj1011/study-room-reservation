-- Read-only C12 candidate booking lookup; records no personal identity fields.
BEGIN READ ONLY;
SELECT r.id, rooms.name AS room,
       r.start_time AT TIME ZONE 'Europe/Prague' AS start_prague,
       r.end_time AT TIME ZONE 'Europe/Prague' AS end_prague,
       r.number_of_people, r.state, r.cancellation_reason
FROM reservations r JOIN rooms ON rooms.id = r.room_id
WHERE r.id = 9
ORDER BY r.id;
COMMIT;
