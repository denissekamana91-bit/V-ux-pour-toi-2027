# Résolutions pour 2027

Un site personnel à thème nocturne. La personne saisit son prénom et son nom séparément, puis écrit entre 5 et 10 résolutions qu'elle souhaite prendre. Chaque résolution devient une carte animée accompagnée d'une réflexion et d'une suggestion adaptée à son sujet. La lettre finale est plus développée, avec un encouragement et un mot personnel.

`texte.py` compose le message à partir des résolutions rédigées par la personne et d'une bibliothèque de formulations. `animation.py` attribue à chaque visiteur une séquence de cartes et une animation de fin différentes de celles de la visite précédente. L'écran d'accueil accueille la personne avec un feu d'artifice en arrière-plan. Les prénoms spéciaux déclenchent toujours les mots de fin dédiés : Lydie, Lydia, Louange, Ephraïm, Glastone, G.E.K., Ornelia, Ornelle, Peace, Kimia, Manuel et Igor.

Il n'y a pas d'IA générative : les suggestions et les textes d'accompagnement sont écrits à l'avance et assemblés autour des résolutions de la personne. Le serveur ne sauvegarde ni les noms ni les résolutions ; la base ne conserve que des signatures de modèles et le choix d'animation précédent.

## Lancer localement

```bash
python3 app.py
```

Ouvrir ensuite <http://127.0.0.1:8000>.

## Déployer sur Render

1. Dans Render, choisir **New +** puis **Blueprint**.
2. Connecter ce dépôt GitHub.
3. Vérifier la configuration `render.yaml` et le coût de l'instance Starter et du disque persistant avant de confirmer.
4. Après le déploiement, ouvrir l'adresse `.onrender.com` indiquée par Render.

Le disque persistant conserve les signatures de modèles et le dernier style d'animation afin de varier les lettres entre les visites.

## Tests

```bash
python3 -m unittest discover -s tests
```
