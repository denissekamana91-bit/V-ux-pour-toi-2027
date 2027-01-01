# Quelques mots pour toi

Un nouveau petit site de vœux, au style sobre de lettre personnelle. La personne saisit son prénom et son nom, puis reçoit de 5 à 10 vœux suivis d'un mot d'encouragement.

Certains prénoms (Lydie, Lydia, Louange, Ephraïm, Glastone, G.E.K., Ornelia, Ornelle, Peace, Kimia, Manuel et Igor) reçoivent un mot de fin spécialement écrit. Les autres reçoivent l'un des mots de fin généraux.

Le site assemble ses vœux à partir d'une banque de phrases et conserve uniquement l'empreinte des combinaisons déjà générées, jamais les noms. Même en ne comptant que les combinaisons de cinq vœux, la banque permet bien plus de 60 000 suites différentes. Il n'y a pas de génération par IA : les mots sont écrits à l'avance et assemblés au hasard.

## Lancer localement

```bash
python3 app.py
```

Ouvrir ensuite <http://127.0.0.1:8000>.

## Déployer sur Render

1. Dans Render, choisir **New +** → **Blueprint**.
2. Connecter le dépôt GitHub contenant ce projet.
3. Vérifier la configuration `render.yaml` et le coût de l'instance Starter et du disque persistant avant de confirmer.
4. Après le déploiement, ouvrir l'adresse `.onrender.com` indiquée par Render.

Le disque persistant conserve la base des suites déjà envoyées.

## Tests

```bash
python3 -m unittest discover -s tests
```
