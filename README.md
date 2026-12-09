# D2R-IA

Bot local expérimental pour **Diablo II: Resurrected**, piloté uniquement à partir des pixels visibles à l'écran et de commandes clavier/souris standards. L'objectif actuel est un bot déterministe Python/OpenCV pour une Javazon Lightning Fury, sans apprentissage automatique ni accès interne au jeu.

**Règle technique non négociable :** aucune lecture mémoire, injection, DLL, interception réseau ou lecture des fichiers internes du jeu. La capture passe par MSS/OpenCV et les futures actions passeront par des entrées utilisateur classiques.

## Nouveau point d'entrée — observation visuelle

La nouvelle boucle d'observation seule est disponible :

```powershell
python -m d2r_agent.bot
```

Elle capture uniquement la fenêtre D2R au premier plan et affiche les images avec quelques métriques OpenCV. Elle n'envoie aucune action au jeu. Voir [le guide de démarrage rapide](docs/QUICKSTART_BOT.md).

## État du projet — V1.0

La V1.0 ajoute un premier cycle perception → état HUD → décision → action contrôlée :

- perception colorimétrique des zones de vie et de mana, à partir de régions (ROI) configurées par l'utilisateur ;
- estimation relative (pas une lecture exacte des orbes) et vérification de validité avant toute décision ;
- politique explicable de potion de vie / mana avec seuils et cooldown ;
- contrôleur clavier à liste blanche, limité aux touches configurées ;
- activation des inputs désactivée par défaut, confirmation interactive `ARM` requise ;
- aucune action si Diablo II n'est pas la fenêtre au premier plan ;
- tests unitaires du moteur de décision.

**Important :** cette V1 n'est pas encore un bot autonome complet. Elle ne reconnaît pas encore les monstres, les objets, les compétences, les immunités ou les zones. Elle ne déplace pas le personnage, n'attaque pas et ne clique pas. La première action contrôlée est l'appui ponctuel sur une touche de potion, après calibration et armement explicite.

## Architecture

```text
D2R-IA/
├── d2r_agent/
│   ├── agent.py        # boucle V1 supervisée (CLI)
│   ├── hud.py          # perception HUD par ROI et couleurs
│   ├── decision.py     # politique de potion et cooldown
│   ├── controller.py   # contrôleur clavier à liste blanche
│   ├── app.py          # interface de collecte V0.3
│   ├── observer.py     # capture écran MSS
│   ├── vision.py       # mesures visuelles générales
│   ├── focus.py        # vérification de la fenêtre D2R active
│   ├── input_recorder.py
│   ├── storage.py
│   └── config.py
├── tests/
│   └── test_decision.py
├── config.example.json
├── main.py
└── requirements.txt
```

## Installation (Windows 11)

Python 3.11 recommandé.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Lancer le collecteur historique

```powershell
python main.py
```

Le collecteur conserve les deux modes : « Observer seulement » et « Apprendre de mon gameplay ». En mode apprentissage, les images de la fenêtre du jeu sont enregistrées à 4 images/seconde par défaut ; toutes les pressions/relâchements de touches et tous les clics sont journalisés, et les mouvements de souris sont échantillonnés à 20 Hz. Les événements et images ne sont conservés que lorsque Diablo II est la fenêtre active. Les captures sont recadrées sur la fenêtre du jeu. Les données restent locales dans `data/`.

## Lancer l'agent V1

```powershell
python -m d2r_agent.agent
```

Au premier lancement, l'agent crée `data/agent_config.json`. Par défaut, les ROI HUD ne sont pas configurées et les actions sont désactivées : le programme reste donc en observation.

### 1. Calibrer les zones HUD

Dans `data/agent_config.json`, renseigne `health_roi` et `mana_roi`. Chaque ROI est un rectangle normalisé par rapport à la capture du moniteur :

- `x` et `y` : coin supérieur gauche entre `0` et `1` ;
- `width` et `height` : largeur et hauteur entre `0` et `1`.

Exemple de structure (les coordonnées ci-dessous sont fictives et doivent être calibrées sur ta résolution et ton interface) :

```json
{
  "health_roi": {"x": 0.02, "y": 0.78, "width": 0.15, "height": 0.20},
  "mana_roi": {"x": 0.83, "y": 0.78, "width": 0.15, "height": 0.20}
}
```

Les valeurs doivent couvrir les orbes sans englober trop d'éléments de décor. Le détecteur mesure la proportion de pixels rouges/bleus dans chaque zone ; il s'agit d'une estimation visuelle et non d'un pourcentage officiel du jeu. Si une zone n'est pas reconnue avec assez de pixels, aucune action ne sera déclenchée.

### 2. Vérifier en observation

Lance d'abord `python -m d2r_agent.agent` sans `--arm`. Vérifie les valeurs `Vie` et `Mana` dans plusieurs situations (orbes pleines, partiellement vides, après consommation de potion). Ajuste les ROI et `min_color_pixels` si nécessaire.

### 3. Configurer puis armer les potions

Dans la section `actions` :

- `enabled` : doit être mis à `true` pour autoriser la politique ;
- `health_threshold` / `mana_threshold` : seuils de déclenchement entre `0` et `1` ;
- `health_key` / `mana_key` : touches correspondant aux raccourcis de potions dans le jeu ;
- `allowed_keys` : liste blanche des seules touches que le contrôleur a le droit d'envoyer ;
- `cooldown_seconds` : délai minimal entre deux déclenchements du même type.

Quand les mesures sont validées et les raccourcis vérifiés, lance :

```powershell
python -m d2r_agent.agent --arm
```

L'agent demande de taper exactement `ARM`. Toute autre réponse laisse le programme en observation. `Ctrl+C` arrête la boucle. Ne l'arme pas avant d'avoir vérifié les zones et les touches en mode observation.

## Tests

```powershell
python -m unittest discover -s tests -v
```

Les tests couvrent les actions désactivées, les mesures incertaines, l'absence de calibration, les seuils et le cooldown. Ils ne remplacent pas un test réel sur la configuration Windows/Diablo II.

## Données et confidentialité

- `data/agent_config.json` : configuration locale et calibration HUD ;
- `data/observations.sqlite3` : observations horodatées et événements clavier/souris ;
- `data/samples/` : captures d'écran horodatées de la fenêtre du jeu.

Le mode « Apprendre de mon gameplay » constitue une collecte de démonstrations (imitation supervisée), pas un entraînement automatique en direct : le modèle ne modifie pas encore ses paramètres pendant que tu joues. Les captures et actions sont synchronisées par leurs horodatages pour permettre une phase d'entraînement ultérieure.

Les données runtime (configuration personnelle, captures et bases SQLite) restent locales et ignorées par Git. Les fichiers de connaissances versionnés (`data/builds/`, `data/areas/`) sont au contraire publiés dans le dépôt. Vérifie toujours le contenu de l'écran capturé avant de lancer une session.

## Reconnaissance visuelle depuis les screenshots

Le projet utilise uniquement la capture d'écran. Il ne lit pas les fichiers du jeu ni sa mémoire. Pour constituer un jeu d'images :

```powershell
python -m d2r_agent.dataset
```

F8 capture l'écran lorsque D2R est au premier plan ; Échap arrête la collecte. Le guide [docs/VISION_FROM_SCREENSHOTS.md](docs/VISION_FROM_SCREENSHOTS.md) explique l'annotation YOLO et l'entraînement d'un modèle local. L'inférence optionnelle est dans `d2r_agent/vision.py` et nécessite `pip install -r requirements-vision.txt`.

## Cerveau tactique Javazon (première étape)

Le premier moteur de décisions pratiques est ajouté dans `d2r_agent/tactics.py`. Il applique les priorités suivantes : survie, potions, Hit and Run, Lightning Fury sur les groupes, Charged Strike sur les cibles isolées/boss, butin intéressant puis exploration.

Cette politique est testée indépendamment de la capture d'écran. La reconnaissance visuelle des monstres, objets et chemins reste à brancher : l'agent n'est donc pas encore autonome en jeu. Voir [docs/PLAY_LOOP.md](docs/PLAY_LOOP.md).

Lancer les tests :

```powershell
python -m unittest discover -s tests -v
```

## Moteur de farming Javazon (première version)

Le dépôt contient un profil de build générique Lightning Fury Javazon et un classement explicable des zones :

```powershell
python -m d2r_agent.farming
python -m d2r_agent.farming --objective runes
python -m d2r_agent.farming --objective xp
python -m d2r_agent.farming --objective loot
python -m d2r_agent.farming --json
```

La base ne suppose aucun équipement, mercenaire, Sunder Charm, Infinity ou breakpoint particulier. Les scores de zones sont des heuristiques qualitatives de départ, pas des probabilités de drop ni des données live. Voir [docs/FARMING_ENGINE.md](docs/FARMING_ENGINE.md) et [docs/RESEARCH_D2R.md](docs/RESEARCH_D2R.md).

## Feuille de route

- [x] V0.1–V0.3 : capture, interface et collecte synchronisée des inputs
- [x] V1.0 : perception HUD calibrable, décisions de potions supervisées, garde-fous et tests
- [x] Première politique tactique : survie, potions, choix LF/CS, Hit and Run, butin/exploration (tests unitaires)
- [ ] Perception visuelle : reconnaître monstres, objets, joueur et zones à l'écran
- [ ] Contrôle de jeu : déplacement et compétences avec vérification du résultat
- [ ] Gestion du butin : ramassage, identification, inventaire et coffre
- [ ] Farming autonome : enchaîner plusieurs zones et reprendre après un retour en ville

## Licence

MIT — voir [LICENSE](LICENSE).
