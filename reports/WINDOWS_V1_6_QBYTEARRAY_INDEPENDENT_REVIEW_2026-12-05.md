# Revue indépendante — contrats QByteArray Windows V1.6

**Verdict : les trois contrats statiques sont confirmés.** La preuve finale revue porte le SHA-256 `f7b47fbd2770876c7d86940ad48d57433ca8b82de7a90c258dfa9a0b9de437b3`. Elle remplace la collecte initiale `006ab2a08c3bea6f198477276f7833da3067586299967cacacb842d78c830a4a`, dont la liste d'imports omettait les chargements par `MOV` avant les appels par registre. Cette omission est corrigée dans la preuve finale.

## Méthode indépendante

Le script de revue [review_v16_qbytearray_contracts.py](../scripts/review_v16_qbytearray_contracts.py) lit directement les fichiers conservés sur l'hôte d'analyse. Il n'importe ni le collecteur principal, ni `pefile` : les en-têtes PE32, tables de sections et tables d'imports sont relus avec `struct`. Capstone redécode chaque instruction enregistrée. Aucun binaire n'est exécuté ; aucun décompilateur, matériel ou service REA natif n'est sollicité.

Les contrôles ont vérifié **6 identités d'images, 9 sections entières, 3 index, 24 exports et 27 fenêtres contenant 619 instructions**. Chaque instruction correspond aux octets du dérivé et du wrapper. Les sections `.text`, `.rdata` et `.idata` sont égales, aux mêmes RVA, pour chaque paire. Les noms d'imports ont été relus depuis les tables PE et leurs enregistrements Hint/Name, indépendamment de la liste d'imports du collecteur. Le détail est conservé dans `windows-v1_6-qbytearray-independent-review-20261205.json`.

La provenance des dérivés reste distincte : **20251014 utilise une restauration des métadonnées pour l'analyse** ; 20260806 et 20260912 utilisent des exécutables VFS extraits exactement. L'égalité des trois sections établit la propagation des octets étudiés au wrapper ; elle ne transforme pas le dérivé restauré en original complet.

## Résultats

| Build | Import `replace(int,int,const QByteArray&)` | Appel CMD22 | Appel branche CMD21 | Import `prepend(char)` |
|---|---:|---:|---:|---:|
| 20251014 | `0xB7C178` | `0x493423` | `0x494AF4` | `0xB7C174` |
| 20260806 | `0xBD9318` | `0x493943` | `0x495014` | `0xBD9314` |
| 20260912 | `0xC53318` | `0x493943` | `0x495014` | `0xC53314` |

Toutes les adresses du tableau sont des **VA pour une base PE de `0x400000`**, non des RVA. Les trois slots `replace` désignent `_ZN10QByteArray7replaceEiiRKS_` dans `Qt5Core.dll` ; les trois slots `prepend` désignent `_ZN10QByteArray7prependEc`.

### CMD22 : transmission de l'argument entier

Le chemin émetteur construit un tableau vide, ajoute l'octet `0x22`, puis appelle `replace(1,16,argument)`. L'argument source est le `QByteArray` reçu par la méthode, transmis par référence. Dans l'overload Qt identifié, `len` est la longueur du segment à remplacer dans la destination. Ici la position vaut déjà la taille de destination, soit un octet : la suppression ne retire rien et l'insertion ajoute la taille entière du tableau source. Le résultat de construction est donc `22 | argument`, sans découpage implicite à 16 octets, padding ni transformation cryptographique dans cet appel.

La méthode peut retourner immédiatement lorsque le compteur en `this+0x2C` est positif ; le contrat ci-dessus décrit le chemin qui construit effectivement le message. Une éventuelle enveloppe CAN est ensuite ajoutée par le helper commun. L'absence de limite de taille dans cette primitive n'établit pas les contraintes des producteurs d'arguments ou du contrôleur.

### CMD21 : passage de toute la partie DATA

Le répartiteur copie INFO, extrait son premier octet avec le helper qui effectue `remove(0,1)`, puis sélectionne l'entrée `0x21` de sa table. L'adresse de cette entrée a été vérifiée directement dans les trois images. La branche initialise une destination vide puis appelle `replace(0,12,DATA)` : le résultat est l'intégralité de DATA, puisque la destination vide n'a aucun octet à retirer et que l'insertion utilise la taille source complète.

Le tableau ainsi construit est transmis au helper de signal, qui appelle `QMetaObject::activate` avec **l'index local 1**. La revue n'infère pas son nom dans les trois builds à partir du seul index. Le nom `ftescGetUuidAck` reste limité aux preuves métadonnées déjà établies pour les builds correspondants. Ni taille UUID canonique de 12 octets, ni validation du contenu ne découle de cet appel `replace`.

### CAN : ordre de préfixage confirmé dans les trois builds

Le helper commun teste l'octet en `this+0x0C`. Quand l'enveloppe est active, il charge l'octet bas en `this+0x10`, appelle `prepend(char)` avec cet octet, puis appelle le même import avec `0x10`. Deux préfixages successifs donnent donc `10 | canId_low8 | INFO`.

Dans 20251014, les appels indirects sont `0x4927B1` puis `0x4927BF`, après le chargement du slot à `0x4927A6`. Dans les deux builds de 2026, ils sont `0x492CA4` puis `0x492CB2`, après le chargement à `0x492C99`. Le chemin retourne ensuite vers le traitement commun puis la transmission de l'objet modifié. Cette preuve ferme l'ordre de construction côté hôte ; elle ne valide pas le routage, les réponses ni le firmware d'une passerelle CAN.

## Interprétation Qt et limites

Le source primaire Qt est épinglé à `qt/qtbase` : [5.15.2, commit 40143c1](https://github.com/qt/qtbase/blob/40143c189b7c1bf3c2058b77d00ea5c4e3be8b28/src/corelib/text/qbytearray.cpp), blob `9a72df58d36777236f1ce4141235ddf90df83bc5`. Les corps de `replace(int,int,const QByteArray&)`, `remove(int,int)`, `insert(int,const QByteArray&)`, leur helper d'insertion et `prepend(char)` ont été lus directement. `replace` copie la source, supprime le segment de destination puis insère toute la copie lorsque son chemin optimisé ne s'applique pas. Ce chemin optimisé ne peut pas s'appliquer aux deux destinations observées : `1+16 > 1` et `0+12 > 0`.

Une comparaison supplémentaire avec [Qt 5.14.2, commit 3a6d8df](https://github.com/qt/qtbase/blob/3a6d8df5219653b043bd642668cee193f563ec84/src/corelib/text/qbytearray.cpp) confirme l'égalité textuelle de ces méthodes, ainsi que des deux overloads d'append utilisés et des constructeurs vide/copie. La preuve séparée `qt-qbytearray-5_14_2-vs-5_15_2-20261205.json` contient les blobs, positions et SHA-256 des **9 corps sélectionnés**. Elle ne prétend pas comparer l'intégralité de Qt ni identifier la compilation exacte des DLL livrées.

**Aucun blocage sémantique restant pour ces trois contrats bornés.** Les inconnues restantes concernent les appelants produisant l'argument CMD22, la politique d'authentification, les exigences de taille côté contrôleur, l'identité exacte des bibliothèques liées et les résultats matériels. Cette revue ne fournit aucun pourcentage global de compréhension ou de validation.
