# Windows V1.7 — association des réponses CAN et connexions Qt

**Analyse statique du 5 décembre 2026 à 18:49 UTC (22:49 à La Réunion).**

## Résultat

Pour les chemins de lecture de configuration étudiés, l'application associe la
réponse à un **objet UartComm partagé et à son contexte de sélection**. Les
acquittements moteur/signal et TopFlow transportent une chaîne et un booléen ;
ils ne transportent aucun identifiant CAN ni jeton de requête explicite.
L'attente UI examinée se termine sur le signal nommé, sans comparer ses arguments.

Ce résultat précise le mécanisme côté hôte. **Il ne démontre pas quel esclave a
produit une réponse réelle**, ni la politique du firmware de passerelle face aux
réponses retardées. La corrélation matérielle demeure ouverte. Aucun nouveau
pourcentage global n'est justifié par cette analyse.

Preuves : [JSON reproductible](../analysis-data/windows-v1_7-can-receive-association-proof-20261205.json)
et [script statique](../scripts/inspect_v17_can_receive_association.py).
Le [préfixe TX déjà établi](WINDOWS_V1_7_CAN_IMPORT_RESOLUTION_2026-12-05.md)
reste `0x10 | canId_u8 | INFO`.

## 1. Identité et périmètre exact

| Élément | Identité |
|---|---|
| Application Windows V1.7 originale extraite du VFS | SHA-256 `e0cb1d84b8e2ee836c0a52270e07ee8c6038f4710a5b950b6dfea1bb2394911c`, 11 924 480 octets |
| Index figé des exports utilisés | SHA-256 `e4edc32a7ff267f91f774ed52a9f70431506d941ab6c867c1ff3c8c836c4b723` |
| Profil Ghidra | `b1b804f5100fed6b9b0f45e1166d71dc86deef3a141f64eea214faa2de0197f2` |
| Base PE / architecture | `0x400000` / x86 |
| Preuve JSON | SHA-256 `b97b6a174017226613734fcffd2157bff7464d77a8c13e96daa2a01fee780e92` |
| Script | SHA-256 `66ddf6fb3c49ac39ab14acfa036fe7c775a7dce4566ecc35c2123c57e26eee47` |

Le script re-hashe l'image, l'index et **15 exports sélectionnés**, puis relève
**19 fenêtres alignées, 325 instructions**, sept imports Qt, trois tables
méta-objet et la table de dispatch de 62 commandes. L'index figé est une source
de ces quinze exports ; il ne remplace pas le snapshot global T1442Z ni ses
dénominateurs. Les exports demeurent du pseudocode de fournisseur.

## 2. État de sélection et compteur partagé

Le setter `0x4954D0` écrit l'ID à `UartComm+0x10` si l'argument est positif
ou nul, puis le drapeau à `+0x0C`. Les autres branches traitent le maintien
d'un ancien ID et le cas où aucun ID valide n'existe. Ce setter n'écrit pas
les compteurs de requête dans la fenêtre complète inspectée.

La requête moteur/signal `0x496BF0` teste directement le compteur
`UartComm+0x2C`. Si ce compteur est positif, elle prend le chemin de refus
d'une nouvelle lecture ; sinon elle y copie `+0x24`, construit la commande
`0x1C`, puis utilise le chemin TX commun.

Les octets au début des branches de réponse établissent ensuite :

| Réponse | Entrée de branche | Opération de compteur | Objets de configuration |
|---|---:|---|---|
| `0x1C` | `0x49AB84` | `[UartComm+0x2C] = 0` à `0x49AB8D` | Champs `+0x18` et `+0x1C` |
| `0x3B`, `0x3C` | `0x499E83` | `[UartComm+0x44] = 0` à `0x499E8C` | Champ `+0x20` |

Les compteurs sont effacés **avant** les appels de validation des marqueurs.
Les arguments immédiats sont `0xD2C6EF10` / `0x4879187D` pour moteur/signal
et `0x54464346` pour TopFlow. Ces branches utilisent les objets de configuration
attachés au même UartComm. Aucune clé d'esclave n'est passée à ces appels
sélectionnés.

Le slot `0x481930` charge précisément `FtescLowLevelFace+0x20` comme UartComm,
copie la référence QByteArray et appelle le dispatcher `0x4997A0`.
La table vérifiée en `0x530E68` envoie toujours `0x10` au nettoyage
`0x499C70`. Le dispatcher consomme le premier octet INFO comme commande.

## 3. Ce que les ACK identifient

Les métadonnées Qt natives, corroborées par les wrappers d'activation, donnent :

| Index local UartComm | Signal | Arguments natifs |
|---:|---|---|
| 7 | `ftescMotorSignalReadAck` | `QString ackType, bool pro` |
| 8 | `ftescMotorSignalSecretKeyCheckAck` | `int SecretKeyFlag` |
| 9 | `ftescTopFlowSetupReadAck` | `QString ackType, bool pro` |
| 10 | `ftescTopFlowSecretKeyCheckAck` | `int SecretKeyFlag` |

Les wrappers `0x4BBE60` et `0x4BBEB0` passent respectivement les index
7 et 9 à `QMetaObject::activate`, via l'import identifié `0xF591F0`.
Ils n'ajoutent pas d'argument contenant la cible CAN.

Le signal 7 est également employé par la réponse d'écriture `0x1B`, avec
la chaîne `Write Success`. Son nom seul ne signifie donc pas « réponse de
lecture émise par l'esclave sélectionné ». Le booléen est conservé sous son
nom natif `pro` ; aucune nouvelle signification universelle de succès n'est
déduite ici.

Les réponses de télémétrie et d'énumération ont leurs propres champs
d'identité. Le résultat ci-dessus porte sur les ACK de configuration étudiés,
et ne doit pas devenir une affirmation selon laquelle aucune réponse FTESC
ne contient jamais d'identifiant.

## 4. Séquence UI et attente sans filtre d'arguments

Dans le chemin sélectionné de `0x48CE90` :

1. `0x48D4FE` appelle le setter avec activation et ID choisi.
2. `0x48D510` demande la lecture moteur/signal.
3. `0x48D518` charge la signature `2ftescMotorSignalReadAck(QString,bool)`.
4. `0x48D532` place 200 comme délai.
5. `0x48D541` appelle le helper d'attente `0x4934B0`.

Le transfert du délai est vérifié de l'appelant jusqu'à l'API native :

| Adresse | Instruction / opération | Rôle |
|---:|---|---|
| `0x48D532` | `mov dword ptr [esp+8], 0xC8` | Troisième argument du helper = 200 |
| `0x48D541` | `call 0x4934B0` | Appel du helper d'attente |
| `0x4934E0` | `mov eax, dword ptr [ebp+0x10]` | Relit ce troisième argument |
| `0x4934E3`–`0x4934EA` | Ajustement ESP, modification d'un octet local, `mov ecx, edi` | Aucune écriture d'EAX |
| `0x4934EC` | `mov dword ptr [esp], eax` | Argument inchangé pour l'API |
| `0x4934EF` | `call dword ptr [0xF592E0]` | Import `QTimer::start(int)` |

La fenêtre `wait_timer_construct_and_unmodified_duration`,
`0x4934B0`–`0x4934F5` (borne finale exclue), inclut aussi le constructeur
`QEventLoop(QObject*)` via `0xF591D8` à `0x4934C8` et le constructeur
`QTimer(QObject*)` via `0xF592EC` à `0x4934DA`. L'objet timer construit est
conservé dans EDI puis fourni dans ECX à `start`.

Les huit instructions critiques du passage appelant/callee sont vérifiées
par octets exacts dans le script, en plus du hash intégral de l'image.
Ainsi la valeur **200** atteint `QTimer::start(int)` sans transformation.
L'unité milliseconde relève de l'API Qt ; aucune durée effective ni précision
de planification runtime n'a été mesurée.

Le helper crée une boucle événementielle et un QTimer. Il connecte le signal
fourni par l'appelant directement au slot `1quit()` de la boucle, puis connecte
`2timeout()` au même slot. Il entre dans `QEventLoop::exec` et déconnecte les
deux connexions à la sortie.

Les signatures et l'import `QObject::connect` identifient les arguments
sender/signal/receiver/slot. Il n'existe pas de callback intermédiaire de
comparaison des arguments dans ces deux connexions. Les 200 ms viennent de
l'argument passé à `QTimer::start(int)` ; cette unité ne doit pas être
reportée sur les compteurs internes UartComm.

Une autre routine, `0x493B80`, montre une itération par cible, une lecture et
une attente de `ValueReceivedFromESC()` avec 1 500 ms, puis la restauration
de l'ancien état. Son export vérifié soutient l'interprétation de
séquentialisation ; ses autres branches ne sont pas déclarées reconstruites
à 100 % dans cette preuve.

**Interprétation bornée :** l'application étudiée possède un mécanisme
d'association par contexte et ordre des opérations. Une réponse retardée
ayant le même signal n'est pas distinguée par un jeton cible dans le helper
examiné. Les possibilités d'interférence, de réentrance et de livraison tardive
sont des scénarios à vérifier, pas des défauts matériels observés.

## 5. Correction du sens des connexions Qt historiques

La note [QT_CONNECTION_REGISTRATION.md](QT_CONNECTION_REGISTRATION.md)
inversait les libellés des préfixes legacy. Pour les appels examinés :

- `2...` désigne la signature de **signal** ;
- `1...` désigne la signature de **slot**.

L'import `0xF5933C` est
`QObject::connect(QObject const*, char const*, QObject const*, char const*, Qt::ConnectionType)`.
Il est chargé à `0x483B96`, sauvegardé, puis restauré dans EDI à `0x483C08`.
Les six appels ci-dessous sont effectués par ce registre. Dans cette ABI x86,
`[esp]` est le stockage du résultat Connection ; sender, signal, receiver,
slot et type suivent à `+4`, `+8`, `+0x0C`, `+0x10`, `+0x14`.

| Appel | Émetteur | Signal | Destinataire / slot |
|---:|---|---|---|
| `0x483CD6` | Champ low-level `+0x1C`, uartPackData | `uartPackDataFromESC(QByteArray&)` | Low-level / `uartPackDataFromESC(QByteArray&)` |
| `0x483D0B` | Champ low-level `+0x20`, UartComm | `sendDataToESC(QByteArray&)` | Low-level / `uartCommSendToFtesc(QByteArray&)` |
| `0x483D40` | UartComm | `ftescFirmwareVerRec(FTESC_FIRMWARE_NUMBER)` | Low-level / `firmwareVerRec(FTESC_FIRMWARE_NUMBER)` |
| `0x483D75` | UartComm | `ftescMotorSignalReadAck(QString,bool)` | Low-level / `ftescMotorSignalSetupReceviedSlot(QString,bool)` |
| `0x483DAA` | UartComm | `ftescTopFlowSetupReadAck(QString,bool)` | Même slot low-level moteur/signal |
| `0x483DDF` | UartComm | `ftescMotorSignalSecretKeyCheckAck(int)` | Low-level / `ValueSecretKeyCheckedSlot(int)` |

Cela ferme le sens de ces six connexions statiques, y compris le partage
du slot low-level par les ACK moteur/signal et TopFlow. La présence d'un appel
d'enregistrement ne prouve pas sa réussite ou sa livraison à l'exécution.
Les connexions secondaires non inspectées conservent leur état inconnu.

## 6. Conséquence pour le futur client et limites

Le codec hors ligne `parse_can_forward_response()` n'a pas besoin d'un nouvel
octet d'identité inventé. Un futur gestionnaire de transactions doit conserver
séparément la cible demandée et une identité effectivement attestée par la
réponse, ou marquer cette dernière comme inconnue. Les changements de cible,
timeouts et réponses tardives doivent être couverts par des captures/replays
avant une promesse de corrélation fiable.

Aucune modification de codec ni nouveau test de comportement matériel n'est
introduit par ce lot. Les preuves vérifient les octets et les chemins statiques,
sans simuler une garantie du firmware.

Restent ouverts : source physique de la réponse, routage du firmware de
passerelle, exclusivité réelle des transactions, gestion des réponses tardives,
branches indirectes et autres builds. Aucune absence de corrélation à l'échelle
du programme entier n'est revendiquée.

## 7. Reproduction

Sur l'hôte d'analyse où les originaux et exports existent :

```sh
python3 scripts/inspect_v17_can_receive_association.py \
  --binary /data/analysis/extracted/evb-v1_7-20261204/vfs-main/files/Flipsky_ESC_Tool_V1.7_20261029.exe \
  --index /data/analysis/reports/windows-v1_7-embedded-original-decompile-20261204/decompile-index.json
```

Dépendances utilisées : pefile et Capstone déjà installés. Le script refuse
une identité différente et une fenêtre partiellement décodable. Le JSON contient
les SHA des sources, les enregistrements Qt bruts, les instructions et les
limitations. La compilation Python du script a réussi.

Aucun échantillon, DLL ou firmware n'a été exécuté ; aucun port matériel n'a
été ouvert. Aucune session native partagée n'a été modifiée. Les chemins
d'entrée ont uniquement été lus.
