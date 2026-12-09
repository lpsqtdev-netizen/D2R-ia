# Démarrage rapide — D2R-IA

## 1. Installation (Windows 10/11)

Installe Python 3.11 (64 bits), coche l'ajout de Python au PATH, puis ouvre PowerShell dans le dossier du dépôt :

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Si PowerShell bloque l'activation de l'environnement, utilise cette commande pour la session en cours :

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## 2. Vérifier la capture seule (aucune touche envoyée)

Lance Diablo II: Resurrected en mode fenêtré ou sans bordure. Place le jeu au premier plan, puis :

```powershell
python -m d2r_agent.bot
```

La fenêtre de prévisualisation doit montrer le jeu. Q ou Échap ferme l'observateur. Cette commande n'envoie aucune touche au jeu.

## 3. Calibrer les orbes

Toujours avec D2R au premier plan :

```powershell
python -m d2r_agent.agent --calibrate
```

Une image de la fenêtre du jeu s'ouvre. Sélectionne à la souris la zone colorée de l'orbe de vie, valide avec Entrée, puis fais la même chose pour le mana. Échap annule une sélection. La calibration est sauvegardée dans `data/agent_config.json`.

Conseils :
- sélectionne la zone intérieure colorée de l'orbe, sans le cadre décoratif ;
- évite d'inclure les chiffres, les boutons ou le décor ;
- garde la même résolution et la même disposition HUD après calibration.

## 4. Tester les mesures en mode observation

```powershell
python -m d2r_agent.agent
```

Le terminal affiche les estimations de vie et de mana. Fais varier les orbes (sans te mettre en danger) et vérifie que les valeurs suivent leur remplissage. Si une valeur reste `n/a`, recommence la calibration. La capture est limitée au rectangle de la fenêtre D2R lorsqu'elle est au premier plan.

Arrêt : Ctrl+C dans le terminal.

## 5. Tests automatiques hors jeu

```powershell
python -m unittest discover -s tests -v
```

Ces tests valident la logique de décision, pas la reconnaissance réelle de ton HUD.

## Sécurité — ne pas activer les commandes pour ce premier essai

Les actions sont désactivées par défaut. **Ne lance pas `--arm` pour ce premier test.** La calibration et le mode observation ne pressent aucune touche et ne cliquent pas dans le jeu.

Le moteur actuel sait uniquement estimer les orbes et tester la politique de potions. Il ne reconnaît pas encore les monstres, ne lance pas Lightning Fury ou Charged Strike et ne fait pas de farming autonome. Aucune lecture mémoire, injection, DLL ou accès aux fichiers internes du jeu n'est utilisé.
