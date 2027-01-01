"""Compose une lettre à partir des résolutions et suggestions d'accompagnement."""

import hashlib
import json
import random
import re
import sqlite3
import unicodedata
from pathlib import Path

from animation import choose_animation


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
    "En repensant aux résolutions que tu as choisies,",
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

LONG_INTROS = (
    "Une résolution n'est pas une obligation de tout changer en une nuit. C'est une intention que tu peux faire grandir à ton rythme, avec de la patience pour les détours et de la fierté pour chaque pas.",
    "Je te souhaite de garder ces envies près de toi sans te mettre trop de pression. Les projets importants se construisent souvent avec de petites habitudes, un peu de courage et le droit de recommencer.",
    "Que tes résolutions te ressemblent vraiment. Elles n'ont pas besoin d'impressionner qui que ce soit : elles peuvent simplement t'aider à te rapprocher d'une vie qui te fait du bien.",
    "Si certains jours sont plus compliqués, rappelle-toi que ralentir ne veut pas dire abandonner. Tu peux reprendre ton chemin, ajuster tes plans et continuer à croire en ce qui compte pour toi.",
    "J'espère que tu trouveras dans cette année de belles occasions d'essayer, d'apprendre et d'évoluer. L'essentiel n'est pas d'avancer vite, mais de choisir une direction qui a du sens pour toi.",
    "Tu as le droit de viser haut tout en avançant doucement. Chaque effort sincère, même discret, peut ouvrir la voie à quelque chose de plus grand avec le temps.",
    "Que tu puisses accueillir les réussites avec joie et les imprévus avec indulgence. Un projet peut changer en cours de route et rester précieux malgré tout.",
    "N'oublie pas de laisser de la place aux pauses et aux moments heureux. Prendre soin de ton énergie fait aussi partie de la réalisation de tes projets.",
    "Je te souhaite de te sentir soutenu dans tes démarches et libre de choisir ce qui te convient. Tu n'as pas à suivre le rythme de quelqu'un d'autre.",
    "Il y aura sûrement des étapes faciles et d'autres qui demanderont davantage de courage. Dans les deux cas, tu pourras être fier d'avoir essayé avec sincérité.",
    "Que cette année te permette de découvrir ce qui te motive profondément. Les bonnes résolutions sont celles qui t'aident à avancer sans t'éloigner de toi-même.",
    "Les grands changements commencent parfois par une décision toute simple répétée plusieurs fois. Je te souhaite de trouver les petits gestes qui rendent tes rêves plus proches.",
    "Quand tu douteras, pense à tout ce que tu as déjà traversé et appris. Tu as plus de ressources en toi que tu ne le crois.",
    "Je te souhaite une année où tu peux faire des projets, changer d'avis si nécessaire et te réjouir de chaque progrès réel.",
    "Que tes objectifs t'apportent de l'élan plutôt que du poids. Tu peux les adapter à ta vie, à tes envies et à ton énergie du moment.",
    "Les comparaisons ne racontent jamais toute l'histoire. Continue de construire la tienne avec patience, confiance et bienveillance.",
    "Je te souhaite de rencontrer des personnes qui t'encouragent et de garder autour de toi ce qui nourrit tes envies.",
    "Même un pas minuscule est un début. Sois généreux avec toi-même pendant que tu apprends à faire de la place à tes nouvelles habitudes.",
    "Que tes efforts t'offrent non seulement des résultats, mais aussi de beaux moments et une meilleure confiance en toi.",
    "Cette année peut être un nouveau départ, sans effacer tout ce que tu as déjà accompli. Tu pars avec ton expérience et tu peux t'en servir.",
)

ENCOURAGEMENTS = (
    "Tu peux avancer à ton rythme : les petits pas comptent autant que les grandes décisions. Garde confiance dans ton chemin et autorise-toi à ajuster tes plans si tes envies évoluent.",
    "N'oublie pas de reconnaître tout ce que tu accomplis. Sois fier de tes efforts, pas seulement du résultat, et prends soin de toi pendant que tu construis la suite.",
    "Tu n'as pas besoin de tout réussir d'un coup. Essaie, apprends, recommence si tu le souhaites, et célèbre les progrès qui pourraient sembler petits aux yeux des autres.",
    "Continue de faire de la place aux choses qui te rendent heureux. Demande du soutien quand tu en as besoin : tu n'as pas à porter seul tous les défis de l'année.",
    "Garde près de toi les personnes qui t'encouragent à être toi-même. Leur présence, tout comme ta confiance en toi, peut t'aider à traverser les moments de doute.",
    "Rappelle-toi que les journées compliquées ne racontent pas toute ton histoire. Fais une pause si tu en as besoin, puis reprends quand tu te sentiras prêt.",
    "Fais confiance à ta façon bien à toi d'avancer. Tu peux changer de direction, découvrir de nouvelles envies et rester fier de tout le chemin parcouru.",
    "Accueille tes réussites avec joie et tes erreurs avec patience. Ce que tu apprends en route compte aussi dans la personne que tu deviens.",
    "Garde du temps pour les choses simples qui te font du bien et les gens que tu aimes. Une belle année se construit aussi dans ces instants-là.",
    "N'oublie jamais que ta présence compte pour les personnes qui t'aiment. Offre-toi la même gentillesse et le même encouragement que tu donnes aux autres.",
    "Même si la route prend une tournure inattendue, tu pourras toujours choisir un prochain petit pas. Fais-toi confiance et demande de l'aide quand il le faut.",
    "Tes projets ont le droit d'évoluer avec toi. Laisse-toi la liberté d'apprendre, de faire des pauses et de trouver une manière qui te convient vraiment.",
    "Quand tu doutes de toi, souviens-toi des fois où tu as déjà su avancer. Tu n'as pas besoin d'avoir toutes les réponses pour commencer.",
    "Je te souhaite du courage pour les changements et de la douceur pour les jours où tu auras simplement besoin de souffler.",
    "Prends le temps de voir tout ce que tu fais déjà. Chaque effort compte, même quand les résultats prennent du temps à apparaître.",
    "Entoure-toi de personnes qui croient en toi et n'hésite pas à leur dire quand tu as besoin d'un peu d'encouragement.",
    "Tu peux viser loin sans oublier de profiter du présent. Les bons moments d'aujourd'hui font aussi partie de tes réussites.",
    "Garde confiance : tu as le droit de recommencer et de faire les choses autrement. Il n'est jamais trop tard pour choisir une nouvelle voie.",
    "Sois patient avec tes envies et avec toi-même. Les habitudes solides se créent souvent doucement, un jour après l'autre.",
    "Je te souhaite de rester curieux, de garder espoir et de te réjouir de chaque belle surprise rencontrée sur ton chemin.",
)

RESOLUTION_REFLECTIONS = (
    "Tu peux transformer cette envie en une habitude toute simple, assez petite pour trouver sa place dans une vraie journée.",
    "Essaie de te fixer un premier repère facile à atteindre. Il pourra t'aider à voir tes progrès sans te mettre trop de pression.",
    "Tu n'as pas besoin de tout prévoir maintenant. Une première action claire peut suffire pour lancer cette idée.",
    "Pense à ce qui pourrait te faciliter la tâche : un moment régulier, un rappel ou le soutien d'une personne de confiance.",
    "Laisse-toi le droit d'apprendre en chemin. Une tentative imparfaite peut déjà t'apporter une bonne leçon.",
    "Tu pourrais découper cet objectif en quelques étapes et ne penser qu'à la prochaine, plutôt qu'à tout le parcours.",
    "Si tu rates une journée, ce n'est pas la fin de ton projet. Tu peux reprendre sans te juger et continuer à ton rythme.",
    "Choisis une façon de mesurer tes progrès qui te motive et te rappelle le chemin déjà parcouru.",
    "Cette résolution peut évoluer avec toi. Garde ce qui te fait du bien et ajuste le reste quand tu en ressens le besoin.",
    "Un petit rendez-vous avec toi-même chaque semaine peut t'aider à garder cette envie présente.",
    "Essaie de célébrer les efforts que tu fais, pas uniquement le moment où tu atteindras ton objectif.",
    "Tu peux demander à quelqu'un de t'accompagner ou simplement de prendre de tes nouvelles de temps en temps.",
    "Commencer doucement peut t'aider à construire une habitude durable plutôt qu'un changement trop lourd à porter.",
    "Prends un moment pour te demander pourquoi cette résolution est importante pour toi. Cette raison pourra te guider les jours de doute.",
    "Garde une trace de tes avancées, même très courtes : elles seront là pour te rappeler que tu progresses.",
    "Essaie de choisir une première étape que tu pourrais commencer cette semaine, sans attendre le moment parfait.",
    "Le repos et les imprévus font partie du parcours. Ils n'enlèvent rien à la valeur de ton intention.",
    "Trouve une manière de rendre cette résolution agréable, pour qu'elle puisse devenir une part naturelle de ton quotidien.",
    "Tu peux réviser ton plan quand tu en apprends davantage sur ce qui fonctionne pour toi.",
    "Chaque fois que tu reviens à cette envie, tu lui donnes une nouvelle chance de grandir.",
)

RESOLUTION_SUGGESTIONS = {
    "health": (
        "Choisis un petit geste régulier pour commencer, puis augmente-le seulement si tu te sens bien.",
        "Note un moment de la semaine où cette habitude pourrait naturellement s'intégrer à ta routine.",
        "Essaie de t'y mettre avec une personne qui t'encourage et respecte ton rythme.",
        "Prépare à l'avance ce qui rendra le premier pas plus simple et plus agréable.",
        "Accorde-toi des jours de repos et remarque les progrès plutôt que de viser la perfection.",
        "Commence par une durée courte et facile à tenir, puis ajuste selon ton énergie.",
    ),
    "learning": (
        "Choisis une petite plage de temps régulière et un sujet précis pour ta première étape.",
        "Garde une liste des choses que tu as découvertes pour voir tout ce que tu apprends.",
        "Essaie de pratiquer quelques minutes à la fois, sans attendre de tout maîtriser.",
        "Trouve une ressource ou une personne qui peut t'aider à démarrer.",
        "Transforme ton objectif en une petite leçon ou un exercice à essayer cette semaine.",
        "Mélange plusieurs façons d'apprendre pour garder ta curiosité en éveil.",
    ),
    "work": (
        "Découpe ce projet en une prochaine action concrète que tu peux commencer cette semaine.",
        "Réserve un petit créneau régulier pour avancer sans chercher à tout finir d'un coup.",
        "Demande un retour à une personne de confiance pour t'aider à clarifier la suite.",
        "Note tes étapes et tes progrès afin de voir ce qui fonctionne le mieux pour toi.",
        "Commence par rassembler les informations ou les outils qui rendront le premier pas plus facile.",
        "Fixe-toi un objectif réaliste et garde un moment pour faire le point sans te juger.",
    ),
    "relationships": (
        "Envoie un petit message ou propose un moment simple à partager avec cette personne.",
        "Choisis un moment où tu peux être disponible et vraiment à l'écoute.",
        "Une attention régulière, même modeste, peut aider à faire vivre un lien.",
        "Propose une activité qui vous plaît à tous les deux, sans chercher à organiser quelque chose de parfait.",
        "Prends le temps de demander comment va l'autre et de partager aussi de tes nouvelles.",
        "Commence par un geste chaleureux cette semaine, puis laisse la relation suivre son rythme.",
    ),
    "creative": (
        "Garde un petit créneau pour créer sans chercher tout de suite à obtenir un résultat parfait.",
        "Prépare un endroit ou un carnet où tu peux reprendre ton idée facilement.",
        "Essaie une nouvelle technique ou un petit projet pour retrouver le plaisir de découvrir.",
        "Partage une de tes créations avec quelqu'un qui saura t'encourager.",
        "Commence par dix minutes et laisse-toi voir où l'inspiration te mène.",
        "Fais une liste d'idées et choisis celle qui te donne le plus envie aujourd'hui.",
    ),
    "money": (
        "Commence par noter une petite étape concrète et vérifie tes progrès chaque semaine.",
        "Choisis un montant ou un objectif réaliste qui correspond à ta situation.",
        "Rassemble les informations utiles avant de décider de la suite.",
        "Si tu en ressens le besoin, demande conseil à une personne compétente et de confiance.",
        "Avance étape par étape et ajuste ton plan quand tu comprends mieux tes priorités.",
        "Prends un moment régulier pour voir ce qui a changé et ce qui reste à faire.",
    ),
    "general": (
        "Écris une première action simple que tu pourrais entreprendre dans les prochains jours.",
        "Choisis un moment régulier pour y consacrer un peu de temps, sans alourdir ton emploi du temps.",
        "Demande à une personne de confiance de t'encourager ou de faire un point avec toi.",
        "Divise cette envie en petites étapes et commence par celle qui te paraît la plus accessible.",
        "Garde une trace de tes avancées et rappelle-toi de célébrer chacune d'elles.",
        "Essaie une première fois, observe ce que tu ressens et adapte la suite à ta manière.",
    ),
}

RESOLUTION_KEYWORDS = {
    "health": ("santé", "sommeil", "sport", "forme", "bouger", "manger", "stress", "eau", "corps"),
    "learning": ("lire", "apprendre", "étudier", "cours", "langue", "lecture", "formation", "études"),
    "work": ("travail", "emploi", "carrière", "projet", "entreprise", "profession", "métier"),
    "relationships": ("famille", "amis", "amitié", "amour", "appeler", "visiter", "relation", "proches"),
    "creative": ("dessin", "musique", "écrire", "création", "instrument", "art", "photo", "danse", "cuisine"),
    "money": ("argent", "budget", "épargne", "économiser", "finances", "dette"),
}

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

CLOSING_LINKS = (
    "J'ai une pensée particulière pour cette envie : « {resolution} ».",
    "Parmi tes projets, « {resolution} » mérite que tu y croies.",
    "Quand tu avanceras sur « {resolution} », prends le temps d'en être fier.",
    "Pour « {resolution} », chaque petit pas aura sa valeur.",
    "J'ai hâte de savoir où te mènera « {resolution} ».",
    "« {resolution} » peut être un très beau point de départ.",
    "Je t'encourage de tout cœur pour « {resolution} ».",
    "En lisant « {resolution} », on sent que tu as envie d'avancer.",
    "Garde « {resolution} » près de toi, même les jours plus lents.",
    "Que « {resolution} » t'apporte de la joie autant que des progrès.",
)

CLOSING_SUPPORT = (
    "Avance à ton rythme, sans te comparer.",
    "Si tu trébuches, tu pourras toujours recommencer.",
    "Tu as en toi plus de ressources que tu ne le crois.",
    "N'hésite pas à demander un coup de main quand il le faut.",
    "La patience sera une belle alliée.",
    "Fête aussi les petites victoires.",
    "Reste indulgent envers toi-même.",
    "Fais confiance à ta façon de faire.",
    "Un effort discret reste un vrai effort.",
    "Laisse-toi le temps d'apprendre en chemin.",
)

CLOSING_WISHES = (
    "Que 2027 t'offre la paix et de beaux sourires.",
    "Je te souhaite une année pleine de courage et de joie.",
    "Que les prochains mois te réservent de belles surprises.",
    "Bonne et heureuse année 2027 !",
    "Que cette année te ressemble et te rende heureux.",
    "Je te souhaite la santé, la confiance et de bons moments.",
    "Que chaque saison t'apporte une raison de sourire.",
    "Que tes efforts portent de beaux fruits cette année.",
    "Je te souhaite une année douce et lumineuse.",
    "Que 2027 ouvre devant toi de belles portes.",
)

def local_closing(first_name, resolutions, thanks_index, rng=RANDOM):
    """Mot de fin composé sur place, utilisé quand Gemini ne répond pas."""
    thanks = SPECIAL_CLOSINGS.get(normalize_name(first_name), GENERAL_CLOSINGS[thanks_index])
    resolution = rng.choice(resolutions).rstrip(" .!?")
    return " ".join((
        thanks,
        rng.choice(CLOSING_LINKS).format(resolution=resolution),
        rng.choice(CLOSING_SUPPORT),
        rng.choice(CLOSING_WISHES),
    ))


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


def clean_resolutions(values):
    if not isinstance(values, list) or not 5 <= len(values) <= 10:
        raise ValueError("Écris entre 5 et 10 résolutions.")
    return [
        clean_text(value, f"résolution {index}", 160)
        for index, value in enumerate(values, 1)
    ]


def resolution_category(value):
    normalized = normalize_name(value)
    for category, keywords in RESOLUTION_KEYWORDS.items():
        if any(normalize_name(keyword) in normalized for keyword in keywords):
            return category
    return "general"


def generate_message(first_name, last_name, resolutions, database, rng=RANDOM):
    first_name = clean_text(first_name, "prénom", 50)
    last_name = clean_text(last_name, "nom", 50)
    resolutions = clean_resolutions(resolutions)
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
        selected_animation = choose_animation(connection, rng)

        for _ in range(100):
            selection = (
                rng.randrange(len(OPENINGS)),
                rng.randrange(len(TRANSITIONS)),
                rng.randrange(len(ENCOURAGEMENTS)),
                rng.randrange(len(GENERAL_CLOSINGS)),
                rng.randrange(len(LONG_INTROS)),
            )
            card_selections = []
            for resolution in resolutions:
                category = resolution_category(resolution)
                suggestions = RESOLUTION_SUGGESTIONS[category]
                card_selections.append(
                    (
                        category,
                        rng.randrange(len(suggestions)),
                        rng.randrange(len(RESOLUTION_REFLECTIONS)),
                    )
                )
            signature_components = (selection, card_selections)
            signature = hashlib.sha256(
                json.dumps(signature_components, separators=(",", ":")).encode("ascii")
            ).hexdigest()
            cursor = connection.execute(
                "INSERT OR IGNORE INTO issued_variations VALUES (?)",
                (signature,),
            )
            if cursor.rowcount:
                break
        else:
            raise MessageLimitReached

    closing = local_closing(first_name, resolutions, selection[3], rng)

    opening = OPENINGS[selection[0]].format(first=first_name, last=last_name)
    transition = TRANSITIONS[selection[1]]
    encouragement = ENCOURAGEMENTS[selection[2]]
    long_intro = LONG_INTROS[selection[4]]
    cards = []
    message_parts = [
        opening,
        long_intro,
        f"{transition} voici les résolutions que tu as choisies :",
    ]
    for index, (resolution, selected) in enumerate(zip(resolutions, card_selections), 1):
        category, suggestion_index, reflection_index = selected
        suggestion = RESOLUTION_SUGGESTIONS[category][suggestion_index]
        reflection = RESOLUTION_REFLECTIONS[reflection_index]
        cards.append(
            {
                "resolution": resolution,
                "reflection": reflection,
                "suggestion": suggestion,
            }
        )
        message_parts.extend(
            (
                f"Résolution {index} : {resolution}",
                reflection,
                f"Une idée pour avancer : {suggestion}",
            )
        )
    message_parts.extend(
        (
            encouragement,
            closing,
            "Je te souhaite de prendre soin de toi, de croire en tes projets et de savourer "
            "les étapes qui t'en rapprochent. Si le chemin change, tu pourras toujours "
            "réajuster tes résolutions et recommencer avec la même valeur et le même courage.",
            "Avec toute mon amitié,\nHervé SEKAMANA",
        )
    )
    message = "\n\n".join(message_parts)
    return {
        "name": first_name,
        "intro": long_intro,
        "transition": transition,
        "resolutions": cards,
        "encouragement": encouragement,
        "ending": closing,
        "message": message,
        "animation": selected_animation,
    }


def combination_count():
    return (
        len(OPENINGS)
        * len(TRANSITIONS)
        * len(ENCOURAGEMENTS)
        * len(GENERAL_CLOSINGS)
    )
