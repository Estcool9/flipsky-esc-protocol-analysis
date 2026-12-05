# Travaux restants — des exports natifs au client de remplacement

## Mise à jour courante — T1848Z

Les [quatre derniers exports applicatifs Windows](REMAINING_WINDOWS_EXPORT_CLOSURE_2026-12-05.md) sont désormais récupérés après qualification native. Le [snapshot T1848Z](../analysis-data/decompilation-corpus-manifest-20261205T1848Z.json) contient **154 026 / 154 026 corps applicatifs recensés et zéro échec applicatif** ; les 387 échecs des enveloppes restent séparés dans le [registre courant](../analysis-data/remaining-work-ledger-20261205T1848Z.json). Aucun dénominateur n'a été réduit.

Le [contrat de réception CAN V1.7](WINDOWS_V1_7_CAN_RECEIVE_ASSOCIATION_2026-12-05.md) établit une association côté hôte par objet partagé et signaux d'ACK, sans identifiant cible explicite dans les signatures étudiées. L'identité physique des réponses et le comportement de la passerelle restent ouverts. Le score historique de préparation reste 72,6 %.

Les sections de référence T1428Z/T1442Z ci-dessous sont conservées pour la traçabilité. Les tâches sémantiques R2–R8 restent ouvertes ; R1 couvre maintenant la troisième campagne achevée.


**État de référence : 5 décembre 2026, 14:28:47 UTC (18:28:47 à La Réunion).**
Rédaction le 5 décembre à 14:35 UTC (18:35 à La Réunion), avant réception du
ledger de clôture de la dernière vague à 180 secondes. Les tâches ci-dessous
sont des propositions d'issues GitHub avec critères d'acceptation ; elles ne
constituent pas une nouvelle estimation d'avancement.

## Complément de clôture — T1442Z

Le [relevé final](APPLICATION_DEADLINE_RETRY_RESULTS_2026-12-05.md) clôt les deux campagnes. Les six dernières tentatives sont acceptées ; le [snapshot T1442Z](../analysis-data/decompilation-corpus-manifest-20261205T1442Z.json) conserve **154 022/154 026 corps applicatifs et quatre deadlines**. Ces quatre entrées sont les Windows explicitement non sélectionnés dans le tableau historique ci-dessous. Les 387 échecs des wrappers restent séparés. Le [ledger final](../analysis-data/remaining-work-ledger-20261205T1442Z.json) conserve les états et catégories exacts. R1 est clos ; les tâches sémantiques et de validation R2–R8 restent ouvertes.

## Référence figée et dix entrées à conserver

Le [snapshot T1428Z](../analysis-data/decompilation-corpus-manifest-20261205T1428Z.json)
a pour SHA-256 `973d8dfe16cb991392178344b2326b2e3f0e1d522eed2a1450635cb1332312ac`.
Il conserve dix lignes applicatives `failed/deadline`, une dans chacune des
images ci-dessous. Les adresses sont celles des index d'analyse, pas des
adresses runtime mesurées. Les préfixes SHA identifient les images ; les hashes
complets, profils et index figurent dans le snapshot.

| Image applicative | SHA-256 de l'image, préfixe | Entrée conservée à T1428Z | Sélection de la dernière vague |
|---|---|---|---|
| Android V1.4 x86 | `2ac39d1ee972` | `0xff3e0`, `Ui_frameRealtime::setupUi` | Sélectionnée, résultat non consolidé ici |
| Android V1.5 ARM32 | `72a6f9812159` | `0xba870`, `Ui_frameRealtime::setupUi` | Sélectionnée, résultat non consolidé ici |
| Android V1.6 ARM32 | `8ba92821d131` | `0xf0d48`, `Ui_frameRealtime::setupUi` | Sélectionnée, résultat non consolidé ici |
| macOS V1.6 | `83679e6dbe8d` | `0x100019660`, `Ui_frameRealtime::setupUi` | Sélectionnée, résultat non consolidé ici |
| Windows V1.4 20240826, dérivé restauré | `43c25db8fd50` | `0x4bb1d0`, `FUN_004bb1d0` | Sélectionnée, résultat non consolidé ici |
| Windows V1.7 20261029, original VFS | `e0cb1d84b8e2` | `0x4dfc50`, `FUN_004dfc50` | Sélectionnée, résultat non consolidé ici |
| Windows V1.5 20250511, dérivé restauré | `2db71ada2b39` | `0x4d5910`, `FUN_004d5910` | **Non sélectionnée** |
| Windows V1.6 20251014, dérivé restauré | `05b95a5b6375` | `0x4da290`, `FUN_004da290` | **Non sélectionnée** |
| Windows V1.6 20260806, original VFS | `2142b1e55b161` | `0x4daa00`, `FUN_004daa00` | **Non sélectionnée** |
| Windows V1.6 20260912, original VFS | `fa081ee4c8ae0` | `0x4daa00`, `FUN_004daa00` | **Non sélectionnée** |

La sélection figée est enregistrée dans
`final-code-retry-eligibility-20261205.json`, SHA-256
`235e64d61973f47a331517a5def73d1807fba9e819a2bbaf5b256968a4abb048`.
Les six images sélectionnées peuvent encore changer d'état après ce snapshot.
Les quatre images non sélectionnées n'ont pas de résultat à 180 secondes à
interpréter ; leur deadline conservée ne devient pas un « échec final à 180 s ».

Les [reçus de la première reprise](../analysis-data/application-deadline-retry-campaign-20261205/)
distinguent les états de job des lignes de fonction : les deux VFS Windows
V1.6 ont reçu `provider_error` / `cancelled`, et V1.7
`not_started_budget`. Leurs index canoniques antérieurs sont conservés.
Un job annulé ou non commencé ne constitue pas un nouveau résultat de
décompilation de la fonction.

## Contrats acquis à réutiliser

Les [priorités courantes](ROADMAP.md) et le [statut](STATUS.md) ferment déjà
les contrats locaux suivants dans leurs périmètres documentés : trames et
CRC FTESC, ordre `ValueSeque`, [DA32 strict](DA32_NATIVE_CONTRACT_2026-12-05.md),
[préfixe CAN V1.7](WINDOWS_V1_7_CAN_IMPORT_RESOLUTION_2026-12-05.md),
[appels BLE V1.7](WINDOWS_V1_7_BLE_IMPORT_RESOLUTION_2026-12-05.md),
[footer et ACK/retries firmware Windows V1.7](WINDOWS_V1_7_FIRMWARE_STREAM_2026-12-05.md),
ainsi que [copies UUID/MCU et préfixe CAN des trois V1.6 Windows](WINDOWS_V1_6_QBYTEARRAY_CONTRACTS_2026-12-05.md).
Leur preuve native locale n'établit pas à elle seule une transaction matérielle.
Les anciennes interprétations de ces imports Qt comme « fonctions protégées »
sont supersédées : elles ne doivent pas recréer des tickets d'algorithme inconnu.

## Backlog proposé

### R1 — Clore le ledger d’export — achevé pour les trois campagnes

Les [résultats cumulatifs](APPLICATION_DEADLINE_RETRY_RESULTS_2026-12-05.md) et la [clôture Windows](REMAINING_WINDOWS_EXPORT_CLOSURE_2026-12-05.md) relient les reçus, mesures, identités, profils, index et anciennes sorties. Les trois campagnes ont récupéré les 21 échecs applicatifs présents à T1412Z. La dernière ajoute quatre corps tout en préservant 7 178 anciens fichiers. Les annulations historiques restent traçables. Les 387 échecs d'enveloppes et la reconstruction sémantique conservent leurs propres périmètres.

### R2 — Reconstruire les grandes fonctions UI par contrats vérifiables

**Avancée partielle — 5 décembre :** la [carte native de frameRealtime](REALTIME_UI_STATIC_CONTRACT_2026-12-05.md) établit 90 champs nommés, 106 appels de configuration et 31 appels de texte/traduction dans chacun de cinq builds Windows. Les tuples récupérés sont identiques dans cette projection, sans preuve d'équivalence de l'interface complète. Les 38 arguments non établis, 24 cibles indirectes et sept classes inconnues restent visibles. Les parents, layouts, gestionnaires, signaux et bindings continuent de relever des critères ci-dessous. Les bornes de widgets ne sont pas ajoutées aux codecs du protocole.


**Preuve manquante :** comportement complet des constructeurs UI concernés,
y compris arbre de widgets, propriétés, connexions signaux/slots et valeurs
initiales. Le nom symbolisé des quatre cibles ELF/Mach-O ne donne pas leur
implémentation. Sous Windows V1.4/V1.7, l'attribution UI vient du
[caller, du prologue et des imports GUI vérifiés](../reports/WINDOWS_REALTIME_UI_RETRY_QUALIFICATION_2026-12-05.md),
pas d'un symbole COFF récupéré.

**Acceptation :** produire par build une carte widget/propriété/action liée
aux ressources, chaînes, métadonnées Qt et plages d'instructions pertinentes,
avec les branches encore inconnues. Utiliser les versions dont les exports
sont disponibles pour formuler des comparaisons, puis prouver les
correspondances avant de les reporter. Les quatre Windows autrefois non
sélectionnés ont maintenant leurs entrées, callers et imports Qt qualifiés
dans la [clôture Windows](REMAINING_WINDOWS_EXPORT_CLOSURE_2026-12-05.md) ;
le nom source `setupUi` n'est toujours pas présenté comme un symbole COFF récupéré. La réussite d'un export immense
ne ferme pas ce ticket sans reconstruction de ses contrats.

### R3 — Qualifier les entrées `.rodata`, les imports synthétiques et les diagnostics

**Preuve manquante :** nature et limites de chaque groupe d'entrées ambiguës.
L'[audit de qualité T1412Z](NATIVE_EXPORT_QUALITY_2026-12-05.md) reste figé
séparément : Android V1.6 ARM32 y compte 10 543 entrées `written` placées dans
`.rodata`, sans `SHF_EXECINSTR`, mais dans un segment `PT_LOAD` R+X. Cette
combinaison ne prouve ni code valide partout, ni fausse fonction partout.

**Acceptation :** conserver pour les groupes examinés le mapping
Ghidra/ELF, le mode ARM/Thumb établi ou inconnu, les symboles, relocations,
callers et motifs de données qui justifient le classement. Les entrées non
mappées dont le nombre coïncide avec celui des externes restent séparées :
une égalité de comptes ne prouve pas une identité ligne par ligne. Relever
les diagnostics comme observations, avec leurs chevauchements ; ne pas
soustraire automatiquement ces entrées ou warnings des dénominateurs.

### R4 — Établir l'appartenance du code et le périmètre à reconstruire

**Preuve manquante :** registre sémantique distinguant code applicatif,
framework, dépendance tierce, import/thunk, wrapper, données candidates et
inconnu. Les [20 images principales](DISTRIBUTION_SCOPE_BEYOND_MAIN_IMAGES_2026-12-05.md)
n'englobent pas toutes les bibliothèques, plugins et ressources distribués.

**Acceptation :** chaque attribution cite une preuve indépendante du seul
nom de fichier ; les cas incertains restent explicites. Associer aux modules
utiles une décision de remplacement, réutilisation documentée ou exclusion
du produit visé, avec contrats d'entrée/sortie et provenance par version.
Une version QtCore auto-identifiée ne prouve pas un binaire upstream intact.
Ce registre ne doit pas se transformer en campagne de décompilation massive
des dépendances.

### R5 — Fermer les contrats encore nécessaires à un client réel

**Preuves manquantes :** association profil/SKU/firmware et marqueur de
configuration ; champs de réponses encore inconnus ; corrélation des
réponses d'esclaves CAN ; états BLE de file, déconnexion et reconnexion ;
préconditions et récupération d'une mise à jour firmware sur le contrôleur.

**Acceptation :** une fiche par contrat et build, avec appels natifs/callers,
champs et transitions démontrés, contre-exemples éventuels et comportement
encore inconnu. Distinguer les blocs applicatifs BLE de 20 octets du MTU
effectivement négocié. Réutiliser les footers, ACK et retries déjà établis ;
ne pas transférer un résultat Android vers Windows, ni déduire une taille
UUID canonique de la copie locale de DATA. L'identification d'une image
firmware compatible et l'acceptation de sa mise à jour exigent leur propre
preuve.

### R6 — Constituer des captures de référence et des replays exploitables

**Preuve manquante :** traces réelles rattachées à un outil, un build, un
contrôleur et une version firmware connus. L'[API de capture hors ligne](OFFLINE_CAPTURE_INTEGRATION.md)
et les codecs existent déjà.

**Acceptation :** conserver le hash des octets, le transport, le sens TX/RX,
les segments, les horodatages disponibles et les actions observées ; annoter
requêtes, réponses et états attendus. Réutiliser `CaptureDecoder`, un flux
par direction, et sélectionner explicitement FTESC ou VESC. Alimenter un
replay/faux ESC avec ces fixtures pour vérifier les nouvelles intégrations,
notamment fragments, pertes signalées, erreurs et délais observés. Distinguer
une fixture synthétique d'une capture et une réussite de parsing d'une
validation du comportement du contrôleur.

### R7 — Valider sur matériel une matrice de compatibilité bornée

**Preuve manquante :** observations physiques reproductibles sur les
modèles/SKU et firmwares exacts revendiqués.

**Acceptation :** commencer par connexion et lecture d'identité/télémétrie,
puis consigner séparément les scénarios de configuration, routage CAN,
déconnexion et mise à jour effectivement vérifiés. Pour chaque cellule,
publier le montage, les versions, les captures, le résultat et les limites.
Une cellule non testée reste inconnue ; aucun test hors ligne ni succès sur
un modèle ne vaut preuve de compatibilité de toute la gamme.

### R8 — Intégrer un premier client reproductible à partir des contrats acquis

**Travail restant :** application, transports vivants, planification des
requêtes et adaptateurs versionnés autour des bibliothèques hors ligne.

**Acceptation :** livrer une construction reproductible avec sélection
explicite de famille/version, connexion en lecture seule, télémétrie,
journal et replay. Les vues de configuration consomment les métadonnées et
l'ordre `ValueSeque` établis ; les types et erreurs conservent leurs domaines
documentés. Les fonctions CAN, écritures de configuration et mise à jour
s'ajoutent avec leurs contrats de réponse/récupération et leurs preuves de
validation. Une fonction inconnue doit être affichée comme indisponible ou
non validée, sans résultat de succès inventé. Les différences FTESC/VESC,
y compris [DA32/float32 auto](DA32_VESC_FLOAT32_AUTO_COMPARISON_2026-12-05.md),
restent explicites dans les adaptateurs et les données de capture.

Ce backlog ne lance aucune analyse native, aucun exécutable ni aucun essai
matériel. Le tableau historique conserve T1428Z ; le complément de clôture et R1 sont liés à T1442Z. Les diagnostics de qualité cités conservent leur propre snapshot T1412Z.
