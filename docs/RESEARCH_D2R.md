# Base de connaissances D2R — recherche pour D2R-IA

Date de recherche : 3 décembre 2026  
Périmètre initial : Diablo II: Resurrected, personnage de référence Amazon Javazon niveau 90 (Lightning Fury / Charged Strike).  
But : fournir à l'agent des données structurées et vérifiables pour comprendre le jeu, estimer les situations et choisir des objectifs de farming. Ce document est une spécification de recherche, pas une autorisation d'automatiser le gameplay.

## 1. Sources de référence et hiérarchie

Les sources ne doivent pas être considérées comme équivalentes :

1. **Données extraites des tables du jeu / références techniques versionnées** : priorité pour les valeurs exactes (skills, monstres, zones, résistances, niveaux, drops). La base d2r.org annonce utiliser les tables du build 3.4.95032 (Reign of the Warlock), avec pages de règles, données et méthodologie.
2. **Blizzard** : priorité pour les changements officiels, les règles de saison, Terror Zones et notes de patch.
3. **Maxroll** : référence de build et de stratégie (choix des compétences, équipement, breakpoints, variantes et parcours de farm). Guide Javazon repéré : https://maxroll.gg/d2/guides/lightning-fury-amazon-guide. L'accès direct au guide n'a pas été possible pendant cette recherche ; ne pas inventer des valeurs manquantes.
4. **The Amazon Basin Wiki** : règles historiques détaillées et explications des interactions du moteur ; croiser avec les données D2R récentes lorsqu'il y a divergence.
5. **Bases communautaires secondaires** (D2RDrops, diablo2.io, Wowhead, Icy Veins) : vérification croisée, jamais source unique pour une mécanique sensible à un patch.

### Sources consultées

- d2r.org — base de données du jeu : https://d2r.org/data
- d2r.org — mécaniques : https://d2r.org/mechanics
- d2r.org — niveau des monstres et des zones : https://d2r.org/mechanics/monster-level-and-area-level
- d2r.org — mécanique de Lightning Fury : https://d2r.org/mechanics/lightning-fury
- d2r.org — filtre d'immunités : https://d2r.org/tools/immunities
- d2r.org — suivi des Terror Zones : https://d2r.org/trackers/terror-zones
- d2r.org — sources et méthodologie : https://d2r.org/data/sources
- Maxroll — Lightning Fury Amazon : https://maxroll.gg/d2/guides/lightning-fury-amazon-guide
- Amazon Basin — compétences : https://www.theamazonbasin.com/wiki/index.php/Skill
- Blizzard — annonce et fonctionnement historique des Terror Zones : https://news.blizzard.com/en-us/article/23827590/diablo-ii-resurrected-ladder-season-two-has-concluded
- D2RDrops — wiki / données items, zones, monstres : https://d2rdrops.com/wiki/
- Wowhead — lieux de farming : https://www.wowhead.com/diablo-2/guide/best-farming-run-locations

**Avertissement version :** les pages Blizzard historiques sur les Terror Zones décrivent les règles de leur patch d'origine. Les changements plus récents de Reign of the Warlock doivent primer. La base d2r.org indique le build 3.4.95032 et un cycle des zones terrorisées de 30 minutes. Ne pas coder les anciennes règles d'une heure comme constantes.

## 2. Modèle de connaissance nécessaire

L'agent doit maintenir une base locale versionnée, et non coder en dur des listes dans la logique de décision.

### Entités à représenter

- `GameVersion` : patch/build, saison, mode online/offline, date de mise à jour des données.
- `Class`, `Skill`, `SkillSynergy` : classe, arbre, prérequis, dégâts, élément, coût en mana, synergies et niveaux.
- `CharacterProfile` : classe, niveau, difficulté, build, compétences équipées, stats et résistances estimées.
- `Item`, `BaseItem`, `Affix`, `Runeword`, `Rune`, `Consumable` : type, restrictions, attributs, niveau requis, sockets, propriétés et compatibilité.
- `Monster` : famille, variantes, niveau, vie, défense, dégâts, résistances par difficulté, immunités et affixes.
- `Area` : acte, waypoint, niveau par difficulté, monstres possibles, densité, packs uniques, coffres et sorties.
- `TerrorZoneState` : zone actuelle, fenêtre temporelle, niveau du créateur, difficulté, niveaux monstres et règles du patch.
- `DropTarget` : objet/rune recherché, treasure class, monstres/zones éligibles, probabilité documentée, hypothèses.
- `Observation` : capture horodatée, résolution, HUD détecté, carte/zone probable, confiance.
- `Decision` / `Outcome` : objectif choisi, raison, action approuvée, résultat observé, coût en temps, mort/potion/loot.

Chaque valeur issue du jeu doit porter sa source, version, date d'import et niveau de confiance. Les valeurs calculées doivent garder la formule et les entrées utilisées.

## 3. Règles de combat et perception

### Dégâts et immunités

- Le type de dégâts d'une compétence doit être connu (foudre, feu, froid, poison, physique, magique).
- Pour les dégâts élémentaires, l'évaluation doit tenir compte des dégâts de compétence, bonus de dégâts, maîtrise, réduction de résistance/pierce, résistance du monstre et absorption.
- Une immunité ne doit jamais être supposée cassée sans calculer la mécanique de réduction correspondante et les limites spécifiques du jeu.
- Le filtre d'immunités d2r.org classe les zones à partir de leurs listes de monstres et résistances ; sa documentation précise que les modificateurs aléatoires champions/uniques et les superuniques ne sont pas inclus dans le mix moyen. L'agent devra donc conserver une incertitude sur les packs réels.
- Détecter un monstre à l'écran n'est pas équivalent à connaître sa résistance : la vision peut reconnaître sa famille, puis interroger la base locale.

### Lightning Fury / Javazon

Pour le profil de référence :
- Lightning Fury est l'attaque de zone principale ; la densité et les alignements de monstres sont des facteurs majeurs.
- Charged Strike est la compétence de référence pour les cibles uniques et boss.
- Pierce augmente la valeur de Lightning Fury sur les lignes de monstres ; l'équipement (ex. Razortail) peut modifier fortement le résultat.
- Les immunités foudre sont une contrainte structurante. Les zones ne doivent pas être classées uniquement sur le niveau ou le loot : il faut pondérer densité, proportion d'immunités, danger et vitesse de déplacement.
- Slow Missiles, Decoy et Valkyrie sont des outils défensifs/contrôle de l'Amazon à reconnaître comme options du build, sans les déclencher tant que leur usage n'est pas modélisé et testé.
- Ne pas considérer les chiffres de breakpoints d'un guide comme universels : IAS dépend de l'arme et de la configuration ; FCR s'applique au téléport et aux animations de cast, pas à l'animation de lancer de javelot.

La documentation communautaire consultée donne des cibles de breakpoints Javazon différentes selon l'équipement et le contexte. Le moteur doit calculer les breakpoints depuis l'arme, les modificateurs et la classe, ou demander la configuration exacte ; ne pas utiliser une constante unique.

## 4. Zones, niveaux et farming

La base de données de jeu répertorie les zones, les niveaux, les monstres, leurs résistances et les Terror Zones. La mécanique de niveau des monstres est centrale :

- En Nightmare/Hell, un monstre ordinaire prend généralement le niveau de la zone ; les boss ont des règles propres.
- Champions et uniques ont des bonus de niveau par rapport au monstre de base.
- Le niveau du monstre influence vie, défense, attaque, dégâts, expérience et niveau d'objet des drops.
- Une Terror Zone modifie les niveaux selon le patch et le niveau du créateur ; les règles et plafonds sont versionnés.
- Les zones doivent être évaluées séparément pour XP, runes, bases, objets uniques/sets et sécurité. Un score global unique masquerait les compromis.

### Zones à tester pour Javazon

La littérature de build identifie notamment :
- Secret Cow Level : très forte densité, particulièrement adapté à Lightning Fury ; le profil de monstres doit néanmoins être validé par difficulté et patch.
- Arcane Sanctuary : les spectres peuvent être intéressants pour les runes et charms ; contrôler les types de monstres et le risque de tomber dans le vide.
- The Pit : zone de haut niveau, mais certaines familles peuvent être immunisées à la foudre ; vérifier les monstres générés et la Terror Zone actuelle.
- Worldstone Keep / Throne of Destruction / Baal : intérêt XP et boss ; les immunités, les Souls et les packs dangereux peuvent réduire la rentabilité.
- Chaos Sanctuary : à comparer selon immunités, densité et résistance du personnage.
- Autres zones terrorisées : recalculer la recommandation pour la rotation réelle et le patch, ne pas s'en tenir à une tier list fixe.

Ces zones sont des candidates à l'évaluation, pas un ordre de farm universel.

## 5. Score de zone recommandé

Calculer un score multi-critères et afficher les composantes, plutôt qu'une note opaque :

- `clear_speed_estimate` : vitesse de nettoyage estimée à partir du type de dégâts, immunités, densité et équipement.
- `immune_share` : part estimée des monstres immunisés au type de dégâts principal ; afficher aussi la liste des familles bloquantes.
- `danger_score` : dégâts attendus, attaques à distance, contrôle, densité et résistances du personnage.
- `xp_value` : niveau des monstres et pénalité d'écart de niveau.
- `loot_value` : cibles recherchées et éligibilité de drop, sans prétendre prédire le drop individuel.
- `travel_cost` : distance depuis waypoint, nombre d'écrans/chargements et complexité de navigation.
- `confidence` : qualité de l'identification de la zone, des monstres et de la version des données.

Le profil utilisateur doit préciser l'objectif du moment : XP, runes, bases, MF/uniques, charme, ou farming général. La recommandation doit pouvoir changer avec cet objectif.

## 6. Perception visuelle : ce qu'il faut réellement reconnaître

### HUD
- Orbes vie/mana : ROI calibrées par résolution/UI scale, mais privilégier une estimation de remplissage géométrique plutôt qu'un simple ratio de pixels rouges/bleus.
- Icônes de compétences assignées et cooldowns/états si visibles.
- Icônes de buffs, debuffs, mercenaire et potions.
- Texte de zone, difficulté et notification de Terror Zone.
- Barre d'expérience et niveau lorsque visible.
- Indicateurs de mort, écran de chargement, inventaire, carte et menu.

### Monde
- Familles de monstres et silhouettes ; distinction normal/champion/unique quand le marqueur visuel est suffisamment clair.
- Barres de vie, nom et modificateurs des élites quand visibles.
- Objets au sol à partir des labels du loot filter, avec OCR et validation visuelle.
- Portails, waypoints, portes, escaliers, sorties et obstacles.
- Mini-carte/carte complète et position approximative du personnage.

### Confiance et abstention
- Chaque détection doit fournir classe, boîte englobante, timestamp et confiance.
- Si l'image est floue, masquée, en transition ou ambiguë : ne pas agir.
- Ne jamais inférer une immunité uniquement depuis la couleur ou la barre de vie.
- Un OCR incorrect ne doit pas déclencher une action.
- Demander un nouvel échantillon avant toute action risquée.

## 7. Données à collecter ensuite

1. Exporter les données de référence versionnées : compétences/synergies, monstres/résistances, zones/niveaux, items/runewords, breakpoints et Terror Zones.
2. Construire un importeur qui stocke les sources et empreintes des fichiers.
3. Ajouter une base de scénarios d'images annotées : HUD, monstres, labels d'objets, carte, menus.
4. Collecter des sessions d'observation où l'utilisateur joue normalement, puis annoter les événements importants.
5. Comparer les prédictions de l'agent à la vérité observée avant d'autoriser une action.
6. Mesurer les temps de run et les résultats réels pour apprendre la rentabilité par zone.

## 8. Priorités de développement

- P0 : rendre le profil de personnage configurable (classe, niveau, difficulté, skills, dégâts, équipement, mercenaire, résistances, objectifs).
- P0 : importer les tables de jeu et leurs versions, plutôt que maintenir des listes manuelles.
- P0 : construire un évaluateur de zones et d'immunités basé sur les monstres réellement possibles.
- P1 : remplacer le ratio de pixels HUD par une segmentation/calibration robuste, avec score de confiance.
- P1 : classifier les écrans et les zones, OCR contrôlé pour le texte.
- P1 : détecter les familles de monstres et les élites, puis lier les classes aux données locales.
- P2 : apprendre les durées de run, les erreurs, les morts, les potions consommées et le rendement réel.
- P2 : toute automatisation future reste derrière une interface d'approbation, une liste blanche d'actions et un arrêt d'urgence.

## 9. Points qui ne doivent pas être supposés

- Les guides de build ne remplacent pas les tables du patch courant.
- Une zone « niveau 85 » n'est pas automatiquement bonne pour tous les builds.
- Une zone recommandée pour une Javazon sans Infinity peut être mauvaise avec un équipement différent, et inversement.
- La présence d'un Sunder Charm ou de Conviction change le traitement des immunités ; l'effet exact doit être calculé.
- Le nombre de joueurs, le mode online/offline, la difficulté et la Terror Zone changent l'évaluation.
- Une bonne zone de farm pour les objets n'est pas nécessairement la meilleure pour XP.
- Les rotations de Terror Zones et les règles de la dernière extension sont susceptibles de changer ; importer la version courante à chaque mise à jour.

## 10. Références de recherche

- Maxroll Javazon guide : https://maxroll.gg/d2/guides/lightning-fury-amazon-guide
- D2R mechanics and data : https://d2r.org/mechanics
- D2R database : https://d2r.org/data
- Monster and area levels : https://d2r.org/mechanics/monster-level-and-area-level
- Lightning Fury mechanics : https://d2r.org/mechanics/lightning-fury
- Immunity Finder : https://d2r.org/tools/immunities
- Terror Zone tracker : https://d2r.org/trackers/terror-zones
- Amazon Basin skill rules : https://www.theamazonbasin.com/wiki/index.php/Skill
- D2RDrops wiki : https://d2rdrops.com/wiki/
- Blizzard Terror Zone announcement (historical rules) : https://news.blizzard.com/en-us/article/23827590/diablo-ii-resurrected-ladder-season-two-has-concluded
- Wowhead farming guide : https://www.wowhead.com/diablo-2/guide/best-farming-run-locations
