# Résolutions pour 2027

Un site personnel à thème nocturne. La personne saisit son prénom et son nom séparément, puis écrit entre 5 et 10 résolutions qu'elle souhaite prendre. Chaque résolution devient une carte animée accompagnée d'une réflexion et d'une suggestion adaptée à son sujet. La lettre finale est plus développée, avec un encouragement et un mot personnel.

`texte.py` compose les réflexions et suggestions des résolutions. Le paragraphe personnel final est généré par Gemini côté serveur, à partir du prénom et des résolutions, avec des consignes spéciales pour Lydie, Lydia, Louange, Ephraïm, Glastone, G.E.K., Ornelia, Ornelle, Peace, Kimia, Manuel et Igor. Chaque carte apparaît avec sa propre animation décalée ; un trait lumineux relie ensuite les résolutions avant que la personne puisse ouvrir l'enveloppe contenant le mot final.

Le prénom et les résolutions sont envoyés à l'API Gemini de Google afin de générer le mot de fin ; le nom de famille n'est pas transmis. Ces données ne sont pas sauvegardées par le site. La base conserve uniquement des signatures de modèles et le choix d'animation précédent.

## Lancer localement

La clé Gemini est nécessaire pour créer une lettre. Dans ton terminal, définis `GEMINI_API_KEY` avec une clé obtenue dans Google AI Studio, par exemple `export GEMINI_API_KEY='ta-cle-api'`. Ne mets jamais cette clé dans les fichiers du projet ou dans Git. Le site choisit automatiquement un modèle Flash disponible. `GEMINI_MODEL` reste optionnelle : si le modèle indiqué n'existe plus, le serveur recherche un modèle Flash utilisable et bascule automatiquement dessus.

```bash
python3 app.py
```

Ouvrir ensuite <http://127.0.0.1:8000>.

## Déployer sur Render

1. Dans Render, choisir **New +** puis **Blueprint**.
2. Connecter ce dépôt GitHub.
3. Ajouter `GEMINI_API_KEY` comme variable d'environnement secrète du service Render, avec une clé Google AI Studio. Ne la publie pas dans le dépôt.
4. Vérifier la configuration `render.yaml` et le coût de l'instance Starter et du disque persistant avant de confirmer.
5. Après le déploiement, ouvrir l'adresse `.onrender.com` indiquée par Render.

Le disque persistant conserve les signatures de modèles et le dernier style d'animation afin de varier les lettres entre les visites. Render doit disposer de la variable secrète `GEMINI_API_KEY` pour que la génération du message final fonctionne. `GEMINI_MODEL` n'est pas nécessaire ; supprime cette variable si elle contient le nom d'un modèle qui n'est plus disponible.

## Tests

```bash
python3 -m unittest discover -s tests
```
