# Images et poids du TP03

Le détecteur YuNet localise des visages. Le fichier fourni contient les poids
préentraînés FP32 de mars 2023. Tous les exercices peuvent être rejoués hors
ligne après l’installation des dépendances Python.

| Fichier ou groupe | Origine et usage |
| --- | --- |
| `yunet-2023mar.onnx` | [OpenCV Zoo, version épinglée](https://github.com/opencv/opencv_zoo/tree/48b10fa505aeb51fbd127fc60a5c660040e823b7/models/face_detection_yunet). Poids sous [licence MIT](LICENSE-YuNet.txt). |
| `cal-1` à `cal-6` | Cinq compositions du portrait d’Eileen Collins (NASA) fourni par [scikit-image](https://scikit-image.org/docs/stable/api/skimage.data.html#skimage.data.astronaut) et un fond synthétique. Seuls leurs pixels servent à la calibration. |
| Portraits de validation | Portrait officiel de Grace Hopper, US Navy, via [Matplotlib](https://github.com/matplotlib/matplotlib/blob/main/lib/matplotlib/mpl-data/sample_data/grace_hopper.jpg). Portrait d’Abraham Lincoln par Alexander Gardner, 1863, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Abraham_Lincoln_O-77_matte_collodion_print.jpg). |
| `scenes.json` | Pour chaque scène, nom du JPEG et groupe. En validation, chaque boîte est une annotation manuelle reportée après redimensionnement et translation du portrait, en pixels `[gauche, haut, droite, bas]`. Les deux fonds sans visage sont également évalués. |

Les 14 images JPEG font 640 × 640 pixels. Les compositions font varier la
taille du visage, sa position et la luminosité. Une même photographie apparaît
dans plusieurs scènes du même groupe. Aucune photographie source de
calibration n’apparaît en validation. Les fonds sont générés par ordinateur.
Ces huit scènes de validation servent à comparer les variantes en cours.
Elles ne constituent pas un échantillon représentatif de photos de production.

Somme SHA-256 du fichier ONNX original :

```text
8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4
```
