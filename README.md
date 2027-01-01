# Quelques mots pour toi

Un site de vœux personnel, en thème nocturne. La personne saisit son nom, écrit elle-même entre 5 et 10 souhaits et reçoit une lettre composée autour de ses mots, avec un encouragement final et une animation parmi huit styles.

Le module `texte.py` assemble les textes avec 160 000 combinaisons de formulations, auxquelles s'ajoutent les souhaits propres à chaque personne. Des prénoms spéciaux déclenchent un mot de fin personnalisé : Lydie, Lydia, Louange, Ephraïm, Glastone, G.E.K., Ornelia, Ornelle, Peace, Kimia, Manuel ou Igor. Il n'y a pas d'IA générative : les formulations de liaison sont écrites à l'avance et les souhaits viennent de la personne.

Le serveur ne sauvegarde ni les noms ni les souhaits saisis. SQLite conserve uniquement l'empreinte des combinaisons de formulations déjà servies et la dernière animation choisie, pour éviter de répéter la composition et l'animation au visiteur suivant.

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

Le disque persistant garde l'historique des combinaisons et des animations entre les redémarrages.

## Tests

```bash
python3 -m unittest discover -s tests
```
