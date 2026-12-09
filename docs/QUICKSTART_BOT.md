# Démarrage rapide — bot visuel D2R

## Objectif de cette première étape

Lancer un observateur local qui récupère les pixels de la fenêtre Diablo II:
Resurrected lorsqu'elle est au premier plan, puis affiche la capture et quelques
mesures OpenCV. Cette étape valide la capture avant d'autoriser la moindre action.

**Ce mode n'envoie aucune touche et aucun clic au jeu.** Il ne lit ni la mémoire
du processus, ni les fichiers du jeu, et n'utilise ni injection, ni DLL, ni réseau.

## Installation (Windows)

Python 3.11 est recommandé.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Lancer l'observation

Démarre D2R en mode fenêtré ou sans bordure, puis place le jeu au premier plan.
Dans le dossier du projet :

```powershell
python -m d2r_agent.bot
```

Options disponibles :

```powershell
python -m d2r_agent.bot --fps 5
python -m d2r_agent.bot --fps 10 --preview-scale 0.75
```

Appuie sur Q ou Échap dans la fenêtre de prévisualisation pour quitter.
Si le jeu n'est pas au premier plan, le programme affiche un écran d'attente et
n'effectue pas de capture d'une autre application.

## Ce que cette étape valide

- détection de la fenêtre D2R active ;
- capture de son rectangle à l'écran avec MSS ;
- affichage OpenCV de l'image réellement observée ;
- mesure basique des changements entre deux images.

Les mesures ne reconnaissent pas encore les monstres, les objets ou les chemins.
La prochaine étape consiste à ajouter des détecteurs visuels déterministes et
calibrables, puis à afficher leurs résultats sans activer les commandes.

## Sécurité et limites

Le programme est volontairement en observation seule. Ne pas considérer les
mesures de changement d'image comme une détection d'ennemi ou comme une preuve
qu'une zone est sûre. Les actions de jeu ne seront ajoutées qu'après validation
de la capture et avec un mode test désactivé par défaut.
