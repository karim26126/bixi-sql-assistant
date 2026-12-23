-- Convention : heures de Montréal ; un trajet appartient à la période où il commence.

-- 1. Combien de trajets ont été faits en 2025 ?
SELECT COUNT(*) AS nb_trajets
FROM trips
WHERE started_at >= TIMESTAMPTZ '2025-01-01 00:00 America/Toronto'
  AND started_at <  TIMESTAMPTZ '2026-01-01 00:00 America/Toronto';

-- 2. Combien y a-t-il de stations par arrondissement ? (sans arrondissement : exclues)
SELECT borough, COUNT(*) AS nb_stations
FROM stations
WHERE borough IS NOT NULL
GROUP BY borough
ORDER BY nb_stations DESC;

-- 3. Quelles sont les 5 stations où arrivent le plus de vélos en août ?
SELECT s.name, COUNT(*) AS nb_arrivees
FROM trips t
JOIN stations s ON s.station_id = t.end_station_id
WHERE t.ended_at >= TIMESTAMPTZ '2025-08-01 00:00 America/Toronto'
  AND t.ended_at <  TIMESTAMPTZ '2025-09-01 00:00 America/Toronto'
GROUP BY s.name
ORDER BY nb_arrivees DESC
LIMIT 5;

-- 4. Combien de trajets par mois ?
SELECT
    EXTRACT(MONTH FROM started_at AT TIME ZONE 'America/Toronto') AS mois,
    COUNT(*) AS nb_trajets
FROM trips
WHERE started_at >= TIMESTAMPTZ '2025-01-01 00:00 America/Toronto'
  AND started_at <  TIMESTAMPTZ '2026-01-01 00:00 America/Toronto'
GROUP BY mois
ORDER BY mois;

-- 5. Quel arrondissement a le plus de départs ?
SELECT s.borough, COUNT(*) AS nb_departs
FROM trips t
JOIN stations s ON s.station_id = t.start_station_id
WHERE s.borough IS NOT NULL
GROUP BY s.borough
ORDER BY nb_departs DESC
LIMIT 1;

-- 6. Quelle est la durée moyenne d'un trajet, en minutes ? (trajets terminés)
SELECT ROUND(AVG(EXTRACT(EPOCH FROM ended_at - started_at)) / 60, 1) AS duree_moyenne_min
FROM trips
WHERE ended_at IS NOT NULL;

-- 7. Combien de trajets reviennent à leur station de départ ?
SELECT COUNT(*) AS nb_boucles
FROM trips
WHERE start_station_id = end_station_id;

-- 8. Quelles sont les 5 stations les plus utilisées les samedis de juillet ?
--    (« utilisées » = nombre de départs)
SELECT s.name, COUNT(*) AS nb_departs
FROM trips t
JOIN stations s ON s.station_id = t.start_station_id
WHERE t.started_at >= TIMESTAMPTZ '2025-07-01 00:00 America/Toronto'
  AND t.started_at <  TIMESTAMPTZ '2025-08-01 00:00 America/Toronto'
  AND EXTRACT(ISODOW FROM t.started_at AT TIME ZONE 'America/Toronto') = 6
GROUP BY s.name
ORDER BY nb_departs DESC
LIMIT 5;

-- 9. À quelle heure de la journée y a-t-il le plus de départs ?
SELECT
    EXTRACT(HOUR FROM started_at AT TIME ZONE 'America/Toronto') AS heure,
    COUNT(*) AS nb_departs
FROM trips
GROUP BY heure
ORDER BY nb_departs DESC
LIMIT 1;

-- 10. Quels sont les 5 trajets les plus fréquents entre deux stations différentes ?
SELECT d.name AS depart, a.name AS arrivee, COUNT(*) AS nb_trajets
FROM trips t
JOIN stations d ON d.station_id = t.start_station_id
JOIN stations a ON a.station_id = t.end_station_id
WHERE t.start_station_id <> t.end_station_id
GROUP BY d.name, a.name
ORDER BY nb_trajets DESC
LIMIT 5;