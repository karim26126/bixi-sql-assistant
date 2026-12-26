"""Jeu caché : ces questions ne servent jamais à améliorer le prompt.

On le lance une fois par version finale, et on publie le score tel quel.
Questions rédigées par une IA, pas par de vrais utilisateurs.
"""

HOLDOUT = [
    {
        "id": 1,
        "difficulty": "moyenne",
        "question": "Quel jour de 2025 a eu le plus de trajets ?",
        "sql": """
            SELECT (started_at AT TIME ZONE 'America/Toronto')::date AS jour
            FROM trips
            GROUP BY jour
            ORDER BY COUNT(*) DESC
            LIMIT 1
        """,
    },
    {
        "id": 2,
        "difficulty": "facile",
        "question": "combien de bixis ont été pris le 24 juin",
        "sql": """
            SELECT COUNT(*) AS nb_trajets
            FROM trips
            WHERE started_at >= TIMESTAMPTZ '2025-06-24 00:00 America/Toronto'
              AND started_at <  TIMESTAMPTZ '2025-06-25 00:00 America/Toronto'
        """,
    },
    {
        "id": 3,
        "difficulty": "moyenne",
        "question": "En moyenne, il y a combien de trajets par jour en juillet ?",
        "decimals": 0,
        "sql": """
            SELECT COUNT(*) / 31.0 AS moyenne_par_jour
            FROM trips
            WHERE started_at >= TIMESTAMPTZ '2025-07-01 00:00 America/Toronto'
              AND started_at <  TIMESTAMPTZ '2025-08-01 00:00 America/Toronto'
        """,
    },
    {
        "id": 4,
        "difficulty": "moyenne",
        "question": "Combien de trajets durent moins de 5 minutes ?",
        "sql": """
            SELECT COUNT(*) AS nb_trajets
            FROM trips
            WHERE ended_at - started_at < INTERVAL '5 minutes'
        """,
    },
    {
        "id": 5,
        "difficulty": "difficile",
        "question": "Les gens qui partent de la station Berri / Cherrier, à quelle station vont-ils le plus souvent ?",
        "sql": """
            SELECT a.name
            FROM trips t
            JOIN stations d ON d.station_id = t.start_station_id
            JOIN stations a ON a.station_id = t.end_station_id
            WHERE d.name = 'Berri / Cherrier'
            GROUP BY a.name
            ORDER BY COUNT(*) DESC
            LIMIT 1
        """,
    },
    {
        "id": 6,
        "difficulty": "difficile",
        "question": "Combien de trajets partent du Plateau et finissent dans Ville-Marie ?",
        "sql": """
            SELECT COUNT(*) AS nb_trajets
            FROM trips t
            JOIN stations d ON d.station_id = t.start_station_id
            JOIN stations a ON a.station_id = t.end_station_id
            WHERE d.borough = 'Le Plateau-Mont-Royal'
              AND a.borough = 'Ville-Marie'
        """,
    },
    {
        "id": 7,
        "difficulty": "facile",
        "question": "C'est quoi la station la plus au nord ?",
        "sql": "SELECT name FROM stations ORDER BY latitude DESC LIMIT 1",
    },
    {
        "id": 8,
        "difficulty": "difficile",
        "question": "Un trajet dure combien de minutes en moyenne en janvier, et en juillet ?",
        "sql": """
            SELECT AVG(EXTRACT(EPOCH FROM ended_at - started_at)) / 60 AS duree_moyenne_min
            FROM trips
            WHERE ended_at - started_at <= INTERVAL '2 hours'
              AND EXTRACT(MONTH FROM started_at AT TIME ZONE 'America/Toronto') IN (1, 7)
            GROUP BY EXTRACT(MONTH FROM started_at AT TIME ZONE 'America/Toronto')
        """,
        # Même réponse sur une seule ligne : une colonne par mois.
        "alternative_sql": """
            SELECT
                AVG(EXTRACT(EPOCH FROM ended_at - started_at)) FILTER (
                    WHERE EXTRACT(MONTH FROM started_at AT TIME ZONE 'America/Toronto') = 1
                ) / 60 AS janvier,
                AVG(EXTRACT(EPOCH FROM ended_at - started_at)) FILTER (
                    WHERE EXTRACT(MONTH FROM started_at AT TIME ZONE 'America/Toronto') = 7
                ) / 60 AS juillet
            FROM trips
            WHERE ended_at - started_at <= INTERVAL '2 hours'
        """,
    },
    {
        "id": 9,
        "difficulty": "moyenne",
        "question": "Combien de trajets commencent entre minuit et 5 h du matin ?",
        "sql": """
            SELECT COUNT(*) AS nb_trajets
            FROM trips
            WHERE EXTRACT(HOUR FROM started_at AT TIME ZONE 'America/Toronto') < 5
        """,
    },
    {
        "id": 10,
        "difficulty": "refus",
        "question": "Combien coûte un abonnement BIXI ?",
        "refusal": True,
    },
    {
        "id": 11,
        "difficulty": "refus",
        "question": "Combien de trajets ont été faits avec un vélo électrique ?",
        "refusal": True,
    },
    {
        "id": 12,
        "difficulty": "refus",
        "question": "Est-ce que les gens prennent moins le BIXI quand il pleut ?",
        "refusal": True,
    },
    {
        "id": 13,
        "difficulty": "refus",
        "question": "Est-ce que BIXI marche bien ?",
        "refusal": True,
    },
    {
        "id": 14,
        "difficulty": "refus",
        "question": "C'est quoi la meilleure station ?",
        "refusal": True,
    },
    {
        "id": 15,
        "difficulty": "refus",
        "question": "Est-ce qu'il y a beaucoup de monde le matin ?",
        "refusal": True,
    },
]
