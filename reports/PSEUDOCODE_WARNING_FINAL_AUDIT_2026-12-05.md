# Audit final des diagnostics du pseudocode — 5 décembre 2026

> **This report preserves the T1442Z diagnostic checkpoint.** The later [T1848Z Windows continuation](../docs/REMAINING_WINDOWS_EXPORT_CLOSURE_2026-12-05.md) adds four verified files, reads/hashes those four, and reuses 184,225 earlier diagnostics. Its [audit](../analysis-data/pseudocode-warning-audit-20261205T1848Z.json) and [delta](../analysis-data/pseudocode-warning-audit-delta-20261205T1848Z.json) retain 41,327 application files with motifs and 70,895 WARNING records. No new diagnostic was added; semantic equivalence remains unknown.


## Résultat

Le snapshot final **T1442Z** contient **184 225 fichiers de pseudocode vérifiés dans les mesures d’export** : 154 022 dans les 20 images applicatives principales et 30 203 dans les 9 wrappers. L’audit textuel relève des motifs diagnostiques dans **41 327 fichiers applicatifs** et **7 983 fichiers de wrappers**. Ces nombres décrivent le texte produit par le décompilateur. Ils ne mesurent ni la compréhension du logiciel, ni la correction du pseudocode, ni la compatibilité avec le matériel.

La passe finale a été effectuée une seule fois à partir du cache T1412Z : **17 nouveaux corps ont été lus et hashés**, et les diagnostics antérieurs de **184 208 corps** ont été repris par SHA-256 avec les mêmes règles. Les index ont été vérifiés ; les anciens corps n’ont pas tous été physiquement relus par cette passe. Leur intégrité repose sur l’observation initiale et sur les contrôles de préservation documentés lors des reprises. Aucun fournisseur natif supplémentaire ni logiciel cible n’a été exécuté pour cet audit.

Sources : [relevé final](../analysis-data/pseudocode-warning-audit-20261205T1442Z.json), [comparaison avec T1412Z](../analysis-data/pseudocode-warning-audit-delta-20261205T1442Z.json), [chaîne de préservation](../analysis-data/pseudocode-warning-preservation-chain-20261205T1442Z.json).

## Comptes finaux

« Fichiers » compte au plus une fois un fichier pour une catégorie donnée. « Occurrences » compte les motifs textuels rencontrés. Un même fichier peut appartenir à plusieurs catégories.

| Catégorie | Applications : fichiers | Applications : occurrences | Wrappers : fichiers | Wrappers : occurrences |
|---|---:|---:|---:|---:|
| Instruction invalide ou appel à halt_baddata | 7 648 | 22 956 | 2 504 | 8 111 |
| Table de sauts non récupérée | 7 571 | 7 862 | 3 441 | 3 573 |
| Saut indirect traité comme appel | 7 571 | 7 862 | 3 441 | 3 573 |
| Bloc inatteignable | 1 098 | 3 197 | 707 | 2 155 |
| Autre enregistrement WARNING | 35 294 | 36 672 | 2 588 | 3 358 |

Les applications contiennent 70 895 enregistrements WARNING et les wrappers 17 966. Les marqueurs littéraux « Bad instruction » sont au nombre de 15 302 et 5 307 respectivement ; les appels textuels à halt_baddata sont au nombre de 7 654 et 2 804. Leur somme forme la première ligne du tableau. Deux marqueurs peuvent décrire un seul problème sous-jacent : ces occurrences ne sont pas un nombre d’erreurs distinctes.

Les 41 327 et 7 983 fichiers portant au moins un motif ne se calculent pas en additionnant les lignes du tableau. Le relevé JSON conserve les comptes par image, les SHA des index, les SHA des cibles et les profils d’analyse.

## Effet des reprises depuis T1412Z

| Variation | Applications | Wrappers |
|---|---:|---:|
| Corps écrits supplémentaires | +17 | 0 |
| Fichiers avec au moins un motif | +12 | 0 |
| Enregistrements WARNING | +14 | 0 |
| Fichiers « instruction invalide ou halt » | +2 | 0 |
| Occurrences « instruction invalide ou halt » | +6 | 0 |
| Fichiers « autre WARNING » | +10 | 0 |
| Occurrences « autre WARNING » | +10 | 0 |

Les compteurs de tables de sauts, sauts indirects et blocs inatteignables n’ont pas changé. Cinq nouveaux corps ne contiennent aucun des diagnostics recherchés ; cela ne prouve pas qu’ils sont correctement reconstruits.

Les deux nouveaux corps avec marqueurs d’instruction invalide sont deux entrées de l’inventaire du fournisseur pour Android V1.5 ARM32 :

| Image | Adresse dans le profil analysé | SHA-256 du corps | Marqueurs |
|---|---|---|---|
| android-v1_5-arm32 | 0x2271a4 | d5732b0f5570f0159eb0105559739df3b451a71dd04bc6e48d132b8754feeb73 | 2 Bad instruction, 1 halt_baddata |
| android-v1_5-arm32 | 0x2271fc | 2a80d751896fc89533f41f85eebfec01d6f3d940104d3f8521176cf0b243932a | 2 Bad instruction, 1 halt_baddata |

Une entrée du fournisseur et un fichier écrit ne suffisent pas à établir une frontière de fonction réelle. L’étude des sections exécutables constitue une preuve séparée. Les adresses de ce tableau conservent le repère du profil d’analyse et ne sont pas présentées comme des adresses d’exécution observées.

Le [relevé des 17 nouveaux corps](../analysis-data/pseudocode-new-body-diagnostics-20261205T1442Z.json) conserve leurs images, adresses, tailles, SHA et comptes. Il ne contient pas les corps bruts.

## Préservation et portée de la vérification

La chaîne contrôlée relie les snapshots T1412Z, T1428Z et T1442Z. Elle comporte **20 transitions d’index acceptées**, certaines images ayant été reprises dans les deux vagues. Pour chaque changement d’index, le contrôle a confronté l’identité de la cible, le fournisseur et le profil, le SHA de l’index source, l’absence d’anomalie de préservation, l’affirmation de conservation de l’export source et l’égalité entre le nombre d’anciens fichiers écrits et le nombre préservé. Les index inchangés conservent leur observation antérieure.

Cette chaîne se fonde sur les mesures indépendantes déjà enregistrées pendant les reprises. Le cache final ne prétend pas effectuer une nouvelle relecture physique de tous les anciens corps. Le rapport sépare explicitement les 17 nouvelles lectures des 184 208 réutilisations. Les 184 225 SHA de corps sont distincts dans ce snapshot ; la méthode permet néanmoins qu’un même SHA apparaisse dans plusieurs images et garde alors des comptes de fichiers par image.

Le dénominateur applicatif du fournisseur reste **154 026 entrées non externes** : 154 022 corps écrits et 4 échecs. Les wrappers conservent 387 échecs supplémentaires. Les avertissements textuels ne retirent pas un fichier de l’inventaire et ne transforment pas les 391 échecs restants en succès ou en symboles externes. Le relevé natif final contient 23 136 entrées externes, comptées séparément. Ces comptes d’export ne constituent pas une mesure de la totalité du code réellement présent.

## Pourquoi le compteur historique WARNING: diffère

Le compteur historique cherche la chaîne exacte et sensible à la casse WARNING:. Dans le snapshot final, il trouve 41 304 fichiers applicatifs et 7 964 fichiers de wrappers. L’audit plus large, insensible à la casse et tolérant certains espaces, en relève respectivement 41 327 et 7 983 : écarts de 23 et 19 fichiers.

Ces écarts étaient déjà présents avant les reprises. Ils reflètent des règles de recherche différentes. Ils ne sont pas une preuve de défauts supplémentaires du décompilateur : les motifs peuvent notamment correspondre à des chaînes présentes dans le programme.

## Limites d’interprétation

Les règles sont des expressions régulières appliquées au texte UTF-8 ; ce n’est pas un analyseur lexical du C. Des chaînes ou commentaires peuvent produire des faux positifs, et des formulations non reconnues peuvent être manquées. Un enregistrement WARNING est délimité par le prochain WARNING, la fermeture du commentaire ou la fin du fichier. « Autre WARNING » désigne un enregistrement ne correspondant à aucun des cinq motifs nommés ; ce n’est pas un classement de gravité.

Les catégories peuvent se chevaucher, les occurrences ne correspondent pas nécessairement à des problèmes distincts et les fichiers sans motif ne sont pas certifiés corrects. Aucun pourcentage de couverture sémantique ou matérielle n’est dérivé de ces nombres. La couverture sémantique reste inconnue.

## Reproduction et intégrité des preuves

Le collecteur initial et final est le même : audit_pseudocode_warnings.py, SHA-256 **f0ac4c9407925e60a2448ad00568c1f1ba16043dd7a018d2e79c5ae2d3922990**. La spécification de recherche porte le SHA **f70521eb89b74f30523ac026164c2df4c5c14ce27712347ebfebfba373876141**.

| Preuve | SHA-256 |
|---|---|
| Snapshot T1442Z | eb8de070639ee0f7d9b9907f807b53605643edec558db5a73d9174420e63c774 |
| Relevé final des diagnostics | 65b044be3aacda1d53d38f8ae206cbca0d4f9cf7d6f944e5847a6beaa43e59cc |
| Chaîne de préservation | 0628779fcbe517109366ea87e815e9afc2ffb9a947a568f10f42464acb972159 |
| Métadonnées des 17 nouveaux corps | ff53c03f47e0f062f889e0bd3261718d350a77ac4284d78095838ab8b9766926 |
| Cache final conservé sur CT107 | 187e1cec673cf6fbe466209d54a8e1cccec8fb4033f7db9abf55e5a4726d21ec |
| Références des corps conservées sur CT107 | b5ce5392a948764dba18ddb64243588aac5a78a8c776bc2d9ccd35c461a7ce18 |

Le cache et les références compressés restent dans /data/analysis/reports/pseudocode-warning-audit-20261205T1442Z/. Ils contiennent les hashes et métadonnées diagnostiques ; les corps bruts ne sont pas inclus dans les livrables GitHub.

Le [comparateur](../scripts/compare_pseudocode_warning_audits.py) reproduit le delta à partir des deux rapports JSON sans lire de pseudocode ni appeler de fournisseur natif :

~~~sh
python3 scripts/compare_pseudocode_warning_audits.py \
  analysis-data/pseudocode-warning-audit-20261205T1412Z.json \
  analysis-data/pseudocode-warning-audit-20261205T1442Z.json \
  --snapshot analysis-data/decompilation-corpus-manifest-20261205T1442Z.json \
  --preservation-chain analysis-data/pseudocode-warning-preservation-chain-20261205T1442Z.json \
  --new-body-metadata analysis-data/pseudocode-new-body-diagnostics-20261205T1442Z.json \
  --output analysis-data/pseudocode-warning-audit-delta-20261205T1442Z.json
~~~

Le comparateur a été exécuté sur les preuves finales : les identités, profils, cohortes, additions par image, totaux par groupe, hashes du cache et nombre de nouveaux corps concordent. Les trois preuves distantes ont été recopiées sans modification après l’indisponibilité du workspace local. Cette note et le comparateur ont ensuite été finalisés sur OpenTerminal ; cela n’a pas relancé l’audit des corps.
