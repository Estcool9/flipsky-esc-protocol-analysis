# macOS V1.4, V1.5 et V1.6 : preuves statiques comparées

Analyse du 4 décembre 2026. Périmètre : les trois DMG identifiés ci-dessous et leurs exécutables x86-64. Aucun programme Flipsky, appareil, moteur ou service Bluetooth n'a été exécuté. Les constats de ce document ne sont pas automatiquement applicables aux éditions Windows ou Android.

**Les trois exécutables conservent leurs symboles. Ils établissent le service BLE `FFF0`, l'écriture `FFF2`, la réception `FFF1` et un enveloppement CAN `[0x10, identifiant, INFO]`. V1.6 change le chemin d'émission BLE et le chemin de lecture associé au signal ADC.** Cette base permet de nommer et comparer de nombreuses fonctions encore difficiles à identifier dans les exécutables Windows.

Les mesures et preuves consultables par machine sont dans :

- [Inventaires, fichiers extraits, profils XML et différences de symboles](../analysis-data/macos-build-comparison-2026-12-04.json).
- [Adresses, appels, constantes et limites des conclusions sémantiques](../analysis-data/macos-semantic-summary-2026-12-04.json).

## 1. Identité des fichiers

Les noms commerciaux, noms de volume et noms internes sont conservés séparément. Le suffixe d'un fichier est une étiquette observée, pas une preuve indépendante de date de compilation.

| Étiquette du DMG | Fichier DMG | Taille du DMG | Nom du Mach-O principal | Taille du Mach-O |
|---|---|---:|---|---:|
| V1.4, 20241113 beta | `Flipsky_ESC_Tool_V1.4_20241113_beta.dmg` | 21 607 671 | `Filpsky_ESC_Tool_V1.4_20240826` | 4 500 184 |
| V1.5, 20250511 | `Flipsky_ESC_Tool_V1.5_20250511.dmg` | 23 026 010 | `Filpsky_ESC_Tool_V1.5_20250511` | 7 574 448 |
| V1.6, 20251014 | `Flipsky_ESC_Tool_V1.6_20251014.dmg` | 23 527 248 | `Filpsky_ESC_Tool_V1.6_20251014` | 8 680 648 |

Le nom interne V1.4 contient `20240826` alors que son DMG contient `20241113`. Le chemin du volume V1.5 contient aussi `tool_V1.5_20250322_mac_release`. Les manifests conservent ces chemins originaux et l'orthographe `Filpsky` des applications.

| Artefact | SHA-256 |
|---|---|
| DMG V1.4 | `cbbe51f29e3f2736c3a38f4bd785b233e3d57fa5e98d020f576bf5a602d5d549` |
| Mach-O V1.4 | `db439b3f3a5ac0da6ff75b6a05ca514ffe5cc5ac84b4b78a2f901d1353a64f65` |
| DMG V1.5 | `96601fd43e3a4e6e735036a32c21d5bb1c0d635a98b2e5d4bb65d426518b212f` |
| Mach-O V1.5 | `4bdc81625e193adffa86b1453abb7b28bbafed22153116fa25febe4a5262b566` |
| DMG V1.6 | `eb183f54412df2d512f4fc350dcf113f0f80c737026c716045fa320cd36cfadd` |
| Mach-O V1.6 | `83679e6dbe8de7647c27e3eda1176c1ddc2f0bce85a2a40bef0dd23d37bf0b4f` |

Les trois exécutables sont Mach-O 64 bits, x86-64, little endian, PIE, non dépouillés de symboles selon `rz-bin`. Les adresses de ce rapport sont des adresses virtuelles statiques, base `0x100000000`, avant relocalisation ASLR. Les `Info.plist` de leurs frameworks QtCore déclarent tous **Qt 5.14.2** ; cela identifie le framework embarqué, pas une garantie sur chaque unité de compilation.

## 2. Extraction et qualité des mesures

`7z l -slt`, puis `7z x`, ont extrait uniquement les fichiers réguliers de `Contents/MacOS`, `Contents/Resources` et `Contents/Info.plist`. Chaque application a fourni quatre fichiers sélectionnés. Les frameworks et plugins ne sont pas intégralement extraits. Le `Info.plist` de QtCore a été lu séparément dans chaque archive. Les SHA-256 ont été vérifiés avant extraction et sur les fichiers dérivés.

Les résultats complets résident sous `/data/analysis/extracted/macos-v1_4-20261204`, `macos-v1_5-20261204` et `macos-v1_6-20261204`. Chaque dossier contient `extraction-manifest.json`, `archive-listing.txt`, `native-summary.json`, les inventaires Rizin et `targeted-disassembly/`. Les chemins exacts sont aussi repris dans le JSON d'inventaire versionné.

| Mesure Rizin | V1.4 | V1.5 | V1.6 |
|---|---:|---:|---:|
| Enregistrements de symboles | 6 516 | 6 565 | 15 678 |
| Enregistrements `FUNC` définis, hors imports | 5 768 | 5 817 | 14 904 |
| Adresses distinctes de ces enregistrements | 3 489 | 3 517 | 9 147 |
| Méthodes nommées directement `BleUart::` | 38 | 38 | 40 |
| `UartComm::` | 54 | 57 | 57 |
| `FtescLowLevelFace::` | 74 | 74 | 75 |
| `uartPackData::` | 17 | 17 | 17 |
| `ValueSetups::` | 67 | 67 | 80 |

**Ces comptes ne mesurent pas un pourcentage de décompilation.** Ils incluent des alias et des variantes de constructeurs. Les tailles de symboles nulles ne donnent pas les limites des fonctions. Une hausse du nombre de symboles peut refléter les choix de compilation et d'édition de liens.

Pour V1.4, l'export Ghidra produit par le lot parallèle a écrit 3 980 pseudocodes sans échec de production, sur 4 858 entrées dont 878 externes. Cependant, 1 091 fichiers contiennent `WARNING`, 784 signalent une table de saut non récupérée et 130 une mauvaise instruction ou `halt_baddata`. Ces ensembles peuvent se recouper. Le fichier de forwarding CAN, même sans avertissement, présente une récupération imparfaite des arguments de l'import Qt ; les instructions natives ci-dessous établissent les octets. L'existence d'un pseudocode ne suffit donc pas à valider sa sémantique.

## 3. Forwarding CAN : enveloppe établie sur les trois Mac

Dans `UartComm::uartSendDataToFtesc(QByteArray)`, le membre à l'offset `+0x18` décide du forwarding. Quand il est actif, le code prend l'octet bas du membre `+0x1C`, appelle `QByteArray::prepend(char)` avec cet identifiant, puis appelle `prepend` avec `0x10`. Le tableau transmis à `sendDataToESC` a donc l'ordre suivant :

```text
0x10 | identifiant CAN sur un octet | INFO original
```

Le chemin où le drapeau est désactivé transmet l'INFO sans ces deux préfixes. Ce constat porte sur l'enveloppe applicative avant framing, pas sur une trame CAN physique.

| Preuve native | V1.4 | V1.5 | V1.6 |
|---|---|---|---|
| `uartSendDataToFtesc` | `0x1000E2760` | `0x1000EA1E0` | `0x100158550` |
| Appel `prepend(identifiant)` | `0x1000E277B` | `0x1000EA1FB` | `0x100158580` |
| Appel `prepend(0x10)` | `0x1000E2788` | `0x1000EA208` | `0x10015858E` |
| Appel ou branche vers `sendDataToESC` | `0x1000E2797` | `0x1000EA217` | `0x10015859B` |
| `setCanForwardSendFlag` | `0x1000E1160` | `0x1000E8F40` | `0x100156E60` |

La structure observée justifie un encodeur CAN FTESC propre à ces trois artefacts. Elle ne résout pas le chemin Windows V1.7 : ce dernier doit conserver son statut de preuve séparé jusqu'à l'identification de ses appels et membres. Les commandes de forwarding VESC et FTESC ne doivent pas être confondues ; voir [la comparaison VESC](VESC_COMPARISON.md).

## 4. BLE : mêmes UUID, émission différente en V1.6

Les constructeurs assignent les trois chaînes suivantes aux mêmes membres d'objet. Les fonctions d'émission et de réception utilisent ensuite les membres correspondants ; l'attribution des rôles ne repose donc pas sur le seul voisinage des chaînes.

| Rôle dans l'application | UUID | Offset du membre |
|---|---|---|
| Service | `0000fff0-0000-1000-8000-00805f9b34fb` | `+0x50` |
| Écriture vers le périphérique | `0000fff2-0000-1000-8000-00805f9b34fb` | `+0x58` |
| Réception depuis le périphérique | `0000fff1-0000-1000-8000-00805f9b34fb` | `+0x60` |

| Fonction ou point d'appel | V1.4 | V1.5 | V1.6 |
|---|---|---|---|
| Constructeur de base `BleUart` | `0x100005A10` | `0x100006380` | `0x100005A00` |
| `writeData` | `0x1000063D0` | `0x100006D40` | `0x1000066E0` |
| `sendNextPacket` | Symbole absent | Symbole absent | `0x100006810` |
| `writeCharacteristic` | `0x1000064AB`, `0x1000064D9` | `0x100006E1B`, `0x100006E49` | `0x100006915` |
| `serviceStateChanged` | `0x100007B60` | `0x1000084D0` | `0x100008390` |
| `writeDescriptor` | `0x100007D5E` | `0x1000086CE` | `0x1000087AA` |
| `updateData` | `0x1000080A0` | `0x100008A10` | `0x100008A30` |

V1.4 et V1.5 découpent les données applicatives par blocs de **20 octets**, écrivent ces blocs depuis `writeData`, puis écrivent le reste. V1.6 conserve ce découpage mais passe par `sendNextPacket`, qui appelle l'écriture Qt. Le nom de cette nouvelle méthode ne suffit pas à déduire une garantie d'acquittement, une cadence, une politique de reprise ou le MTU négocié.

Les appels `QLowEnergyService::writeCharacteristic` utilisent la valeur d'énumération **1**, c'est-à-dire `WriteWithoutResponse` dans le [header officiel Qt 5.14.2](https://github.com/qt/qtconnectivity/blob/v5.14.2/src/bluetooth/qlowenergyservice.h), blob Git `a271547195339c2d3c474d749a808faff578cb0a`. Le descripteur CCCD `0x2902` reçoit les deux octets `01 00`, obtenus par `QByteArray::fromHex` à partir de la chaîne `0100`. L'activation des notifications est donc établie statiquement sur le chemin examiné ; aucune réception réelle n'a été mesurée.

Pour V1.6, un import n'était pas correctement nommé par l'inventaire initial. Le stub `0x10018DA7C` a été résolu via `LC_SYMTAB`, `LC_DYSYMTAB`, l'entrée indirecte 1 986 et l'entrée `nlist` 3 217 : `__ZN7QStringaSEPKc`, soit `QString::operator=(char const*)`. Cette résolution relie les littéraux aux champs du constructeur. Les accès `add rsi, 0x58` à `0x10000685F` et `add rsi, 0x60` à `0x100008A70` corroborent leur usage. Le détail est conservé dans le JSON sémantique, avec le layout Mach-O de `apple-oss-distributions/cctools`, `include/mach-o/loader.h`, blob `7beb9bbd22bb7ff7aa67b6fefc5ef5317cb62df6`.

## 5. Chemin ADC et nouvelles méthodes

Une différence observable dépasse les noms de méthodes : dans `UartComm::uartPackHandle(QByteArray)`, le chemin appelant `UartComm::signalADCRecAck` passe de deux lectures numériques à six. Les constantes ci-dessous sont les arguments des appels au lecteur D32 ; elles ne suffisent pas à attribuer des unités physiques aux six valeurs.

| Observation | V1.4 | V1.5 | V1.6 |
|---|---|---|---|
| `uartPackHandle` | `0x1000E11B0` | `0x1000E8F90` | `0x100156F10` |
| Signature du signal ADC | Deux `double` | Deux `double` | Six `double` |
| Appel du signal | `0x1000E165B` | `0x1000E9425` | `0x100157EDF` |
| Lectures D32 sur ce chemin | 2 | 2 | 6 |
| Arguments d'échelle successifs | `1e6, 1e6` | `1e6, 1e6` | `1e6, 1e6, 1, 1, 1, 1e6` |

La correspondance indépendante entre cette branche et l'entrée de commande `0x0E` de la table de dispatch reste à établir. Cette observation ne publie donc pas un format complet de paquet par opcode. Pour une nouvelle application, le décodeur doit être sélectionné par profil de version vérifié et longueur réelle ; il ne faut pas présumer un payload ADC stable sur toutes les versions.

Les inventaires montrent aussi l'apparition de `ftescObtainImuCalibration(double)`, `ftescSetMotorSetup()` et `imuCalibrationReceived(FTESC_IMU_CALIBRATION)` en V1.5. V1.6 ajoute notamment `FtescLowLevelFace::hasBluetooth()` et des méthodes `ValueSetups` liées au chargement XML, à la sauvegarde et aux contrôles. Ces noms sont des cibles de travail pour la décompilation ; ils ne prouvent pas à eux seuls leur comportement ou la présence d'un modèle de contrôleur particulier.

## 6. Profils XML embarqués et correspondances

Le scanner borné de flux zlib du dépôt a été appliqué aux trois Mach-O, avec racine XML `ValueSetups`. Le préfixe de longueur Qt `qCompress` est vérifié lorsqu'il est présent. Les résultats incluent les offsets fichier, tailles, SHA-256, compte des `Values`, compte et validation de `ValueSeque`. L'identité des octets décompressés sert à dédupliquer les ressources.

| Mesure | V1.4 | V1.5 | V1.6 |
|---|---:|---:|---:|
| En-têtes zlib candidats | 331 | 349 | 729 |
| Flux zlib complets | 27 | 30 | 55 |
| Occurrences XML `ValueSetups` | 11 | 14 | 17 |
| XML uniques par SHA-256 | 9 | 12 | 14 |
| Somme des `Values` des XML uniques | 325 | 508 | 729 |
| Somme des entrées `ValueSeque` | 314 | 495 | 715 |

Huit contenus sont exactement partagés par V1.4 et V1.5, dix par V1.5 et V1.6, huit par V1.4 et V1.6. Une ressource inchangée n'implique pas que sa sélection dans l'interface, le firmware ou les conditions de sérialisation soient inchangés. Les sommes de paramètres ne sont ni des tailles de paquets ni des nombres de modèles supportés. L'ordre des définitions `Values` doit rester distinct de l'ordre de sérialisation `ValueSeque`.

La [comparaison avec les éditions Windows](../analysis-data/macos-windows-profile-parity-2026-12-04.json) compare ensuite les SHA-256 complets de chaque ensemble XML, en conservant les identités des deux exécutables :

| Couple d'artefacts | XML Mac | XML Windows | Identiques par SHA-256 | Propres au Mac / à Windows |
|---|---:|---:|---:|---:|
| Mac V1.4 beta / Windows V1.4 20240826 | 9 | 9 | 7 | 2 / 2 |
| Mac V1.5 / Windows V1.5 20250511 | 12 | 12 | 11 | 1 / 1 |
| Mac V1.6 / Windows V1.6 20251014 | 14 | 14 | 14 | 0 / 0 |

Le nombre de profils et l'étiquette de version ne suffisent donc pas à sélectionner une configuration commune entre plateformes. L'égalité des 14 contenus V1.6 ne prouve pas l'égalité du code de sélection, du transport ou du firmware ciblé. Le JSON conserve les listes de SHA partagés et différents, ainsi que les empreintes des deux rapports sources.

La recherche du mot `TopFlow` dans les symboles et chaînes ASCII, UTF-16LE et UTF-16BE des trois exécutables n'a pas trouvé de correspondance. Aucun des XML récupérés n'a le SHA-256 `0e3f2d99e64222b9cfdcb6dbb7446ea21cae4824d8f90977220ca88a688bcf57` du profil Windows V1.7 à 62 paramètres. **Ces résultats ne démontrent pas l'absence de TopFlow.** La liaison complète entre tables RCC, noms de ressources, choix de l'interface et profils reste à établir. Aucun XML Mac n'est renommé ou attribué à TopFlow par déduction.

## 7. Reproduction et suite utile pour l'application

Les deux scripts ajoutés sont des outils de lecture statique. Ils ne nécessitent ni montage du DMG ni lancement de l'application. L'extracteur refuse un dossier de sortie existant, vérifie le SHA-256 et borne le volume sélectionné à 1 Gio, chaque entrée à 512 Mio, l'inventaire à 60 secondes et l'extraction à 120 secondes. Il traite les noms d'archive littéralement (`-spd --`) et refuse les alias de chemins normalisés. L'inspecteur vérifie le Mach-O et les Info.plist avant lecture. Les nouveaux caches lient le SHA du Mach-O, la commande exacte et les empreintes des sorties ; l'identité de l'exécutable lecteur est conservée. Un cache historique sans ces preuves est refusé ; `--output` permet de choisir un nouveau dossier sans écraser l'historique.

La revue ajoute quatre tests ciblés de cache/provenance/plist et un test d'alias d'archive. Les trois analyses réelles ont été produites dans des répertoires distincts avant ce durcissement de reproduction ; leurs résultats et fichiers historiques ont été conservés, sans leur attribuer rétroactivement les nouveaux fichiers de provenance.

Exemple à lancer sous le compte d'analyse `rea`, avec un nouveau dossier de destination :

```bash
python3 scripts/extract_macos_dmg.py \
  /data/analysis/incoming/nextcloud-20261204/macos-v1_4-20241113/Flipsky_ESC_Tool_V1.4_20241113_beta.dmg \
  /data/analysis/extracted/macos-v1_4-reproduction \
  --sha256 cbbe51f29e3f2736c3a38f4bd785b233e3d57fa5e98d020f576bf5a602d5d549
python3 scripts/inspect_macos_app.py /data/analysis/extracted/macos-v1_4-reproduction
```

Le scanner existant `scripts/scan_compressed_xml.py` s'utilise ensuite avec le chemin du Mach-O indiqué dans `extraction-manifest.json`, `--root-tag ValueSetups` et un dossier `--out` dédié. Ses XML et manifests restent associés au SHA-256 de l'exécutable.

La base applicative peut maintenant définir des capacités macOS explicites pour les UUID, le découpage de 20 octets et le forwarding CAN, tout en gardant distinctes les variantes du chemin d'émission et du décodage ADC. Les prochains gains sémantiques sont la résolution complète des tables de dispatch, des sélecteurs de profils RCC et du séquencement de `sendNextPacket`. Les ressources et symboles de ces Mac peuvent servir d'indices de correspondance avec Windows ; une correspondance devra être démontrée par les octets, les références ou le contrôle de flux du binaire Windows concerné.
