# D2R-IA

Bot local expérimental pour **Diablo II: Resurrected**, piloté uniquement à partir des pixels visibles à l'écran et, pour les étapes futures, par des entrées utilisateur standards.

## Interface Windows (recommandée)

Télécharge le dépôt, puis double-clique sur **INSTALLER_ET_LANCER.bat**. Le script crée l'environnement Python local, installe les dépendances et ouvre l'interface graphique.

Au lancement suivant, le même fichier relance directement l'application sans réinstaller les dépendances.

L'interface propose :
- un tableau de bord avec aperçu en direct de la fenêtre D2R ;
- démarrage et arrêt de l'observation ;
- calibration des zones de vie et de mana en dessinant des rectangles à la souris ;
- affichage des estimations HUD et de l'état de détection de la fenêtre ;
- une page d'aide et de diagnostic.

**Cette interface est en observation uniquement : elle n'envoie aucune touche ni aucun clic au jeu.** La calibration est stockée localement dans `data/agent_config.json`.

## Installation manuelle (optionnelle)

Python 3.11 (64 bits) recommandé :

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m d2r_agent.app
```

## État du projet

Le projet comprend également une première politique déterministe de potions, des tests unitaires et un moteur de classement de zones de farming. La reconnaissance des monstres, des objets, la navigation et le farming autonome restent à développer.

## Contraintes techniques

- Pas de lecture mémoire du processus.
- Pas d'injection, DLL ou interception réseau.
- Pas de lecture des fichiers internes du jeu.
- Pas d'actions de jeu dans cette version de l'interface.
- Les données de calibration restent locales et ne sont pas publiées.
