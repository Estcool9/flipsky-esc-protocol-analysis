# Résultats des reprises applicatives — 5 décembre 2026

Les trois campagnes bornées ont ajouté **21 corps de pseudocode vérifiés**, ramenant les échecs applicatifs de 21 à **0**. Le résultat courant T1848Z est **154 026 / 154 026 corps, soit 100 % de l’inventaire applicatif observé**. Cette mesure décrit la production d’exports ; la couverture sémantique du logiciel reste inconnue.

La [troisième campagne, sur les quatre Windows restants](REMAINING_WINDOWS_EXPORT_CLOSURE_2026-12-05.md), complète les deux campagnes historiques détaillées ci-dessous. Elle conserve tous les anciens corps et le même dénominateur.

Le périmètre comprend **20 images principales** issues de quinze distributions : neuf Windows, huit Android selon les ABI présentes et trois macOS. Les neuf enveloppes Windows sont comptées séparément. Le [tableau de progression](DECOMPILATION_PROGRESS.md) et le [ledger courant](../analysis-data/remaining-work-ledger-20261205T1848Z.json) conservent cette distinction.

## Évolution sans changement de dénominateur

| Instantané | Corps applicatifs vérifiés | Échecs applicatifs | Fraction d’export |
|---|---:|---:|---:|
| [T1412, avant reprises](../analysis-data/decompilation-corpus-manifest-20261205T1412Z.json) | 154 005 | 21 | 99,986366 % |
| [T1428, après 60 secondes](../analysis-data/decompilation-corpus-manifest-20261205T1428Z.json) | 154 016 | 10 | 99,993508 % |
| [T1442, après 180 secondes](../analysis-data/decompilation-corpus-manifest-20261205T1442Z.json) | 154 022 | 4 | 99,997403 % |
| [T1848, quatre Windows restants](../analysis-data/decompilation-corpus-manifest-20261205T1848Z.json) | 154 026 | 0 | 100 % |

Les quatre mesures portent sur les mêmes vingt images et **154 026 lignes demandant un corps**. Les 21 336 entrées applicatives classées externes restent suivies séparément. Le total courant des 29 observations, enveloppes comprises, atteint **184 229 corps, 387 échecs et 23 136 entrées externes**. Aucun échec n’a été retiré pour améliorer le pourcentage.

## Première reprise : 60 secondes par fonction

La [campagne à 60 secondes](../analysis-data/application-deadline-retry-campaign-20261205/campaign-summary.json) s’est déroulée de **14:16:06 à 14:27:39 UTC**, soit 18:16–18:27 à La Réunion, pendant **692,043 secondes**. Elle autorisait deux workers, au plus 600 secondes par cible et 900 secondes globales, avec une réserve de 210 secondes pour mesures et clôture.

La [préparation](../analysis-data/application-deadline-retry-preparation-20261205/preparation-manifest.json) sélectionnait 18 images contenant les 21 deadlines et protégeait **146 022 corps déjà écrits** dans des copies distinctes. Les résultats se répartissent ainsi :

- **15 images promues** après contrôle : huit sans échec restant et sept conservant des échecs de fonction ;
- **deux tentatives annulées** avec le code fournisseur `cancelled`, sur les originaux VFS Windows V1.6 du 20260806 et du 20260912 ; leurs nouveaux résultats n’ont pas remplacé les références ;
- **une image non démarrée faute de budget**, Windows V1.7 VFS, conservée à son état antérieur.

Les quinze promotions apportent onze corps supplémentaires. Promotion signifie ici « mesure recevable », même lorsqu’un échec subsiste. Les annulations et le non-démarrage restent présents dans les reçus historiques.

## Deuxième reprise : six entrées corroborées

La [sélection finale](../analysis-data/final-code-retry-eligibility-20261205.json) part exactement de T1428. Elle retient six deadlines dont l’entrée de code est corroborée statiquement. Pour ELF et Mach-O, les symboles et sections étayent `Ui_frameRealtime::setupUi`. Pour Windows, l’attribution repose sur les appels, imports et arguments du contrat UI ; aucun symbole COFF équivalent n’est prétendu récupéré. Les [preuves macOS](../reports/MACOS_V1_6_REALTIME_UI_RETRY_QUALIFICATION_2026-12-05.md) et [Windows](../reports/WINDOWS_REALTIME_UI_RETRY_QUALIFICATION_2026-12-05.md) détaillent cette différence.

La [campagne finale](../analysis-data/final-code-deadline-retry-campaign-20261205/campaign-summary.json) a duré **417,813 secondes**, de **14:34:19 à 14:41:16 UTC** — 18:34–18:41 à La Réunion. Elle était bornée à six images, deux workers, 180 secondes par fonction, 600 secondes maximum par cible et 900 secondes globales. Le budget effectif de chaque cible pouvait être réduit pour préserver la réserve de clôture.

| Image | Adresse Ghidra | Durée totale du job | Nouveau corps |
|---|---|---:|---:|
| Android V1.4 x86 | `0xff3e0` | 140,224 s | 1 |
| Android V1.5 ARM32 | `0xba870` | 98,362 s | 1 |
| Android V1.6 ARM32 | `0xf0d48` | 112,289 s | 1 |
| macOS V1.6 | `0x100019660` | 126,479 s | 1 |
| Windows V1.4 restauré | `0x4bb1d0` | 111,665 s | 1 |
| Windows V1.7 original VFS | `0x4dfc50` | 151,098 s | 1 |

Ces durées incluent démarrage, analyse et contrôles ; elles ne mesurent pas l’exécution des fonctions applicatives. Les six jobs sont acceptés, avec chacun une demande, un corps écrit, zéro échec, `remaining=0` et `excluded=0`. Les **66 179 corps antérieurs** de ces copies restent identiques. Aucun binaire applicatif n’a été exécuté.

## Troisième reprise : quatre Windows qualifiés

La [campagne complémentaire](REMAINING_WINDOWS_EXPORT_CLOSURE_2026-12-05.md) s'est déroulée de 18:41:27 à 18:46:53 UTC, soit 22:41–22:46 à La Réunion, pendant **326,709 secondes**. Les quatre entrées ont été qualifiées par leurs prologues, callers décodés, imports Qt et arguments du widget frameRealtime. Les deux dérivés à métadonnées restaurées et les deux originaux VFS restent distingués.

Une seule vague, bornée à 180 secondes par fonction, deux workers, 600 secondes par cible et 900 secondes globales, a produit quatre succès. Les **7 178 corps antérieurs** ont été conservés et vérifiés. Les sources, le profil et l'ensemble des adresses sont inchangés. La [revue indépendante](../reports/REMAINING_WINDOWS_RETRY_INDEPENDENT_REVIEW_2026-12-05.md) réconcilie le snapshot final ; les contrôles ne trouvent aucun worker natif encore actif.

## Conditions d’acceptation et conservation des preuves

Le [préparateur final](../scripts/prepare_final_code_deadline_retry.py), le [worker revu](../scripts/run_rea_final_code_retry_reviewed.py) et le [consolidateur](../scripts/consolidate_corpus_snapshot_final_retry.py) contrôlent les empreintes des cibles, index et profils, l’ensemble exact des adresses et la qualification des seules deadlines sélectionnées. Avant toute promotion, les anciens corps sont rehashés, les exports sources doivent rester inchangés et les nouveaux corps doivent exister avec une mesure valide.

La disparition d’une ligne, un profil différent ou le reclassement d’un ancien échec en entrée externe bloque la promotion. Un résultat annulé, incomplet ou non démarré conserve son dénominateur historique. La [revue indépendante des règles de comptage](../reports/APPLICATION_RETRY_ACCOUNTING_REVIEW_2026-12-05.md) documente ces invariants. Les anciens index, journaux et mesures restent disponibles ; aucun index n’a été reconstruit manuellement.

## Travail restant et limites

Les quatre Windows suivants n’étaient pas sélectionnés dans la deuxième vague. Leurs deadlines de T1442Z ont toutes été résolues dans la troisième vague ; les noms fournisseur restent conservés :

| Image | Adresse |
|---|---|
| V1.5 20250511, restaurée | `0x4d5910` |
| V1.6 20251014, restaurée | `0x4da290` |
| V1.6 20260806, original VFS | `0x4daa00` |
| V1.6 20260912, original VFS | `0x4daa00` |

Les enveloppes gardent **387 échecs inchangés** : 43 deadlines, 326 `bad_instruction_count`, 15 `input_varnodes` et trois autres erreurs d’exécution. Aucune nouvelle campagne d’enveloppes n’a été menée.

L’[audit ELF](../analysis-data/elf-function-entry-section-audit-20261205.json) relève notamment 10 543 corps Android V1.6 ARM32 dont l’entrée est située dans `.rodata`, sans `SHF_EXECINSTR`, mais dans un segment de chargement **R+X**. Ces frontières demandent une revue ; elles ne permettent pas de classer automatiquement ces entrées comme données ou non-code. Les entrées PLT, synthétiques et non mappées empêchent également d’assimiler chaque ligne à une fonction source unique. Épuiser l’inventaire observé ne démontre ni sa justesse ni l’équivalence du logiciel reconstruit.

Le [diagnostic T1848Z](../analysis-data/pseudocode-warning-audit-20261205T1848Z.json) relève toujours des motifs dans 41 327 fichiers applicatifs. Cette dernière extension relit les quatre nouveaux corps et réutilise 184 225 diagnostics antérieurs sous la chaîne de préservation. Le [rapport T1442Z](../reports/PSEUDOCODE_WARNING_FINAL_AUDIT_2026-12-05.md) conserve les 17 récupérations des deux premières campagnes. Aucun motif nouveau n'est ajouté par les quatre Windows ; ces motifs et leurs chevauchements ne constituent pas un décompte de fonctions incorrectes.

La suite porte sur ces frontières, les états UI et relations signal-slot, puis le comportement runtime du protecteur et les composants adjacents. La validation matérielle et la couverture sémantique ne sont pas déduites de cette campagne. L’objectif global de 100 % reste ouvert.

## Reproduire les résumés

Depuis la racine du dépôt, ces commandes relisent les preuves publiées sans relancer de décompilation :

```sh
python3 scripts/summarize_decompile_corpus.py \
  analysis-data/decompilation-corpus-manifest-20261205T1848Z.json
python3 scripts/summarize_application_coverage.py \
  analysis-data/application-image-universe-20261205.json \
  analysis-data/decompilation-corpus-manifest-20261205T1848Z.json \
  --format json
```

Le [manifeste de publication](../analysis-data/final-code-deadline-retry-campaign-20261205/publication-manifest.json) fournit les SHA et tailles. Les exports bruts restent sur l’hôte REA, sous les chemins `/data/analysis/reports/<image>-deadline-retry-20261205/` et `/data/analysis/reports/<image>-code-deadline-retry-20261205/` référencés par les reçus. Ils ne font pas partie de ce payload GitHub, qui contient les preuves compactes et les scripts de reproduction.

Le [manifeste de la troisième campagne](../analysis-data/remaining-windows-retry-20261205T1840Z/publication-manifest.json) conserve ses fichiers et empreintes séparément.
