# Qualité des exports natifs — snapshot T1412Z du 5 décembre 2026

> **Latest extension — T1848Z:** the [four newly recovered Windows bodies](REMAINING_WINDOWS_EXPORT_CLOSURE_2026-12-05.md) have been read/hashed and classified under the existing rules. The [new audit](../analysis-data/pseudocode-warning-audit-20261205T1848Z.json) reuses 184,225 earlier file diagnostics under the preserved SHA chain. Four new references and four new SHA values add zero motifs: 41,327 application files and 70,895 WARNING records remain unchanged. The application file denominator is now 154,026. Earlier snapshot-specific results below remain historical; these diagnostics do not measure semantic correctness.


> **Complément final T1442Z :** le [nouvel audit](../reports/PSEUDOCODE_WARNING_FINAL_AUDIT_2026-12-05.md) distingue 17 nouveaux corps relus/hashés et 184 208 diagnostics repris du cache sous la chaîne de préservation. Il relève 41 327 fichiers applicatifs avec motifs sur 154 022 corps. Les chiffres ci-dessous conservent explicitement leur référence historique T1412Z.

## Conclusion et périmètre figé

Les exports sont traçables par leurs index, profils et empreintes. Cela ne
suffit pas à établir que chaque corps décrit correctement une fonction du
logiciel, ni que toutes les fonctions ont été découvertes. Deux relevés
complémentaires précisent ces limites : le placement des entrées dans les
ELF et les diagnostics textuels présents dans les fichiers de pseudocode.

**Les nombres ci-dessous concernent exclusivement le snapshot
`decompilation-corpus-manifest-20261205T1412Z.json`**, SHA-256
`b9da86111de83ad8daf458695f00d09bd2af5ccdf3f54f91e2c9ae3ef6b994e9`.
La campagne de reprise est encore en cours au moment de cette synthèse.
Ces nombres ne sont donc pas présentés comme des compteurs live ou comme
le résultat final de cette campagne. Un relevé ultérieur devra conserver
son propre snapshot et indiquer les différences de méthode.

Sources directement lues pour cette synthèse :

| Relevé | Périmètre | SHA-256 |
|---|---|---|
| [Entrées de fonctions et sections ELF](../analysis-data/elf-function-entry-section-audit-20261205.json) | Huit images applicatives Android ; correspondance des adresses et placement des entrées | `5a5734f5a167afbe925ecab98340be0222288a350c0f2534e464da772629130f` |
| [Diagnostics du pseudocode T1412Z](../analysis-data/pseudocode-warning-audit-20261205T1412Z.json) | 20 images applicatives principales et 9 wrappers | `5dd9122052477eb0e7dcf94249dd066856718a87bec5c9f1b32efde8bf8e4b71` |
| [Comparaison des motifs de recherche](../analysis-data/pseudocode-warning-pattern-comparison-20261205.json) | Écart avec le marqueur historique exact `WARNING:` | `3d0f14369c5c1478689762ace8d3bd8903816ec343bb69e8c5569625cd1fe2d1` |

Les huit identités de cible et d'index du relevé ELF concordent avec celles
du relevé de diagnostics. Cette synthèse ne retire aucune entrée, ne
reclasse aucun statut et ne modifie aucun dénominateur.

## 1. Correspondance Ghidra/ELF : ce qui est établi

Le relevé rapproche des symboles de fonction définis dans l'ELF et les
entrées correspondantes du fournisseur. Un décalage constant dominant est
corroboré par les symboles concordants :

`adresse virtuelle ELF = adresse du Listing Ghidra − décalage d'analyse`.

Le tableau reprend les champs `address_mapping` et
`entry_status_counts_by_section` de la preuve. Les nombres d'ancres sont
des correspondances de symboles, pas des fonctions dont le comportement
aurait été validé.

| Image Android | Décalage d'analyse | Ancres concordantes | Entrées `written` en `.rodata` | Entrées `failed` en `.rodata` |
|---|---:|---:|---:|---:|
| V1.4 ARM64 | `0x100000` | 2 238 | 0 | 0 |
| V1.4 ARM32 | `0x10000` | 1 791 | 2 | 0 |
| V1.4 x86 | `0x10000` | 2 238 | 0 | 0 |
| V1.4 x86-64 | `0x100000` | 2 238 | 0 | 0 |
| V1.5 ARM64 | `0x100000` | 2 266 | 0 | 0 |
| V1.5 ARM32 | `0x10000` | 1 817 | 0 | 2 |
| V1.6 ARM64 | `0x100000` | 2 284 | 0 | 0 |
| V1.6 ARM32 | `0x10000` | 2 284 | 10 543 | 0 |

Pour `EM_ARM`, le bit Thumb d'un symbole `STT_FUNC` est normalisé par
`st_value & ~1` afin d'obtenir l'adresse d'octet. L'adresse du Listing
Ghidra reste inchangée. Un nom automatique `FUN_…` ne suffit pas à
déterminer le mode ARM/Thumb ; le relevé laisse ce mode inconnu lorsque
l'ancrage manque.

Ces correspondances soutiennent le passage entre les deux espaces
d'adresses. Elles ne mesurent pas une base ASLR à l'exécution et ne
valident ni les bornes, ni les instructions, ni le graphe de contrôle de
toutes les fonctions sans symbole. Le classement porte uniquement sur
**l'entrée** de chaque fonction, pas sur l'intégralité de son corps.

## 2. Le cas V1.6 ARM32 : `.rodata` et segment exécutable

Pour cette image, l'index contient **25 332 sorties `written`**. Leur
placement d'entrée est : 6 384 dans `.plt`, 7 484 dans `.text`,
**10 543 dans `.rodata`**, et 921 hors correspondance de section certaine.
Le statut `failed` concerne une autre entrée dans `.text`. Ces chiffres
proviennent directement du relevé ELF, sans changement de classement.

La section `.rodata` porte les flags **`0x2` (`SHF_ALLOC`)** et ne porte
pas `SHF_EXECINSTR`. Elle est pourtant entièrement contenue dans un
segment `PT_LOAD` dont les flags sont **`0x5`, lecture et exécution** :

- `.rodata` : intervalle ELF `[0x26F3C8, 0x80362C)` ;
- segment contenant : intervalle de fichier mappé `[0, 0x80362C)`.

Les flags de section et les permissions déclarées du segment sont deux
informations distinctes. Leur combinaison explique pourquoi « entrée
hors section marquée exécutable » ne signifie pas automatiquement
« adresse hors segment chargeable exécutable ». Les permissions ci-dessus
sont celles des en-têtes ELF ; aucune carte mémoire d'un processus en
cours d'exécution n'a été observée.

L'exemple `FUN_002cf568` est enregistré à l'adresse Ghidra `0x2CF568`,
soit l'adresse ELF `0x2BF568` après retrait du décalage `0x10000`.
Il est dans `.rodata`, à l'intérieur du segment R+X, et son mode ARM/Thumb
reste inconnu dans cette classification.

**La concentration de 10 543 entrées demande une revue ciblée. Elle ne
permet pas de conclure que toutes sont de fausses fonctions.** Une telle
conclusion exigerait notamment de contrôler les octets, le mode de
décodage, les références et le flux de contrôle. Inversement, la présence
dans un segment R+X ne valide pas ces fonctions : le fournisseur peut
aussi interpréter des données comme des instructions.

Certains échantillons de la catégorie `<unmapped-or-ambiguous>` portent
des noms `<EXTERNAL>::…`. Pour chacune des huit images, le nombre de
sorties `written` de cette catégorie est égal au nombre d'entrées
`external` relevées séparément. Cette concordance et les noms
échantillonnés sont compatibles avec des représentations synthétiques
d'imports dans l'analyse ; il s'agit d'une interprétation bornée, pas
d'une identification individuelle de toutes ces sorties. Le classement
observé ne démontre pas que du code machine correspondant existe à ces
adresses dans l'ELF. Les lignes restent dans l'inventaire ; aucun retrait
automatique n'est déduit ici.

## 3. Diagnostics : fichiers concernés et occurrences

Le [rapport détaillé du scanner](../reports/PSEUDOCODE_WARNING_AUDIT_2026-12-05.md)
décrit une lecture avec vérification SHA de **184 208 fichiers écrits**,
répartis en **154 005** sorties des images principales et **30 203**
sorties des wrappers. Pour ce relevé initial, aucun diagnostic n'a été
repris sans relecture des corps. Les 29 index ont été vérifiés avant et
après le scan.

| Population T1412Z | Fichiers écrits examinés | Fichiers avec au moins un diagnostic retenu | Enregistrements `WARNING` |
|---|---:|---:|---:|
| 20 images applicatives principales | 154 005 | 41 315 | 70 881 |
| 9 wrappers | 30 203 | 7 983 | 17 966 |

Le classement principal/wrapper utilise l'univers explicite des images
et les empreintes des cibles. Les wrappers ne sont pas ajoutés au
dénominateur des 20 images principales.

| Catégorie textuelle | Fichiers principaux | Occurrences principales | Fichiers wrappers | Occurrences wrappers |
|---|---:|---:|---:|---:|
| `Bad instruction` ou `halt_baddata` | 7 646 | 22 950 | 2 504 | 8 111 |
| Table de saut non récupérée | 7 571 | 7 862 | 3 441 | 3 573 |
| Saut indirect traité comme appel | 7 571 | 7 862 | 3 441 | 3 573 |
| Bloc inatteignable | 1 098 | 3 197 | 707 | 2 155 |
| Autre enregistrement `WARNING` | 35 284 | 36 662 | 2 588 | 3 358 |

Les colonnes « fichiers » comptent au plus une fois un fichier par
catégorie. Les catégories se chevauchent et ne doivent pas être
additionnées pour obtenir un nombre de fichiers distincts. Pour
`Bad instruction`/`halt_baddata`, la colonne « fichiers » représente
l'union ; les occurrences additionnent les deux marqueurs. Un même
problème peut donc produire plusieurs occurrences. L'égalité des deux
comptes de saut ne démontre pas à elle seule une identité de sites.

« Autre WARNING » désigne les enregistrements qui ne correspondent à
aucun motif nommé ; ce n'est pas une catégorie de gravité. Le scanner est
textuel, insensible à la casse, et n'est pas un analyseur syntaxique C.
Les chaînes et commentaires peuvent produire des faux positifs, et des
formulations non reconnues peuvent être manquées.

Le marqueur historique exact `WARNING:` donnait 41 292 fichiers
principaux et 7 964 fichiers wrappers. La règle actuelle ajoute 23 et
19 fichiers, comme le documente la
[comparaison des motifs](../analysis-data/pseudocode-warning-pattern-comparison-20261205.json).
Ces écarts sont des différences de recherche, pas des défauts
supplémentaires indépendamment démontrés.

Le relevé agrégé ne fournit pas l'intersection entre les 10 543 entrées
ARM32 en `.rodata` et les catégories de diagnostics. Il ne faut donc pas
attribuer les avertissements de l'image à ces seules entrées, ni déduire
combien de ces entrées seraient correctes par soustraction.

## 4. Quatre questions qui restent distinctes

| Question | Ce que ces relevés permettent d'établir | Ce qu'ils ne prouvent pas |
|---|---|---|
| Intégrité et provenance | Identités de cible/index/profil et fichiers conformes aux empreintes relevées | Justesse du pseudocode |
| Diagnostics et placement | Présence de motifs définis et localisation des entrées après correspondance d'adresses | Nombre de fonctions incorrectes ou degré de gravité |
| Validité sémantique | Des hypothèses et des priorités de contrôle peuvent être formulées | Types, conditions, bornes et comportement fidèlement reconstruits pour chaque fonction |
| Découverte exhaustive | L'inventaire effectivement énuméré par le fournisseur est mesurable | Toutes les fonctions et tous les chemins du logiciel ont été trouvés |

Une sortie sans avertissement peut encore être erronée ou incomplète.
Une sortie avec avertissement peut contenir des informations exploitables,
à confronter aux instructions et aux autres preuves. Un inventaire de
fournisseur entièrement exporté peut encore inclure des imports, des
thunks ou des artefacts de découverte, et manquer du code réel.

Ce rapport ne calcule donc ni pourcentage de justesse, ni nombre corrigé
de fonctions, ni nouveau dénominateur. Une mise à jour après la reprise
devra identifier son snapshot, garder la version des motifs et distinguer
les fichiers fraîchement relus des diagnostics réutilisés par SHA depuis
le cache. Aucun résultat de reprise encore en cours n'est anticipé ici.
