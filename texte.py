"""Assemble les vœux saisis en message personnel et choisit une animation."""

import hashlib
import json
import random
import re
import sqlite3
import unicodedata
from pathlib import Path


RANDOM = random.SystemRandom()

OPENINGS = (
    "Un petit mot rien que pour toi, {first} {last}.",
    "Pour commencer cette nouvelle année, {first} {last},",
    "J'avais envie de t'écrire quelques mots, {first} {last}.",
    "À toi, {first} {last}, avec toute mon amitié.",
    "Bonjour {first} {last}, prends un instant pour toi.",
    "Une pensée toute simple pour toi, {first} {last}.",
    "Pour toi, {first} {last}, en ce nouveau chapitre.",
    "Cher {first} {last}, voici quelques mots sincères.",
    "Je voulais commencer l'année en pensant à toi, {first} {last}.",
    "Ces quelques lignes sont pour toi, {first} {last}.",
    "À toi qui comptes, {first} {last},",
    "Un petit message pour toi, {first} {last}, tout simplement.",
    "En ce début d'année, {first} {last}, je voulais t'écrire.",
    "Voici une petite attention juste pour toi, {first} {last}.",
    "Prends ces quelques mots comme une pensée amicale, {first} {last}.",
    "Pour toi, {first} {last}, qui mérites de belles choses.",
    "Cette nouvelle année m'a donné envie de te dire, {first} {last},",
    "Juste quelques lignes pour te souhaiter le meilleur, {first} {last}.",
    "À toi, {first} {last}, que cette année commence avec douceur.",
    "Un message écrit avec affection pour toi, {first} {last}.",
)

TRANSITIONS = (
    "En lisant les vœux que tu as choisis,",
    "En gardant près de toi ce qui compte,",
    "Avec tes envies comme point de départ,",
    "Pour les jours faciles comme pour les jours plus longs,",
    "À ta manière, sans te presser,",
    "En faisant confiance au chemin que tu traces,",
    "Avec un peu d'espoir et beaucoup de cœur,",
    "Pour toutes les nouvelles pages qui s'ouvrent,",
    "En prenant le temps d'apprécier les petits progrès,",
    "Avec les personnes qui te font du bien autour de toi,",
    "Même quand tout ne se passe pas exactement comme prévu,",
    "En avançant un jour après l'autre,",
    "Avec de la place pour les surprises et les beaux projets,",
    "En gardant confiance dans ce qui vient,",
    "Pour que cette année te ressemble vraiment,",
    "En laissant aussi de la place au repos et aux rires,",
    "Avec tout ce que tu as déjà appris et traversé,",
    "En accueillant les bons moments quand ils se présentent,",
    "Sans oublier tout le chemin que tu as déjà parcouru,",
    "Avec de l'indulgence pour toi-même,",
)

ENCOURAGEMENTS = (
    "avance à ton rythme : les petits pas comptent aussi.",
    "garde confiance, même si la suite se dévoile peu à peu.",
    "n'oublie pas de reconnaître tout ce que tu accomplis.",
    "autorise-toi à changer de direction si tu en ressens le besoin.",
    "sois fier de tes efforts, pas seulement du résultat.",
    "souviens-toi que tu n'as pas besoin de tout réussir d'un coup.",
    "continue de faire de la place à ce qui te rend heureux.",
    "prends soin de toi autant que tu prends soin des autres.",
    "demande de l'aide quand il le faut : tu n'as pas à tout porter seul.",
    "célèbre les petites victoires, elles font partie du chemin.",
    "garde près de toi les gens qui t'encouragent à être toi-même.",
    "essaie encore quand tu en as envie, et repose-toi quand tu en as besoin.",
    "fais confiance à ta façon bien à toi d'avancer.",
    "n'aie pas peur de recommencer : chaque essai t'apprend quelque chose.",
    "rappelle-toi que les jours difficiles ne racontent pas toute ton histoire.",
    "continue de croire en tes idées et en la personne que tu deviens.",
    "accueille tes progrès avec bienveillance, même s'ils te semblent discrets.",
    "garde du temps pour les choses simples qui te font du bien.",
    "avance avec courage, sans oublier de profiter du présent.",
    "n'oublie jamais que ta présence compte pour les personnes qui t'aiment.",
)

GENERAL_CLOSINGS = (
    "Merci d'être là et de faire partie de ma vie.",
    "J'espère qu'on partagera encore de beaux moments ensemble.",
    "Je suis heureux de te connaître et je te souhaite le meilleur.",
    "Que cette année te réserve de bonnes nouvelles et de belles rencontres.",
    "Je t'envoie toute mon amitié pour la suite.",
    "Je serai toujours content de partager un moment avec toi.",
    "Merci pour les souvenirs déjà partagés ; vivement les prochains.",
    "Que tu trouves du soutien et de la joie tout au long de l'année.",
    "Prends soin de toi ; tu le mérites vraiment.",
    "Je te souhaite une année douce, à ton image.",
    "J'espère que les prochains mois t'apporteront de belles surprises.",
    "Que tu puisses être fier de toi, aujourd'hui et pour la suite.",
    "Je pense à toi et te souhaite plein de belles choses.",
    "À tous les bons moments qu'il nous reste à vivre.",
    "Merci pour la personne que tu es, tout simplement.",
    "Je te souhaite de trouver du bonheur dans les petites choses.",
    "Reste comme tu es ; ta façon d'être fait du bien autour de toi.",
    "J'espère que l'année te donnera de nombreuses raisons de sourire.",
    "Que cette année soit pleine de liens sincères et de beaux souvenirs.",
    "Avec affection et en toute simplicité, je te souhaite le meilleur.",
)

SPECIAL_CLOSINGS = {
    "lydie": (
        "Merci d'avoir été une si bonne sœur tout au long de cette année. "
        "Ta présence, ton écoute et tous nos moments partagés comptent énormément pour moi. "
        "Je te souhaite le meilleur, ma sœur."
    ),
    "lydia": (
        "Merci d'avoir été une si bonne sœur tout au long de cette année. "
        "Ta présence, ton écoute et tous nos moments partagés comptent énormément pour moi. "
        "Je te souhaite le meilleur, ma sœur."
    ),
    "louange": (
        "Merci d'avoir été une si bonne sœur tout au long de cette année. "
        "Ta présence, ton écoute et tous nos moments partagés comptent énormément pour moi. "
        "Je te souhaite le meilleur, ma sœur."
    ),
    "ephraim": (
        "Merci d'être ce meilleur pote sur qui je peux compter. Tu es bien plus qu'un ami, "
        "presque un frère, et je suis heureux de t'avoir dans ma vie."
    ),
    "glastone": (
        "Merci d'être ce meilleur pote sur qui je peux compter. Tu es bien plus qu'un ami, "
        "presque un frère, et je suis heureux de t'avoir dans ma vie."
    ),
    "gek": (
        "Merci d'être ce meilleur pote sur qui je peux compter. Tu es bien plus qu'un ami, "
        "presque un frère, et je suis heureux de t'avoir dans ma vie."
    ),
    "ornelia": (
        "Merci d'avoir été une si bonne amie et une vraie compagne de rire. "
        "Nos discussions et nos moments de joie me sont précieux."
    ),
    "ornelle": (
        "Merci d'avoir été une si bonne amie et une vraie compagne de rire. "
        "Nos discussions et nos moments de joie me sont précieux."
    ),
    "peace": (
        "Même quand tu étais loin ou moins présente, je pensais à toi et notre lien "
        "est resté important pour moi. Merci pour les bons moments et pour la place "
        "que tu gardes dans ma vie."
    ),
    "kimia": (
        "Même quand tu étais loin ou moins présente, je pensais à toi et notre lien "
        "est resté important pour moi. Merci pour les bons moments et pour la place "
        "que tu gardes dans ma vie."
    ),
    "manuel": (
        "Merci pour tous ces bons moments et toutes nos parties ensemble. "
        "Tu es un super compagnon de jeux, et j'espère qu'on partagera encore "
        "beaucoup de victoires et de fous rires."
    ),
    "igor": (
        "Merci pour tous ces bons moments et toutes nos parties ensemble. "
        "Tu es un super compagnon de jeux, et j'espère qu'on partagera encore "
        "beaucoup de victoires et de fous rires."
    ),
}

SPECIAL_FINAL_LINES = (
    "Je te souhaite une année douce, avec plein de raisons de sourire.",
    "J'espère qu'on partagera encore de beaux souvenirs cette année.",
    "Tu pourras toujours compter sur mon amitié.",
    "Que les prochains mois nous réservent de bons moments ensemble.",
    "Merci d'être une personne si précieuse pour moi.",
    "Je te souhaite de réussir tout ce qui te tient à cœur.",
    "Que cette année t'apporte de belles surprises et beaucoup de joie.",
    "J'espère que chaque mois t'apportera quelque chose de bon.",
    "À tous les fous rires et les beaux moments à venir.",
    "Je serai toujours heureux de te voir avancer et t'épanouir.",
    "Que tu te sentes entouré et apprécié, aujourd'hui et toute l'année.",
    "Je pense fort à toi et te souhaite le meilleur.",
    "J'espère qu'on pourra encore se soutenir et s'encourager.",
    "Prends soin de toi : tu comptes beaucoup pour moi.",
    "Que tes rêves prennent leur temps et trouvent leur chemin.",
    "Une nouvelle année, et encore plein de choses à partager.",
    "Je te souhaite une année remplie de paix et de petits bonheurs.",
    "Ta présence dans ma vie est un vrai cadeau.",
    "Que la suite soit belle pour toi, un jour à la fois.",
    "Avec affection, je te souhaite le meilleur pour cette année.",
)

ANIMATIONS = (
    "stardust",
    "petals",
    "comets",
    "golden-rings",
    "night-sky",
    "soft-glow",
    "falling-stars",
    "fireflies",
)


class MessageLimitReached(Exception):
    pass


def normalize_name(value):
    decomposed = unicodedata.normalize("NFKD", value.casefold())
    without_accents = "".join(char for char in decomposed if not unicodedata.combining(char))
    return re.sub(r"[^a-z0-9]", "", without_accents)


def clean_text(value, label, maximum):
    if not isinstance(value, str):
        raise ValueError(f"Le champ {label} est obligatoire.")
    value = re.sub(r"\s+", " ", value).strip()
    if not value or len(value) > maximum or not value.isprintable():
        raise ValueError(f"Vérifie le champ {label} (1 à {maximum} caractères).")
    return value


def clean_wishes(values):
    if not isinstance(values, list) or not 5 <= len(values) <= 10:
        raise ValueError("Écris entre 5 et 10 vœux.")
    wishes = [clean_text(value, f"vœu {index}", 160) for index, value in enumerate(values, 1)]
    return wishes


def generate_message(first_name, last_name, wishes, database, rng=RANDOM):
    first_name = clean_text(first_name, "prénom", 50)
    last_name = clean_text(last_name, "nom", 50)
    wishes = clean_wishes(wishes)
    database = Path(database)
    database.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(database, timeout=10) as connection:
        connection.execute(
            "CREATE TABLE IF NOT EXISTS issued_variations (signature TEXT PRIMARY KEY)"
        )
        connection.execute(
            "CREATE TABLE IF NOT EXISTS site_state (key TEXT PRIMARY KEY, value INTEGER NOT NULL)"
        )
        connection.execute("BEGIN IMMEDIATE")
        previous_animation = connection.execute(
            "SELECT value FROM site_state WHERE key = 'last_animation'"
        ).fetchone()
        previous_animation = previous_animation[0] if previous_animation else None
        available_animations = [
            index for index in range(len(ANIMATIONS)) if index != previous_animation
        ]
        animation_index = rng.choice(available_animations)

        for _ in range(100):
            selection = (
                rng.randrange(len(OPENINGS)),
                rng.randrange(len(TRANSITIONS)),
                rng.randrange(len(ENCOURAGEMENTS)),
                rng.randrange(len(GENERAL_CLOSINGS)),
            )
            signature = hashlib.sha256(
                json.dumps(selection, separators=(",", ":")).encode("ascii")
            ).hexdigest()
            cursor = connection.execute(
                "INSERT OR IGNORE INTO issued_variations VALUES (?)",
                (signature,),
            )
            if cursor.rowcount:
                break
        else:
            raise MessageLimitReached

        connection.execute(
            "INSERT INTO site_state(key, value) VALUES ('last_animation', ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (animation_index,),
        )

    normalized_first = normalize_name(first_name)
    closing = SPECIAL_CLOSINGS.get(normalized_first)
    if closing is None:
        closing = GENERAL_CLOSINGS[selection[3]]
    else:
        closing = f"{closing} {SPECIAL_FINAL_LINES[selection[3]]}"

    opening = OPENINGS[selection[0]].format(first=first_name, last=last_name)
    transition = TRANSITIONS[selection[1]]
    encouragement = ENCOURAGEMENTS[selection[2]]
    message = "\n\n".join(
        (
            opening,
            f"{transition} je te souhaite :",
            *[f"• {wish}" for wish in wishes],
            f"{encouragement[0].upper()}{encouragement[1:]}",
            closing,
            "Avec toute mon amitié,\nHervé SEKAMANA",
        )
    )
    return {
        "name": first_name,
        "intro": f"{transition} je te souhaite :",
        "wishes": wishes,
        "encouragement": encouragement,
        "ending": closing,
        "message": message,
        "animation": ANIMATIONS[animation_index],
    }


def combination_count():
    return (
        len(OPENINGS)
        * len(TRANSITIONS)
        * len(ENCOURAGEMENTS)
        * len(GENERAL_CLOSINGS)
    )
