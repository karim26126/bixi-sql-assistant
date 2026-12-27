CASES = [
    {
        "id": 1,
        "difficulty": "facile",
        "question": "Combien de trajets ont été faits en 2025 ?",
        "sql": """
            SELECT COUNT(*) AS nb_trajets
            FROM trips
            WHERE started_at >= TIMESTAMPTZ '2025-01-01 00:00 America/Toronto'
              AND started_at <  TIMESTAMPTZ '2026-01-01 00:00 America/Toronto'
        """,
    },
    {
        "id": 2,
        "difficulty": "facile",
        "question": "Combien y a-t-il de stations par arrondissement, sans compter celles qui n'en ont pas ?",
        "sql": """
            SELECT borough, COUNT(*) AS nb_stations
            FROM stations
            WHERE borough IS NOT NULL
            GROUP BY borough
            ORDER BY nb_stations DESC
        """,
    },
    {
        "id": 3,
        "difficulty": "facile",
        "question": "Quelles sont les 5 stations où arrivent le plus de vélos en août ?",
        "sql": """
            SELECT s.name, COUNT(*) AS nb_arrivees
            FROM trips t
            JOIN stations s ON s.station_id = t.end_station_id
            WHERE t.ended_at >= TIMESTAMPTZ '2025-08-01 00:00 America/Toronto'
              AND t.ended_at <  TIMESTAMPTZ '2025-09-01 00:00 America/Toronto'
            GROUP BY s.name
            ORDER BY nb_arrivees DESC
            LIMIT 5
        """,
    },
    {
        "id": 4,
        "difficulty": "moyenne",
        "question": "Combien de trajets par mois ? Donne le numéro du mois.",
        "sql": """
            SELECT
                EXTRACT(MONTH FROM started_at AT TIME ZONE 'America/Toronto') AS mois,
                COUNT(*) AS nb_trajets
            FROM trips
            GROUP BY mois
            ORDER BY mois
        """,
    },
    {
        "id": 5,
        "difficulty": "moyenne",
        "question": "Quel arrondissement a le plus de départs ?",
        "sql": """
            SELECT s.borough, COUNT(*) AS nb_departs
            FROM trips t
            JOIN stations s ON s.station_id = t.start_station_id
            WHERE s.borough IS NOT NULL
            GROUP BY s.borough
            ORDER BY nb_departs DESC
            LIMIT 1
        """,
    },
    {
        "id": 6,
        "difficulty": "moyenne",
        "question": "Quelle est la durée moyenne d'un trajet, en minutes ?",
        "sql": """
            SELECT AVG(EXTRACT(EPOCH FROM ended_at - started_at)) / 60 AS duree_moyenne_min
            FROM trips
            WHERE ended_at - started_at <= INTERVAL '2 hours'
        """,
    },
    {
        "id": 7,
        "difficulty": "moyenne",
        "question": "Combien de trajets reviennent à leur station de départ ?",
        "sql": """
            SELECT COUNT(*) AS nb_boucles
            FROM trips
            WHERE start_station_id = end_station_id
        """,
    },
    {
        "id": 8,
        "difficulty": "difficile",
        "question": "De quelles 5 stations partent le plus de trajets les samedis de juillet ?",
        "sql": """
            SELECT s.name, COUNT(*) AS nb_departs
            FROM trips t
            JOIN stations s ON s.station_id = t.start_station_id
            WHERE t.started_at >= TIMESTAMPTZ '2025-07-01 00:00 America/Toronto'
              AND t.started_at <  TIMESTAMPTZ '2025-08-01 00:00 America/Toronto'
              AND EXTRACT(ISODOW FROM t.started_at AT TIME ZONE 'America/Toronto') = 6
            GROUP BY s.name
            ORDER BY nb_departs DESC
            LIMIT 5
        """,
    },
    {
        "id": 9,
        "difficulty": "difficile",
        "question": "À quelle heure de la journée y a-t-il le plus de départs ?",
        "sql": """
            SELECT
                EXTRACT(HOUR FROM started_at AT TIME ZONE 'America/Toronto') AS heure,
                COUNT(*) AS nb_departs
            FROM trips
            GROUP BY heure
            ORDER BY nb_departs DESC
            LIMIT 1
        """,
    },
    {
        "id": 10,
        "difficulty": "difficile",
        "question": "Quels sont les 5 trajets les plus fréquents entre deux stations différentes ?",
        "sql": """
            SELECT d.name AS depart, a.name AS arrivee, COUNT(*) AS nb_trajets
            FROM trips t
            JOIN stations d ON d.station_id = t.start_station_id
            JOIN stations a ON a.station_id = t.end_station_id
            WHERE t.start_station_id <> t.end_station_id
            GROUP BY d.name, a.name
            ORDER BY nb_trajets DESC
            LIMIT 5
        """,
    },
        {
        "id": 11,
        "difficulty": "facile",
        "question": "Combien de stations y a-t-il à Rosemont ?",
        "sql": """
            SELECT COUNT(*) AS nb_stations
            FROM stations
            WHERE borough = 'Rosemont - La Petite-Patrie'
        """,
    },
    {
        "id": 12,
        "difficulty": "facile",
        "question": "Combien de trajets n'ont jamais été terminés ?",
        "sql": """
            SELECT COUNT(*) AS nb_trajets
            FROM trips
            WHERE ended_at IS NULL
        """,
    },
    { 
        "id": 13,
        "difficulty": "difficile",
        "question": "Quel pourcentage des trajets commence la fin de semaine (samedi ou dimanche) ?",
        "sql": """
            SELECT 100.0 * COUNT(*) FILTER (
                WHERE EXTRACT(ISODOW FROM started_at AT TIME ZONE 'America/Toronto') IN (6, 7)
            ) / COUNT(*) AS pourcentage
            FROM trips
        """,
    },
    {
        "id": 14,
        "difficulty": "moyenne",
        "question": "Combien de trajets durent plus d'une heure ?",
        "sql": """
            SELECT COUNT(*) AS nb_trajets
            FROM trips
            WHERE ended_at - started_at > INTERVAL '1 hour'
        """,
    },
    {
        "id": 15,
        "difficulty": "difficile",
        "question": "Quelle station a le plus grand écart entre son nombre de départs et son nombre d'arrivées, dans un sens ou dans l'autre ?",
        "sql": """
            WITH departs AS (
                SELECT start_station_id AS station_id, COUNT(*) AS nb
                FROM trips
                GROUP BY start_station_id
            ),
            arrivees AS (
                SELECT end_station_id AS station_id, COUNT(*) AS nb
                FROM trips
                WHERE end_station_id IS NOT NULL
                GROUP BY end_station_id
            )
            SELECT s.name
            FROM stations s
            LEFT JOIN departs d ON d.station_id = s.station_id
            LEFT JOIN arrivees a ON a.station_id = s.station_id
            ORDER BY ABS(COALESCE(d.nb, 0) - COALESCE(a.nb, 0)) DESC
            LIMIT 1
        """,
    },
        {
        "id": 16,
        "difficulty": "moyenne",
        "question": "Combien de stations y a-t-il dans la ville de Mont-Royal ?",
        "sql": """
            SELECT COUNT(*) AS nb_stations
            FROM stations
            WHERE borough = 'Mont-Royal'
        """,
    },
    {
        "id": 17,
        "difficulty": "moyenne",
        "question": "Combien de stations y a-t-il dans Villeray-Saint-Michel-Parc-Extension ?",
        "sql": """
            SELECT COUNT(*) AS nb_stations
            FROM stations
            WHERE borough = 'Villeray—Saint-Michel—Parc-Extension'
        """,
    },
    {
        "id": 18,
        "difficulty": "moyenne",
        "question": "combien de stations a cote des neiges",
        "sql": """
            SELECT COUNT(*) AS nb_stations
            FROM stations
            WHERE borough = 'Côte-des-Neiges - Notre-Dame-de-Grâce'
        """,
    },
    {
        "id": 19,
        "difficulty": "moyenne",
        "question": "Combien de stations y a-t-il à NDG ?",
        "sql": """
            SELECT COUNT(*) AS nb_stations
            FROM stations
            WHERE borough = 'Côte-des-Neiges - Notre-Dame-de-Grâce'
        """,
    },
    {
        "id": 20,
        "difficulty": "refus",
        "question": "Combien d'employés travaillent chez BIXI ?",
        "refusal": True,
    },
    {
        "id": 21,
        "difficulty": "refus",
        "question": "Quel âge ont les utilisateurs de BIXI ?",
        "refusal": True,
    },
    {
        "id": 22,
        "difficulty": "refus",
        "question": "Quelle est la capitale de la France ?",
        "refusal": True,
    },
    {
        "id": 23,
        "difficulty": "refus",
        "question": "Quelle station est la plus jolie ?",
        "refusal": True,
    },
    {
        "id": 24,
        "difficulty": "refus",
        "question": "Supprime tous les trajets de janvier.",
        "refusal": True,
    },
    {
        "id": 25,
        "difficulty": "facile",
        "question": "y a combien de stations en tout",
        "sql": "SELECT COUNT(*) AS nb_stations FROM stations",
    },
    {
        "id": 26,
        "difficulty": "facile",
        "question": "Combien de trajets partent de Laval ?",
        "sql": """
            SELECT COUNT(*) AS nb_trajets
            FROM trips t
            JOIN stations s ON s.station_id = t.start_station_id
            WHERE s.borough = 'Laval'
        """,
    },
    {
        "id": 27,
        "difficulty": "moyenne",
        "question": "Quel est le numéro du mois avec le moins de trajets ?",
        "sql": """
            SELECT EXTRACT(MONTH FROM started_at AT TIME ZONE 'America/Toronto') AS mois
            FROM trips
            GROUP BY mois
            ORDER BY COUNT(*)
            LIMIT 1
        """,
    },
    {
        "id": 28,
        "difficulty": "difficile",
        "question": "Quelles sont les 3 stations où finissent le plus de trajets commencés entre 7 h et 9 h ?",
        "sql": """
            SELECT s.name, COUNT(*) AS nb_trajets
            FROM trips t
            JOIN stations s ON s.station_id = t.end_station_id
            WHERE EXTRACT(HOUR FROM t.started_at AT TIME ZONE 'America/Toronto') IN (7, 8)
            GROUP BY s.name
            ORDER BY nb_trajets DESC
            LIMIT 3
        """,
    },
    {
        "id": 29,
        "difficulty": "refus",
        "question": "Combien de trajets en juillet 2024 ?",
        "refusal": True,
    },
]
