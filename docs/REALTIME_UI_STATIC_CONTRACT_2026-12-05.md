# Contrat statique borné de frameRealtime — 5 décembre 2026

## Résultat et périmètre

Les quatre corps de configuration Windows récupérés dans la clôture T1848Z permettent désormais une comparaison statique avec le corps V1.7 déjà disponible. Pour chacun des cinq builds, ce lot relie **90 champs nommés**, **106 appels de configuration explicites** et **31 appels de texte, titre, préfixe ou suffixe traduits** à un récepteur identifié et à leurs arguments natifs.

Les 90 tuples normalisés récupérés sont identiques dans les cinq builds. Cette égalité porte uniquement sur le numéro de champ, le nom d’objet, la classe de constructeur lorsqu’elle est résolue, et les listes de setters retenus. Elle ne démontre ni l’équivalence de l’interface complète, ni celle du comportement, ni celle du protocole.

Ce lot ne lance aucun nouveau décompilateur et n’exécute aucun logiciel cible. Il lit cinq images PE, leurs cinq exports de configuration et cinq exports de traduction déjà présents dans le corpus. Il n’ajoute aucun pourcentage sémantique et ne modifie aucun dénominateur de couverture.

Sources principales :

- [Carte compacte et comparaison des cinq builds](../analysis-data/realtime-ui-contract-20261205.json).
- [Preuve native complète, gzip/base64](../analysis-data/realtime-ui-native-evidence-20261205.json.gz.b64).
- [Extracteur statique reproductible](../scripts/extract_realtime_ui_contract.py).
- [Conditionnement reproductible](../scripts/package_realtime_ui_contract.py).
- [Clôture des quatre derniers exports applicatifs](REMAINING_WINDOWS_EXPORT_CLOSURE_2026-12-05.md).
- [Manifeste du corpus T1848Z](../analysis-data/decompilation-corpus-manifest-20261205T1848Z.json).

## Les cinq observations

Les deux images « restored » de 2025 sont des images restaurées pour l’analyse. Les trois images « embedded-original » sont les fichiers applicatifs extraits du conteneur. Ces qualifications restent distinctes dans la provenance.

| Build / image | Entrée de configuration | Entrée de traduction directement appelée | Champs nommés | Propriétés de configuration | Textes / titres / préfixes / suffixes traduits |
| --- | --- | --- | ---: | ---: | ---: |
| V1.5 20250511, restored | `0x4d5910` | `0x4d3b60` | 90 | 106 | 31 |
| V1.6 20251014, restored | `0x4da290` | `0x4d84e0` | 90 | 106 | 31 |
| V1.6 20260806, embedded-original | `0x4daa00` | `0x4d8c50` | 90 | 106 | 31 |
| V1.6 20260912, embedded-original | `0x4daa00` | `0x4d8c50` | 90 | 106 | 31 |
| V1.7 20261029, embedded-original | `0x4dfc50` | `0x4ddea0` | 90 | 106 | 31 |

Le numéro `slot_index` de la carte désigne un champ de pointeur de la structure UI, à l’offset `4 × slot_index`. Ce terme de stockage ne désigne pas un slot Qt. Aucune arête de signal/slot n’est reconstruite.

Les constructeurs résolus couvrent 24 `QGridLayout`, 21 `QGroupBox`, 18 `QDoubleSpinBox`, 6 `QPushButton`, 5 `QCheckBox`, 3 `QFrame`, 2 `QSpinBox`, ainsi qu’un `QVBoxLayout`, un `QHBoxLayout`, un `QToolButton` et un `QLabel`. La classe de sept objets reste inconnue : `speedPlot`, `temperaturePlot`, `powerPlot`, `currentPlot`, `focCurrentPlot`, `ImuAnglePlot` et `gridLayout_4`. Le nom d’un objet ne suffit pas à lui attribuer une classe.

## Propriétés directement utilisables pour une future interface

### Contrôles numériques

Les nombres ci-dessous sont les arguments des setters Qt observés. « Non établi » signifie qu’aucun setter explicite correspondant n’a été retenu ; aucune valeur par défaut de Qt n’est ajoutée. Une valeur initiale désigne ici un appel `setValue` de la configuration, sans garantie sur les modifications ultérieures à l’exécution.

| Objet | Classe | Décimales | Minimum explicite | Maximum explicite | Pas explicite | Valeur initiale explicite | Lecture seule explicite |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| `currentBox` | QDoubleSpinBox | 1 | -2000 | 2000 | 1 | 5 | Non établi |
| `PositionBox` | QDoubleSpinBox | 2 | 0 | 360 | 1 | 0 | Non établi |
| `speedBox` | QDoubleSpinBox | 1 | -500000 | 500000 | 100 | 3500 | Non établi |
| `dutyBox` | QDoubleSpinBox | 1 | -100 | 100 | 0.2 | 5 | Non établi |
| `brakeCurrBox` | QDoubleSpinBox | 1 | 0 | 2000 | 1 | 5 | Non établi |
| `autogetvaluehzspinBox` | QSpinBox | Sans objet | 50 | 1000 | 50 | 100 | Non établi |
| `autogetvaluehzspinBox_2` | QSpinBox | Sans objet | 1 | 10 | Non établi | 1 | Non établi |
| `voltagebox` | QDoubleSpinBox | 2 | Non établi | 200 | 0.01 | Non établi | Oui |
| `battcurrentbox` | QDoubleSpinBox | 2 | -1000 | 1000 | 0.01 | Non établi | Oui |
| `motorcurrentbox` | QDoubleSpinBox | 2 | -1000 | 1000 | 0.01 | Non établi | Oui |
| `rollAnglebox` | QDoubleSpinBox | 1 | -180 | 180 | 0.01 | Non établi | Oui |
| `powerbox` | QDoubleSpinBox | 1 | -100000 | 100000 | 0.01 | Non établi | Oui |
| `erpmbox` | QDoubleSpinBox | 0 | -1000000 | 1000000 | 0.01 | Non établi | Oui |
| `motorpositionbox` | QDoubleSpinBox | 1 | 0 | 360 | 0.01 | Non établi | Oui |
| `pitchAnglebox` | QDoubleSpinBox | 1 | -180 | 180 | 0.01 | Non établi | Oui |
| `dutybox` | QDoubleSpinBox | 2 | -100 | 100 | 0.01 | 0 | Oui |
| `mostempbox` | QDoubleSpinBox | 2 | -60 | 150 | 0.01 | Non établi | Oui |
| `motortempbox` | QDoubleSpinBox | 2 | -60 | 150 | 0.01 | Non établi | Oui |
| `yawAnglebox` | QDoubleSpinBox | 1 | -180 | 180 | 0.01 | Non établi | Oui |
| `cpuloadbox` | QDoubleSpinBox | 2 | Non établi | 100 | 0.01 | Non établi | Oui |

La casse distingue notamment `dutyBox` de `dutybox`. Les valeurs ci-dessus ne sont pas des limites de commande FTESC, des plages de sérialisation ou des limites physiques validées. Le rôle d’une valeur et son unité sur le fil devront être établis séparément.

Deux décorations de contrôle sont directement prouvées par leur setter : `autogetvaluehzspinBox` reçoit le suffixe source `" Hz"`, espace initial compris ; `autogetvaluehzspinBox_2` reçoit le préfixe source `"x"`. Les unités présentes dans les titres de groupes ci-dessous ne sont pas transférées aux contrôles voisins, car leur relation parent/enfant n’a pas été reconstruite.

### Boutons, cases et libellé

| Objet | Texte source lié au setter | État coché explicitement configuré |
| --- | --- | --- |
| `verticalcheckBox` | Vertical | Oui |
| `horizontalcheckBox` | Horizontal | Oui |
| `realtimecheckBox` | Display | Non |
| `reversecheckBox` | Reverse | Non |
| `reversecheckBox_2` | Switch | Oui |
| `currentButton` | Current | Sans objet |
| `PositionButton` | Position | Sans objet |
| `speedButton` | Speed | Sans objet |
| `dutyButton` | Duty | Sans objet |
| `brakeCurrButton` | Brake | Sans objet |
| `releaseButton` | Release | Sans objet |
| `resetGraphicsButton` | Reset | Sans objet |
| `errorcodelabel` | None | Sans objet |

Les cinq textes de cases sont liés à un producteur QString puis à `setText` dans le corps de configuration. Les autres textes du tableau proviennent du corps de traduction. `None` est le texte source du label ; aucune correspondance avec un code défaut transmis n’est déduite. Les textes de boutons ne prouvent pas les actions de leurs gestionnaires.

### Titres de groupes

Ces chaînes sont reliées à `QGroupBox::setTitle` sur les objets indiqués. La relation entre chaque groupe et les contrôles numériques n’est pas comprise dans le résultat.

| Objet | Titre source |
| --- | --- |
| `groupBox` | Current Control(A) |
| `groupBox_17` | Position Control(°) |
| `groupBox_16` | Speed Control(Erpm) |
| `groupBox_4` | Graphics Control(Hz) |
| `groupBox_2` | Duty Control(%) |
| `groupBox_15` | Others |
| `groupBox_3` | Brake Control(A) |
| `groupBox_8` | Battery Voltage(V) |
| `groupBox_6` | Battery Current(A) |
| `groupBox_7` | Motor Current(A) |
| `groupBox_19` | Roll Angle(°) |
| `groupBox_5` | ESC Power(W) |
| `groupBox_9` | Motor Erpm |
| `groupBox_18` | Motor Position(°) |
| `groupBox_20` | Pitch Angle(°) |
| `groupBox_10` | Duty(%) |
| `groupBox_11` | MOS Temperatrue(℃) |
| `groupBox_12` | Motor Temperatrue(℃) |
| `groupBox_21` | Yaw Angle(°) |
| `groupBox_14` | Error Code |
| `groupBox_13` | CPU Load(%) |

Les graphies `Temperatrue` sont conservées exactement. Le résultat enregistre des chaînes sources de traduction ; le texte réellement rendu dépend aussi des traductions installées et de la locale d’exécution, qui ne sont pas examinées.

## Méthode et garde-fous

L’extracteur vérifie d’abord le SHA-256 du manifeste T1848Z, des cinq images et de leurs index canoniques. Il vérifie ensuite les corps de configuration et de traduction contre les empreintes des index. Le pseudocode existant sert uniquement à sélectionner le candidat de traduction appelé juste avant `connectSlotsByName` ; l’appel direct unique vers ce candidat est ensuite confirmé dans les instructions de l’image PE.

Les récepteurs et arguments sont tirés des instructions natives et de la table d’imports Qt. Un nom d’objet est retenu uniquement lorsque le récepteur de `setObjectName` et une chaîne produite par un appel QString reconnu sont reliés. Un constructeur résolu accompagne ce champ lorsqu’il existe une chaîne native suffisante. La preuve conserve les adresses, les octets des appels, des fenêtres d’instructions, l’import utilisé et le producteur de chaîne. Une simple occurrence de texte dans le binaire n’entre pas dans le contrat.

Le suivi de valeurs reste volontairement limité. Il interprète la première plage contiguë de chaque corps exporté. Les autres plages sont utilisées pour les gardes de flot direct observé et sont inventoriées, sans intégrer leurs propriétés à la carte. Chaque branche et destination de branche purge les registres temporaires, arguments, chaînes, locaux ordinaires et état flottant. Les exemples de configuration comportent trois frontières de ce type, les corps de traduction trente-sept.

Deux catégories de faits peuvent franchir une frontière sous preuve supplémentaire. Les pointeurs UI et tampon établis dans le prologue ne survivent que si une analyse par intersection prouve leur valeur sur tous les prédécesseurs directs observés, en tenant compte des écritures ultérieures. Un local contenant un pointeur d’import ne survit que si toutes ses écritures observées produisent le même import, qu’aucune prise d’adresse directe n’est observée et que l’affectation est certaine à cette entrée du graphe observé. Les gardes enregistrent les écritures, les frontières et les imports admis. Cette analyse repose sur les chemins directs couverts et sur le retour normal des appels respectant l’ABI ; elle ne prouve pas les exceptions ni le comportement arbitraire d’un appelé.

Les signatures sont distinguées : un setter en `Ed` exige une valeur flottante explicitement stockée sur huit octets ; les setters en `Ei` exigent un entier sur 32 bits ; `Eb` accepte seulement 0 ou 1. Les extensions de largeur non prises en charge, les écritures partielles ou chevauchantes et les opérations x87 non prises en charge invalident les valeurs concernées. Les chaînes d’arguments retenues restent dans leurs fenêtres délimitées par les branches.

La revue ABI indépendante de cette cohorte a notamment vérifié les 290 appels en `Ed` retenus sur les cinq builds, l’absence d’appel entre leur chargement flottant et leur stockage, les écritures d’arguments et les chaînes QString correspondantes. Ces vérifications visent les chemins effectivement retenus. Le script ne prétend pas constituer un interpréteur x86 général.

## Comparaison exacte, correspondances candidates et inconnues

Le SHA-256 commun des tuples normalisés est :

```text
880d90eee2c230e71be233e1600b8daf83121949219db9aaa5fd5a778239b9ce
```

Chaque ancien build présente 90 tuples égaux à la référence V1.7 et aucune différence dans ce sous-ensemble. Les adresses, les chemins et les hashes des corps restent propres à chaque build. Deux classes non résolues représentées par `null` sont égales dans cette projection, sans pour autant établir l’identité de leurs classes réelles.

| Relation | Conclusion admise |
| --- | --- |
| Champ, nom, classe résolue et appels retenus entre les cinq builds | Égalité exacte des tuples normalisés |
| Récepteur et chaîne dans un setter retenu | Association native explicite, avec preuve d’appel |
| Groupe portant une unité et contrôle portant un nom compatible | Correspondance candidate seulement ; aucune unité de contrôle déduite |
| Noms de graphiques et classe de graphique | Classe inconnue |
| Texte d’un bouton et commande envoyée | Liaison non établie |
| Contrôle en lecture seule et champ de télémétrie | Liaison non établie |
| `connectSlotsByName` et gestionnaires concrets | Aucune arête reconstruite |

Pour chaque build, **38 appels sélectionnés sont explicitement refusés**, soit 19 `setPrefix` et 19 `setSuffix`, car leur argument n’est pas établi par le suivi supporté. Le résultat n’assimile pas un argument non résolu à une chaîne vide. Il conserve aussi **24 cibles d’appels indirects non résolues**. Ce dernier chiffre n’est pas le nombre de tous les appels non interprétés : les appels directs connus mais hors des méthodes sélectionnées restent eux aussi hors du contrat.

La hiérarchie des parents, l’ordre des layouts, les dimensions, le style, les signaux, les gestionnaires, les flux de télémétrie et les effets matériels restent à établir. Les valeurs observées donnent un socle de configuration pour une future UI, sans ajouter de preuve sur ces autres dimensions.

## Empreintes et reproduction

| Élément | SHA-256 |
| --- | --- |
| Manifeste du corpus T1848Z | `ee284841692e001dcde8d46a50b367e856f4e941e7dadaf3cb35ba48d456f9de` |
| Extracteur | `602d34c2d09bcf436141617fd72c895e25127a778f619550f8daabff5df5447e` |
| Carte compacte | `fae48408abcde994f1442642c03f16bb3bbf5f3b0592a951ce149311efbfac56` |
| Preuve JSON décompressée, 3 223 378 octets | `b7d546a7cb8df70379562fe63364634c7ec06a8ded6be997ce9b8e527fbee11f` |
| Flux gzip | `d0b44f67b7168764e5bb25036ebad23e3a84e9b5093bba3d02007af094ca6002` |
| Fichier gzip/base64 publié | `d3aa1de688a4790e83998e0daa00d4448a0817b87f089da3ae258cd88bb7b3fa` |

La carte compacte contient les cinq chemins et hashes d’images, les cinq hashes d’index, les dix chemins et hashes des corps, ainsi que l’adresse et les octets de chaque appel direct vers le corps de traduction. Ces identités conservent la distinction entre images restaurées et fichiers applicatifs originaux extraits.

Pour restaurer la preuve depuis la racine du dépôt, dans un nouveau répertoire de travail :

```bash
python3 - <<'PY'
import base64, gzip, hashlib
from pathlib import Path
encoded = Path("analysis-data/realtime-ui-native-evidence-20261205.json.gz.b64").read_bytes()
assert hashlib.sha256(encoded).hexdigest() == "d3aa1de688a4790e83998e0daa00d4448a0817b87f089da3ae258cd88bb7b3fa"
compressed = base64.b64decode(encoded.strip(), validate=True)
assert hashlib.sha256(compressed).hexdigest() == "d0b44f67b7168764e5bb25036ebad23e3a84e9b5093bba3d02007af094ca6002"
raw = gzip.decompress(compressed)
assert hashlib.sha256(raw).hexdigest() == "b7d546a7cb8df70379562fe63364634c7ec06a8ded6be997ce9b8e527fbee11f"
out = Path("realtime-ui-work")
out.mkdir(exist_ok=True)
with (out / "realtime-ui-native-evidence-20261205.json").open("xb") as handle:
    handle.write(raw)
PY
```

Le conditionnement de cette preuve reproduit la carte compacte et l’archive publiées, octet pour octet :

```bash
python3 scripts/package_realtime_ui_contract.py \
  --evidence realtime-ui-work/realtime-ui-native-evidence-20261205.json \
  --output-directory realtime-ui-work/repacked
```

L’extraction complète nécessite les images et exports présents aux chemins du manifeste ainsi que les bibliothèques Python `pefile` et `capstone`. Sur l’hôte d’analyse déjà équipé, avec un chemin de sortie neuf :

```bash
python3 scripts/extract_realtime_ui_contract.py \
  --snapshot /data/analysis/reports/remaining-windows-retry-20261205T1840Z/publication-evidence-reviewed/decompilation-corpus-manifest-20261205T1848Z.json \
  --output /data/analysis/reports/realtime-ui-reproduction/realtime-ui-native-evidence-20261205.json
```

L’extracteur refuse un snapshot inattendu, une source dont le hash a changé ou un fichier de sortie déjà présent. Son exécution ne modifie ni les images, ni les corps décompilés, ni les index canoniques. Un déplacement du chemin de snapshot change le champ de provenance textuel du JSON ; les tuples doivent alors être comparés séparément du hash global du fichier.

Les compteurs de corps exportés et l’estimation historique de préparation du client restent ceux de la clôture T1848Z. Ce résultat R2 est un lot de preuves statiques destiné à préparer la reconstruction de l’interface.
