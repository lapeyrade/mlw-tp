# Données de recette du détecteur

Le [TP04](../../TP04-choisir-une-variante-du-detecteur.ipynb) compare les
variantes sur les huit scènes de validation du TP03. L’archive séparée
`test-reserve.zip` s’ouvre depuis le notebook après le gel du candidat.
Elle contient douze JPEG de 640 × 640 pixels et leurs annotations en
coordonnées pixel (gauche, haut, droite, bas). Le ZIP permet de garder les
données de recette hors du parcours de sélection. Il est lisible hors ligne.

## D’où viennent les modèles ?

Les trois fichiers du dossier `variantes` proviennent d’une exécution du
[corrigé du TP03](../../corrections/TP03-optimiser-un-detecteur-onnx.ipynb).
Le premier conserve les poids FP32 de YuNet, le deuxième met à zéro 25 %
des poids de convolution de plus faible amplitude et le troisième utilise
la quantification INT8 après calibration. Chaque version du TP04 reprend
les trois variantes de son parcours quand elles sont présentes. Le notebook
participant reconnaît aussi l’ancien dossier commun `sorties/tp03`. En
l’absence d’un trio complet, il utilise les trois fichiers fournis. Le chemin
retenu est affiché avant les mesures. Ces modèles dérivent
de YuNet, distribué sous [licence MIT](../tp03/LICENSE-YuNet.txt).

## Comment le lot réservé a-t-il été constitué ?

Trois portraits du domaine public ont été redimensionnés et positionnés sur
deux fonds texturés. Une boîte de visage a été tracée sur chaque portrait
source, puis transformée avec l’image. Les changements de taille, de lumière,
de position et une occultation partielle produisent des situations variées.
Deux scènes ne contiennent aucun visage. Chaque identité du test est absente
de la calibration et de la validation. Plusieurs compositions réemploient le
même portrait au sein du test, ce qui limite la diversité de la recette.

- [Mae Jemison, portrait de la NASA](https://commons.wikimedia.org/wiki/File:Mae_Carol_Jemison.jpg)
- [Frederick Douglass, portrait vers 1879](https://commons.wikimedia.org/wiki/File:Frederick_Douglass_(circa_1879)_(cropped).jpg)
- [Marie Curie, portrait des années 1920](https://commons.wikimedia.org/wiki/File:Marie_Curie_c._1920s.jpg)
- Textures de scikit-image : [brique](https://scikit-image.org/docs/stable/api/skimage.data.html#skimage.data.brick)
  et [gravier](https://scikit-image.org/docs/stable/api/skimage.data.html#skimage.data.gravel).

La cellule de recette vérifie cette empreinte SHA-256 avant la première lecture.

```text
ecb03ded908760f21a0e031b208bd1166d2dfb25a6f09de993c0d77ba6a0a607
```
