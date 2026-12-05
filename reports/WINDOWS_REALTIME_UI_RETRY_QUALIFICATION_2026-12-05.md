# Windows V1.4 et V1.7 — qualification des entrées GUI à retenter

**Les entrées `0x4BB1D0` (V1.4) et `0x4DFC50` (V1.7) sont corroborées comme de véritables débuts de fonctions d'initialisation GUI.** Le contrat natif nomme le widget `frameRealtime`. Aucun nom de fonction n'est repris comme s'il provenait de symboles COFF : les deux exécutables n'ont pas de table de symboles COFF.

| Preuve | Windows V1.4, 20240826 | Windows V1.7, 20261029 |
|---|---|---|
| Image analysée | Dérivé de restauration des métadonnées | Exécutable VFS extrait exactement |
| SHA-256 | `43c25db8fd504438eda5c5d5c95250c1fbbc10ec3b3e2dd13a77295195df342e` | `e0cb1d84b8e2ee836c0a52270e07ee8c6038f4710a5b950b6dfea1bb2394911c` |
| Entrée de la fonction | `0x4BB1D0` | `0x4DFC50` |
| Appel direct vérifié | `0x408367 → 0x4BB1D0` | `0x40ED30 → 0x4DFC50` |
| Début du caller décodé | `0x408300` | `0x40ECC0` |
| Branche de nommage du widget | `0x4C0711` | `0x4E5F00` |
| Chaîne `frameRealtime` | `0x4F6B95` | `0x5221AD` |
| Import `QObject::setObjectName` | IAT `0x716024` | IAT `0xF5932C` |

Les deux entrées sont dans `.text` et possèdent un prologue x86 cohérent : sauvegarde d'EBP/EDI/ESI/EBX, établissement de la pile, allocation de `0xFC` octets et sauvegarde du pointeur d'objet en ECX. Les instructions appellent `QObject::objectName` sur le widget reçu. Si son nom est vide, la branche résolue appelle `QString::fromUtf8_helper` avec la chaîne `frameRealtime` et la longueur explicite 13, puis `QObject::setObjectName`. Le chemin retourne au traitement commun qui appelle notamment `QWidget::resize` ; `QWidget::sizePolicy` est également résolu par la table d'imports.

Les appels directs ont d'abord été localisés dans les octets `.text`, puis validés **en décodant le caller depuis le début de sa plage existante**. Leur validité ne repose donc pas sur le seul motif d'octets `E8`. Les exports correspondants ont été rehashés : `ef3f258b5e75a5b3e3457da7c7fb844236250de1dd3b5daa180639bdd42ac78b` pour V1.4 et `281d950f1818d94325317985c9fcde7c40e89bea1f3b16f7e9ac4aa9490ab696` pour V1.7.

Pour chaque version, les sections complètes `.text`, `.rdata` et `.idata` ont été comparées de nouveau au wrapper distribué : mêmes RVA et mêmes octets. La preuve conserve leurs SHA. Cela rattache les instructions et les noms d'imports étudiés au fichier d'origine, tout en conservant la distinction entre restauration de métadonnées et extraction VFS exacte.

La mesure de reprise V1.4 à 60 secondes signale toujours `FUN_004bb1d0`, `status=failed`, `failure.code=deadline`. Son SHA est `a704996f097f72afc47ea79856a57a15f67f4e16af39c329404dc2ca22bdd3ed` ; l'index correspondant porte `e320eb54fe0d389bb74a500393e21e9df033ff5a8a93cf7e7b472950ffae5e23`. Pour V1.7, la qualification des instructions utilise l'index original conservé, SHA `e4edc32a7ff267f91f774ed52a9f70431506d941ab6c867c1ff3c8c836c4b723`. Ce dernier n'est pas présenté comme le résultat de la campagne finale.

## Conclusion bornée

L'appartenance à `.text`, le prologue, le caller direct vérifié et les arguments des imports Qt forment ensemble une preuve suffisante pour sélectionner ces deux entrées dans une **vague de reprise bornée**. L'étiquette `Ui_frameRealtime::setupUi` reste une attribution par le contrat GUI observé sous Windows, alors que le nom symbolisé est disponible sur les cibles ELF/Mach-O correspondantes. Aucune égalité complète entre versions n'est déduite de ce rapprochement.

La [preuve minimale](../analysis-data/windows-v1_4-v1_7-realtime-ui-entry-proof-20261205.json) contient les imports, chaînes GUI, SHA et fenêtres d'instructions nécessaires. Aucun corps de pseudocode brut n'y figure. Cette qualification ne garantit ni le succès de la reprise, ni la récupération de tous les blocs, ni la justesse du futur pseudocode. Aucun fournisseur natif, exécutable cible ou périphérique n'a été lancé.

## Vérification reproductible

Le [vérificateur statique](../scripts/verify_ui_retry_eligibility.py) a été exécuté sous `rea` sur les trois cibles. Il recontrôle les SHA des images/index/exports, les symboles et débuts Mach-O, les appels directs, les imports GUI, les chaînes et les sections préservées. Les [résultats de vérification](../analysis-data/ui-retry-eligibility-verification-20261205.json) enregistrent 18 instructions macOS, 82 enregistrements d'instructions V1.4 et 51 V1.7 ; les fenêtres Windows peuvent se chevaucher, ces nombres ne sont pas un inventaire de code distinct.

```bash
python3 scripts/verify_ui_retry_eligibility.py \
  --mac-proof analysis-data/macos-v1_6-realtime-ui-entry-proof-20261205.json \
  --windows-proof analysis-data/windows-v1_4-v1_7-realtime-ui-entry-proof-20261205.json
```

Cette commande lit les chemins absolus conservés dans les preuves ; elle ne lance aucun fournisseur natif.
