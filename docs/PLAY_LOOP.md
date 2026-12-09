# Boucle de jeu — Javazon

Le but du projet est un agent qui joue une Javazon Lightning Fury de façon simple :
survivre, éliminer les groupes, décrocher quand les ennemis arrivent au contact,
récupérer le butin utile et enchaîner les zones.

## Ordre de décision

1. **Fiabilité** — si la scène est mal reconnue, ne rien faire.
2. **Survie** — décrocher en danger critique, puis utiliser une potion si la vie est basse.
3. **Ressources** — potion de mana si le mana est bas pendant un combat.
4. **Combat** — Charged Strike sur une cible isolée ou un boss ; Lightning Fury sur les groupes.
5. **Hit and Run** — se repositionner si les ennemis sont trop proches et attaquent.
6. **Butin** — ramasser seulement si le score de l'objet dépasse le seuil.
7. **Exploration** — continuer quand la zone est calme.

## Code

La politique est dans `d2r_agent/tactics.py`. Elle reçoit un `CombatSnapshot` normalisé et renvoie une seule décision.
Elle est indépendante de la capture d'écran, ce qui permet de tester les décisions sans risquer d'envoyer des inputs au jeu.

## Limite actuelle

La reconnaissance des monstres, des immunités, des objets et des chemins n'est pas encore implémentée.
Le moteur tactique est prêt à recevoir ces observations, mais **ce commit ne prétend pas rendre le personnage autonome**.
L'étape suivante est la perception visuelle et son branchement au contrôleur, en commençant par des signaux fiables avant d'autoriser les actions.
Les actions de jeu restent désactivées par défaut et doivent rester protégées par la vérification de fenêtre active et l'armement explicite.
