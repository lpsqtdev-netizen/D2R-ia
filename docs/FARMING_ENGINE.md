# Farming engine — première implémentation

## Objectif

Cette version implémente le premier moteur de classement pour le profil générique Amazon Lightning Fury Javazon. Elle ne demande pas l'équipement du personnage et n'en invente aucun. Les données décrivent le rôle des compétences et des compatibilités qualitatives de zones.

## Utilisation

Depuis la racine du dépôt :

```powershell
python -m d2r_agent.farming
python -m d2r_agent.farming --objective runes
python -m d2r_agent.farming --objective xp
python -m d2r_agent.farming --objective loot
python -m d2r_agent.farming --json
python -m unittest discover -s tests -v
```

## Modèle de compétences

- Lightning Fury : nettoyage de groupes, valeur élevée avec densité et pierce.
- Charged Strike : cible unique / boss.
- Pierce : support de traversée et de répétition des impacts.
- Lightning Bolt / Power Strike / Lightning Strike : compétences de synergie selon le build guide.
- Valkyrie / Decoy / Slow Missiles : outils défensifs situationnels.
- Jab : solution physique de secours, non présumée suffisante contre toute immunité.

Aucun niveau de compétence, breakpoint, dégâts, équipement, Infinity, Sunder Charm ou résistance du personnage n'est supposé.

## Modèle de score

Le moteur calcule un score explicable à partir de facteurs qualitatifs 1–5 :
- densité de monstres ;
- compatibilité générale avec les dégâts foudre ;
- rendement général / runes / XP selon l'objectif ;
- facilité d'accès ;
- danger (pénalité) ;
- confiance dans les données.

Le score n'est pas une probabilité de drop, ni une mesure de temps de run. Les notes sont des heuristiques initiales à calibrer avec des données de jeu réelles. Chaque zone fournit une explication et une mise en garde.

## Zones de départ

Secret Cow Level, Arcane Sanctuary, The Pit, Chaos Sanctuary, Worldstone Keep / Throne, Lower Kurast et Pindleskin. Les immunités des monstres individuels, affixes de champions/uniques et Terror Zone active doivent être confirmés en jeu ou depuis une base de données du patch exact. Les évaluations ne signifient pas que chaque pack est garanti non immunisé.

## Sources

- Maxroll Javazon: https://maxroll.gg/d2/guides/lightning-fury-amazon-guide
- Icy Veins farming overview: https://www.icy-veins.com/d2/farming-overview-and-guides
- Wowhead farming areas: https://www.wowhead.com/diablo-2/guide/best-farming-run-locations
- DiabloBytes Lightning Javazon guide: https://www.diablobytes.com/d2-resurrected/builds/lightning-javazon/

## Limites / suite

La prochaine itération doit remplacer les scores qualitatifs par des données exactes et versionnées : tables des monstres, résistances, area levels, terror zone rules et drop tables. Elle doit également apprendre les temps de run observés et laisser le joueur choisir l'objectif de farm. Aucun input au jeu n'est déclenché par ce module.
