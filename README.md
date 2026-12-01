# D2R-IA

Agent local expérimental pour **Diablo II: Resurrected** : observation du gameplay, collecte synchronisée des images et des inputs, puis apprentissage progressif de comportements.

> État actuel : **V0.3 — collecteur d'observations et d'inputs**. Ce projet ne pilote pas encore le personnage et ne déduit pas encore automatiquement une stratégie.

## Objectifs
- Fonctionner localement sous Windows 11, sans API cloud ni abonnement.
- Observer le jeu en 1920×1080.
- Enregistrer des échantillons d'écran et les événements clavier/souris pendant les sessions d'apprentissage.
- Construire ensuite un modèle situation → action → résultat, plutôt qu'une macro qui rejoue une séquence fixe.
- Garder les données de gameplay sur la machine de l'utilisateur.

## Matériel de développement visé
Configuration initiale : Intel Core i7-7700K, NVIDIA GTX 1080 (8 Go), 32 Go RAM, Windows 11.

## Version actuelle : V0.3
- Capture d'écran avec MSS (5 FPS par défaut).
- Mesures visuelles de base avec OpenCV.
- Échantillonnage JPG (1 image/seconde en mode apprentissage).
- Enregistrement des événements clavier down/up, clics, molette et mouvements de souris échantillonnés à 10 Hz.
- Enregistrement des inputs seulement lorsque la fenêtre active est reconnue comme Diablo II (titre contenant « Diablo II » ou processus `D2R.exe`).
- Horodatage commun des observations et événements dans SQLite.
- Coordonnées souris converties en coordonnées relatives à la fenêtre du jeu.
- Interface Windows avec deux modes : « Observer seulement » et « Apprendre de mon gameplay ».

## Limites connues
- La vision ne reconnaît pas encore les monstres, objets, compétences, vie ou mana.
- Le programme collecte des données ; il ne réalise pas encore d'apprentissage comportemental automatique.
- Il ne rejoue pas les inputs et n'envoie aucune commande au jeu.
- La capture observe le moniteur sélectionné dans MSS, pas seulement la fenêtre du jeu. Masquer les informations privées avant de démarrer.

## Installation (Windows 11)
Python 3.11 recommandé.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python main.py
```

Si PowerShell bloque l'activation :

```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

## Utilisation
1. Lancer Diablo II: Resurrected en 1920×1080.
2. Fermer ou masquer les fenêtres contenant des informations privées sur l'écran capturé.
3. Lancer `python main.py`.
4. Choisir **Observer seulement** ou **Apprendre de mon gameplay**.
5. Pour l'apprentissage, confirmer l'enregistrement des inputs et jouer normalement.
6. Arrêter la session avec le bouton prévu.

Les hooks clavier/souris sont actifs pendant une session d'apprentissage, mais les événements ne sont sauvegardés que lorsque Diablo II est la fenêtre au premier plan. Les événements hors jeu sont ignorés.

## Données locales
- `data/observations.sqlite3` : observations et événements horodatés.
- `data/samples/` : images d'apprentissage.
- Ces dossiers sont ignorés par Git afin de ne pas publier les captures ou données personnelles.

## Structure
```text
D2R-ia/
├── d2r_agent/
│   ├── app.py
│   ├── config.py
│   ├── focus.py
│   ├── input_recorder.py
│   ├── observer.py
│   ├── storage.py
│   └── vision.py
├── main.py
├── requirements.txt
└── README.md
```

## Feuille de route
- [x] V0.1 : capture et mesures visuelles de base
- [x] V0.2 : interface et échantillonnage d'images
- [x] V0.3 : collecte synchronisée des inputs
- [ ] V0.4 : reconnaissance du HUD, monstres et objets
- [ ] V0.5 : segmentation des situations et apprentissage situation-action-résultat
- [ ] V0.6 : évaluation des stratégies apprises en mode supervisé
- [ ] V1.0 : prise de décision autonome avec validation et garde-fous

## Confidentialité
Ne jamais committer `data/`, captures d'écran, bases SQLite, fichiers de configuration personnels ou journaux de session. Les données de jeu doivent rester locales.

## Licence
MIT — voir [LICENSE](LICENSE).
