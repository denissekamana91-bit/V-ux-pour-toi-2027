"""Séquences d'animation attribuées aux cartes et à la fin de chaque message."""

import random


RANDOM = random.SystemRandom()

ANIMATIONS = (
    {"id": "stardust", "card": "rise", "ending": "sparkle"},
    {"id": "petals", "card": "float", "ending": "petals"},
    {"id": "comets", "card": "slide", "ending": "comets"},
    {"id": "golden-rings", "card": "soft", "ending": "rings"},
    {"id": "night-sky", "card": "rise", "ending": "stars"},
    {"id": "soft-glow", "card": "float", "ending": "glow"},
    {"id": "falling-stars", "card": "slide", "ending": "meteors"},
    {"id": "fireflies", "card": "soft", "ending": "fireflies"},
)


def choose_animation(connection, rng=RANDOM):
    previous = connection.execute(
        "SELECT value FROM site_state WHERE key = 'last_animation'"
    ).fetchone()
    previous_index = previous[0] if previous else None
    available = [
        index for index in range(len(ANIMATIONS))
        if index != previous_index
    ]
    selected_index = rng.choice(available)
    connection.execute(
        "INSERT INTO site_state(key, value) VALUES ('last_animation', ?) "
        "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
        (selected_index,),
    )
    return ANIMATIONS[selected_index]
