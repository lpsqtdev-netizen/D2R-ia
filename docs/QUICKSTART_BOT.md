# Guide de test — interface graphique D2R-IA

## Lancement simple (Windows)

1. Télécharge la branche `development/javazon-farming-engine` depuis GitHub (Code → Download ZIP), puis décompresse-la.
2. Installe Python 3.11 en 64 bits si ce n'est pas déjà fait.
3. Double-clique sur `INSTALLER_ET_LANCER.bat`.
4. Au premier lancement, le script crée l'environnement Python et installe les bibliothèques. L'interface s'ouvre ensuite.
5. Pour les lancements suivants, double-clique à nouveau sur le même fichier.

## Utilisation

- **Tableau de bord** : démarre/arrête l'observation, visualise la fenêtre du jeu et les estimations vie/mana.
- **Calibration HUD** : sélectionne « orbe de vie », trace un rectangle autour de sa partie colorée, puis fais la même chose pour le mana.
- **Aide & diagnostic** : parcours de test et conseils si le jeu n'est pas détecté ou si une mesure reste indisponible.

Laisse Diablo II: Resurrected ouvert en mode fenêtré ou sans bordure. L'interface peut rester visible par-dessus le jeu : place-la dans un coin qui ne masque pas les orbes. L'image capturée correspond aux pixels visibles du bureau ; toute fenêtre qui recouvre une partie du jeu apparaîtra donc aussi dans l'aperçu. Pour une capture sans recouvrement, utilise un second écran.

La calibration est conservée dans `data/agent_config.json`.

## Sécurité et limites

Cette interface est un outil de test en observation seule. Elle n'envoie aucune touche ni aucun clic, ne lit pas la mémoire du jeu et n'utilise ni injection, ni DLL, ni accès aux fichiers internes.

Elle mesure seulement la couleur dans les zones HUD que tu as sélectionnées. Elle ne reconnaît pas encore les monstres ou les objets et ne joue pas automatiquement.
