# Windows — clôture des quatre derniers délais applicatifs

**Les quatre entrées applicatives encore en échec au snapshot T1442Z ont produit un pseudocode mesuré et vérifié.** Le snapshot T1848Z compte **154 026 / 154 026 corps applicatifs recensés par le fournisseur, soit 100 % de cet inventaire observé**. Les 20 images principales sont présentes ; aucune ligne n'a été retirée du dénominateur.

Ce résultat établit l'épuisement de l'inventaire du fournisseur dans le périmètre explicitement choisi. La découverte de tout le code, la fidélité sémantique du pseudocode, la reconstruction des sources et l'équivalence matérielle restent inconnues. Le score historique de préparation du client ne change pas par cette seule production de fichiers.

## Résultat de la vague

La sélection était constituée des quatre entrées Windows qui **n'avaient pas participé à la vague finale précédente à 180 secondes**. Une seule nouvelle campagne native a été exécutée, après qualification statique indépendante des débuts de fonctions.

| Image | Entrée | Corps antérieurs conservés | Corps après reprise | Temps total du job |
|---|---|---:|---:|---:|
| Windows V1.5, 20250511, métadonnées restaurées | `0x4d5910` | 1 772 | 1 773 | 160,269 s |
| Windows V1.6, 20251014, métadonnées restaurées | `0x4da290` | 1 794 | 1 795 | 163,570 s |
| Windows V1.6, 20260806, image VFS exacte | `0x4daa00` | 1 806 | 1 807 | 160,947 s |
| Windows V1.6, 20260912, image VFS exacte | `0x4daa00` | 1 806 | 1 807 | 163,133 s |

Chaque reçu porte `requested=1`, `written=1`, `failed=0`, `remaining=0`, `excluded=0`. La limite était de 180 secondes par fonction, 600 secondes par cible, deux workers maximum et 900 secondes pour la campagne. Les temps du tableau comprennent le démarrage du fournisseur et les contrôles du job ; ce ne sont pas des durées de décompilation isolées.

La campagne a commencé à `2026-12-05T18:41:27.180079Z` et s'est terminée à `2026-12-05T18:46:53.888645Z`, soit **326,709 secondes** — de 22 h 41 à 22 h 46 à La Réunion. Les contrôles finaux ne trouvent aucun worker natif encore actif.

Sources : [résumé de campagne](../analysis-data/remaining-windows-retry-20261205T1840Z/campaign-summary.json), [préparation utilisée](../analysis-data/remaining-windows-retry-20261205T1840Z/preparation-manifest.json), [file des quatre jobs](../analysis-data/remaining-windows-retry-20261205T1840Z/retry-queue.json) et [reçu de consolidation](../analysis-data/remaining-windows-retry-20261205T1840Z/collection-receipt.json).

## Pourquoi ces entrées ont été sélectionnées

Le [qualificateur reproductible](../scripts/qualify_remaining_windows_entries.py) lit les fichiers PE et les index existants. Il n'exécute ni cible ni fournisseur natif. Il exige le snapshot T1442Z exact et vérifie :

- Le SHA de chaque image et de son index, ainsi que l'identité du profil d'analyse.
- Une unique ligne en échec de type `deadline`, à l'adresse attendue pour chaque image.
- Une entrée dans la section `.text` exécutable et un prologue x86 cohérent : pile établie, registres sauvegardés, `ECX` conservé comme pointeur d'objet.
- Un appel direct vers cette entrée, retrouvé à une frontière d'instruction après décodage du caller depuis le début de sa plage. Les quatre corps de callers sont aussi vérifiés par SHA.
- L'appel à `QObject::objectName`, la branche de nom vide, le chargement de la chaîne `frameRealtime` avec longueur explicite 13, puis les appels à `QString::fromUtf8_helper` et `QObject::setObjectName`.
- Les sections `.text`, `.rdata` et `.idata` de chacune des quatre images, soit **12 sections**, identiques aux octets correspondants du fichier distribué.

| Image | Caller décodé | Instruction d'appel | Branche de nommage | Chaîne `frameRealtime` |
|---|---|---|---|---|
| V1.5 20250511 | `0x40e700` | `0x40e770` | `0x4dbbc0` | `0x5162ad` |
| V1.6 20251014 | `0x40eac0` | `0x40eb30` | `0x4e0540` | `0x51b2ed` |
| V1.6 20260806 | `0x40ede0` | `0x40ee50` | `0x4e0cb0` | `0x51c2f5` |
| V1.6 20260912 | `0x40ede0` | `0x40ee50` | `0x4e0cb0` | `0x51c2f5` |

Les quatre exécutables n'ont pas de table de symboles COFF. L'attribution à une initialisation GUI du widget `frameRealtime` repose donc sur ces instructions et arguments Qt. Le nom source `Ui_frameRealtime::setupUi` n'est pas présenté comme un symbole natif Windows récupéré.

La [preuve minimale](../analysis-data/remaining-windows-retry-20261205T1840Z/eligibility.json) conserve les octets des fenêtres pertinentes, les imports, les identités des callers et les empreintes des sections. Elle distingue les deux dérivés à métadonnées restaurées des deux images VFS exactes.

## Conservation des données et dénominateurs

Les exports ont été repris dans quatre nouveaux répertoires, à partir de copies vérifiées. Les **7 178 corps déjà écrits** ont été rehashés aux emplacements source et destination par les contrôles de conservation. Les index historiques, journaux, mesures et images d'origine restent inchangés.

Le fournisseur, le profil, l'ensemble des adresses et les statuts externes sont conservés. Une ligne en échec peut devenir écrite ; elle ne disparaît pas du compteur.

| Périmètre | T1442Z | T1848Z | Échecs T1848Z |
|---|---:|---:|---:|
| Applications principales | 154 022 / 154 026 | **154 026 / 154 026 — 100 %** | **0** |
| Enveloppes Windows | 30 203 / 30 590 | 30 203 / 30 590 — 98,734881 % | 387 |
| Ensemble des observations | 184 225 / 184 616 | **184 229 / 184 616 — 99,790376 %** | **387** |

Les 23 136 lignes externes restent suivies à part, dont 21 336 dans les applications principales. Les 387 échecs des enveloppes restent répartis en 43 délais, 326 `bad_instruction_count`, 15 `input_varnodes` et 3 autres `execution_failure`. Aucune reprise d'enveloppe n'a été effectuée dans ce lot.

Sources : [manifeste T1848Z](../analysis-data/decompilation-corpus-manifest-20261205T1848Z.json), [mesure applicative](../analysis-data/application-progress-20261205T1848Z.json), [mesure de l'ensemble](../analysis-data/decompilation-progress-20261205T1848Z.json), [conservation des quatre transitions](../analysis-data/pseudocode-warning-preservation-chain-20261205T1848Z.json) et [registre du travail restant](../analysis-data/remaining-work-ledger-20261205T1848Z.json).

## Qualité des quatre nouveaux corps

Les quatre nouveaux fichiers représentent **quatre références image/adresse et quatre SHA distincts**. Le collecteur conserve ces deux notions séparément : des fichiers identiques entre deux images compteraient toujours deux observations dans l'inventaire, mais une seule nouvelle classification dans le cache.

| Image | Taille du nouveau pseudocode | SHA-256 |
|---|---:|---|
| V1.5 20250511 | 52 160 octets | `c5ba4252307505f3ef2ca55a7ef0d927adabecc845da3ca9924de65fb162372d` |
| V1.6 20251014 | 52 125 octets | `e61f47c8802911baf8d39e0ac8d14ce2fe28d975ad9192cc3fca7ca9595d98cf` |
| V1.6 20260806 | 52 125 octets | `6b635b86b77f52477c551c8afe601dd8c3d45a823ad14877650b62777670b29f` |
| V1.6 20260912 | 52 125 octets | `ab64d3c3befe90d18ffb3bc417da22db1aa624dcb3ff976742dd2ca52b6686a9` |

L'audit publié relit et rehash ces **quatre nouveaux fichiers**. Les diagnostics des **184 225 fichiers antérieurs** sont réutilisés sous leurs SHA et sous les mêmes règles, avec la chaîne de conservation. Il ne s'agit pas d'une nouvelle lecture physique des 184 229 fichiers.

Aucun motif diagnostique sélectionné n'est ajouté par ces quatre corps. Les applications conservent **41 327 fichiers avec au moins un motif diagnostique et 70 895 enregistrements WARNING** ; les enveloppes conservent 7 983 fichiers affectés et 17 966 WARNING. L'absence de motif dans les nouveaux corps ne démontre ni leur correction ni leur couverture complète.

Sources : [audit T1848Z](../analysis-data/pseudocode-warning-audit-20261205T1848Z.json), [delta par rapport à T1442Z](../analysis-data/pseudocode-warning-audit-delta-20261205T1848Z.json) et [métadonnées des nouveaux corps](../analysis-data/pseudocode-new-body-diagnostics-20261205T1848Z.json).

## Revue et provenance de la collecte

La qualification et le [collecteur](../scripts/collect_remaining_windows_retry.py) ont été relus indépendamment. Deux points ont été renforcés avant la collecte publiée : l'empreinte de l'audit T1442Z est maintenant explicitement épinglée, et les nouveaux diagnostics sont groupés par SHA avec conservation de toutes leurs références.

Une première préparation avait lu un univers resté sur l'hôte REA avec neuf anciens `distribution_id` Windows. Les 20 identités d'images et leurs SHA étaient identiques. La préparation utilisée par la campagne a été refaite dans un nouveau répertoire avec l'univers publié exact, SHA `7624ad413446a8d0fb8783e27d9941bb6668eb9a0fc472954eea00e14d6c6040`, avant tout lancement natif.

La première collecte statique, antérieure aux deux renforcements du collecteur, a été conservée comme intermédiaire. La collecte revue T1848Z a été exécutée dans un nouveau répertoire. Les compteurs et groupes de diagnostics sont identiques entre ces deux collectes ; aucune décompilation n'a été répétée. Les [notes de préparation et de revue](../analysis-data/remaining-windows-retry-20261205T1840Z/review-and-preparation-notes.json) enregistrent les chemins, SHA, différences exactes et égalités contrôlées.

Le manifeste T1848Z porte le SHA `ee284841692e001dcde8d46a50b367e856f4e941e7dadaf3cb35ba48d456f9de`. Le collecteur revu porte `ccec89c3f53550171bc514dc0bd157586bb56fda682d9a68b615665c4b6bfc5d`.

## Travail ouvert après ce lot

Les quatre corps deviennent disponibles pour l'étude du modèle de widgets, des états et des raccordements de signaux. Les anomalies de découverte de fonctions, notamment les entrées ELF en sections inhabituelles, restent à qualifier. Les contrats du protocole, les captures de référence, l'intégration du futur client et les validations matérielles gardent leurs propres critères d'acceptation.

Cette campagne est exclusivement statique. Aucun exécutable cible, APK, commande ESC ou transfert de firmware n'a été exécuté. Le [plan de reconstruction](../docs/RECONSTRUCTION_REMAINING_WORK_2026-12-05.md) reste le cadre du travail sémantique et fonctionnel.
