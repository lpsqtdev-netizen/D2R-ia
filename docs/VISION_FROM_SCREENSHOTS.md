# Reconnaissance visuelle à partir des screenshots

## Principe

D2R-IA comprend ce qui est visible à l'écran. Il ne lit pas les fichiers d'installation du jeu, sa mémoire, ses paquets réseau ou ses données internes. La reconnaissance est entraînée uniquement avec des captures d'écran prises pendant le jeu.

## 1. Capturer des images

Sous Windows, lance le jeu puis :

```powershell
python -m d2r_agent.dataset
```

- F8 enregistre une capture.
- Échap arrête la collecte.
- Une capture n'est enregistrée que si Diablo II est la fenêtre au premier plan.
- Les images restent dans `data/dataset/images/train` et ne sont pas publiées sur Git.

Prends des captures variées : combats avec peu et beaucoup de monstres, boss, objets au sol, ville, portails, inventaire ouvert, coffre et situations dangereuses.

## 2. Annoter les images

Utilise un outil d'annotation compatible YOLO (CVAT ou Label Studio, par exemple) et dessine des rectangles autour des éléments visibles. Commence avec ces classes :

- `monster` : monstre ordinaire ;
- `boss` : boss ou champion identifiable ;
- `item` : objet au sol ;
- `player` : personnage du joueur si visible ;
- `npc` : personnage non-joueur ;
- `portal` : portail ;
- `hazard` : danger visuel évident.

Les fichiers labels YOLO portent le même nom que l'image et sont placés dans `labels/train`. Sépare quelques images dans `images/val` et `labels/val`. Ne mélange pas des images presque identiques entre train et validation.

## 3. Entraîner un modèle local

Installe les dépendances optionnelles :

```powershell
pip install -r requirements-vision.txt
```

Copie `configs/d2r_dataset.example.yaml` vers `configs/d2r_dataset.yaml`, vérifie les chemins, puis lance :

```powershell
yolo detect train model=yolo11n.pt data=configs/d2r_dataset.yaml imgsz=960 epochs=60
```

Le poids initial est téléchargé par Ultralytics ; les exemples d'entraînement restent tes propres screenshots. Le modèle entraîné est enregistré dans `runs/detect/train/weights/best.pt`. Ne publie pas les captures ou poids sans le vouloir.

## 4. Inférence

`ScreenshotDetector` dans `d2r_agent/vision.py` charge un modèle local et renvoie des boîtes détectées avec leur classe et leur confiance. Il n'est pas encore branché aux commandes de gameplay.

Une absence de détection ne prouve pas qu'une zone est sûre : le moteur renvoie donc une confiance nulle quand il ne voit aucun objet. Il faudra mesurer les faux négatifs sur des captures de validation avant d'autoriser les décisions de déplacement ou de combat.

## Étape suivante

Après constitution d'un petit jeu de captures annotées, connecter les détections à la politique tactique, puis tester d'abord en mode observation. Les commandes de déplacement, attaque et ramassage ne seront activées qu'après validation de la reconnaissance.
