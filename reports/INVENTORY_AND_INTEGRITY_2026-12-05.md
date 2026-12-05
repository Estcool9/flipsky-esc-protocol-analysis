# Inventaire et intégrité du corpus — 5 décembre 2026

## Résultat vérifié

Le dossier Nextcloud `Software` contient 92 entrées, dont 55 fichiers, dans l'inventaire non tronqué du 5 décembre. Les 15 distributions principales de **Flipsky ESC Tool** déjà acquises représentent 679 786 643 octets : neuf distributions Windows, trois APK Android et trois DMG macOS. Leurs fichiers conservés sur REA ont été relus intégralement : **15/15 SHA-256 et tailles correspondent au manifeste d'acquisition du 4 décembre**. Les 15 tailles correspondent également à l'inventaire Nextcloud courant.

Cette vérification ne retélécharge pas le contenu Nextcloud : l'égalité de taille à elle seule ne prouve pas qu'un fichier distant n'a pas changé. Les SHA-256 vérifiés portent sur les copies acquises, liées aux reçus d'acquisition existants.

Références : `source-hash-reverification-20261205.json`, `software-scope-reconciliation-20261205.json` et `nextcloud-corpus-manifest-20261204.json`.

## Périmètre du dossier parent

| Type | Occurrences de fichiers |
|---|---:|
| EXE | 11 |
| APK | 3 |
| DMG | 3 |
| Firmware BIN | 2 |
| PDF | 27 |
| Exemples C | 2 |
| Pilotes INF / SYS | 3 / 3 |
| Note Markdown | 1 |

Outre les distributions ESC Tool, le dossier parent contient une occurrence supplémentaire du V1.7 Windows, trois artefacts TFT distincts et de la documentation. Les trois artefacts TFT doivent être nommés explicitement dans le périmètre, sans être considérés comme des versions ESC Tool :

| Artefact adjacent | Taille |
|---|---:|
| `Flipsky TFT V2.0/FS-VX_Remote_Update_Tool_V1.4.exe` | 13 544 960 octets |
| `Flipsky TFT V2.0/V2.0/20250428_Ebike_TFT_APP_V2_0.bin` | 492 096 octets |
| `Flipsky TFT V2.0/V2.1/20251126_Ebike_TFT_APP_V2_1.bin` | 494 548 octets |

Le rapport de réconciliation répertorie aussi les PDF, exemples C et pilotes qui n'appartiennent pas au manifeste des quinze distributions applicatives.

## Images applicatives Android et macOS

Les membres natifs nommés Flipsky ont été vérifiés contre les **octets des membres d'archive**, pas uniquement contre leur nom. Les huit ELF Android ont été relus dans les APK avec `ZipFile`, et les trois exécutables macOS dans les DMG avec une extraction bornée `7z x -so`. Les onze empreintes correspondent aux copies extraites existantes.

| Distribution | Architectures applicatives présentes | Export mesuré avant cette campagne |
|---|---|---|
| Android V1.4 | ARM64, ARM32, x86, x86_64 | Aucun |
| Android V1.5 | ARM64, ARM32 | Aucun |
| Android V1.6 | ARM64, ARM32 | ARM64 seulement |
| macOS V1.4 | x86_64 | Oui |
| macOS V1.5 | x86_64 | Aucun |
| macOS V1.6 | x86_64 | Oui |

Le manifeste `native-application-image-inventory-20261205.json` lie chaque image à sa distribution, son membre d'archive, sa taille, son SHA-256 et son export éventuel. Les bibliothèques Qt et autres dépendances restent distinctes de cette liste d'images applicatives. Les noms de fonctions symboliques et l'inventaire Ghidra ont des dénominateurs différents ; leur nombre ne doit pas être interchangé.

## Intégrité des exports historiques

Les quinze images du dernier manifeste historique ont été contrôlées : empreinte de la cible, empreinte de l'index et empreinte de chaque fichier marqué `written`. **67 108 fichiers sur 67 108 sont présents et conformes**, soit 267 655 783 octets de pseudocode vérifiés. Aucun fichier manquant, changement d'index ou désaccord de SHA-256 n'a été détecté.

Les 392 échecs de décompilation enregistrés sont conservés comme échecs :

| Cause rapportée | Nombre |
|---|---:|
| Délai de décompilation atteint | 48 |
| Limite d'instructions invalides / instructions qui se chevauchent | 326 |
| Ajustement impossible des variables d'entrée | 15 |
| Autres erreurs d'exécution du décompilateur | 3 |

Plusieurs erreurs des exécutables empaquetés appartiennent à des zones qui demandent un examen distinct. Leur suppression du dénominateur sans justification ferait monter artificiellement le pourcentage. Les trois exécutables originaux VFS récents comportaient chacun un seul échec de délai, contrairement aux exports des empaqueteurs.

Référence : `corpus-integrity-reverification-20261205.json`.

## Reprise des deux exports interrompus

Les anciens reçus V1.5 et V1.6 d'octobre restaient à `started`, sans processus actif et sans index final. Les journaux contenaient respectivement 1 283 et 1 306 corps. La reprise native `--resume` a préservé les fichiers conformes, traité les fonctions restantes et produit les index réels. Aucun index n'a été reconstruit manuellement.

| Image restaurée pour l'analyse | Inventaire | Corps écrits au total | Externes | Échecs | Durée de reprise |
|---|---:|---:|---:|---:|---:|
| Windows V1.5 20250511 | 2 684 | 1 772 | 911 | 1 | 65,5 s |
| Windows V1.6 20251014 | 2 720 | 1 793 | 925 | 2 | 70,1 s |

Les deux commandes et les deux mesures indépendantes se sont terminées avec un code zéro, zéro fonction restante et aucune anomalie de validation. Ces images sont des **restaurations destinées à l'analyse** ; elles ne sont pas présentées comme des originaux retrouvés octet pour octet. Leurs liens de dérivation sont conservés dans le manifeste.

Le point de contrôle `decompilation-corpus-manifest-20261205T1334Z.json` contient ainsi **17 images, 70 673 corps vérifiés, 395 échecs et 12 583 fonctions externes**. Ces totaux additionnent les versions et architectures ; ils ne représentent ni des fonctions applicatives uniques ni un taux de compréhension fonctionnelle.

## Campagne des huit images manquantes

La campagne bornée du 5 décembre traite les sept images Android manquantes et macOS V1.5, avec deux travailleurs au maximum. L'ancien échec ARM32 V1.6 provenait explicitement du délai de démarrage Ghidra de 330 000 ms. La nouvelle invocation utilise 900 000 ms, remède indiqué par le fournisseur, avec les mêmes checkpoints.

Les images ARM32 V1.4 et V1.5 dépendent d'un export mesuré du témoin ARM32 V1.6. Si ce démarrage échoue de nouveau, elles sont bloquées et documentées au lieu de répéter aveuglément le même échec. La borne par cible est de 1 800 s, le délai de décompilation par fonction de 15 s et le budget global de 3 600 s, avec une réserve pour la mesure et le nettoyage.

La file exacte est `native-missing-queue-20261205.json`. L'orchestrateur `run_native_queue_20261205.py` réutilise le travailleur existant `run_rea_corpus_reviewed.py`, qui contrôle les empreintes, reprend les journaux et mesure les sorties. Le consolidateur `consolidate_corpus_snapshot.py` accepte désormais les campagnes explicites du jour ; l'ancien script ignorait les dossiers ne se terminant pas par `20261204`.

## Limites de conclusion

Les opérations décrites sont statiques : aucun programme cible n'a été exécuté et aucune commande n'a été envoyée à un ESC. Un inventaire entièrement parcouru ne prouve pas que toutes les instructions ont été découvertes. Un corps de pseudocode écrit ne prouve pas sa correction sémantique. Les pourcentages de décompilation, de compréhension des fonctions et de validation matérielle doivent donc rester séparés.
