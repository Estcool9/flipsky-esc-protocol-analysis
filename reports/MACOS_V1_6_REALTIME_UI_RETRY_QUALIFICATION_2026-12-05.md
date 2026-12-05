# macOS V1.6 — qualification de l'entrée Ui_frameRealtime::setupUi

**L'entrée `0x100019660` est corroborée pour une reprise de décompilation bornée.** Trois observations indépendantes du résultat du décompilateur convergent : le symbole natif Mach-O, l'entrée de la table `LC_FUNCTION_STARTS` et les instructions de prologue x86-64.

La cible est le binaire principal macOS V1.6 extrait, SHA-256 `83679e6dbe8de7647c27e3eda1176c1ddc2f0bce85a2a40bef0dd23d37bf0b4f`. L'identité a été rehashée avant lecture. Aucune application, Ghidra ou JADX n'a été exécuté pour cette qualification.

| Preuve native | Observation |
|---|---|
| Symbole `nlist_64` | `__ZN16Ui_frameRealtime7setupUiEP7QWidget` à `0x100019660` |
| Type et section du symbole | Type brut `0x0F`, section ordinale 1 ; enregistrement au décalage fichier 8 224 224 |
| Section | `__TEXT,__text`, adresse `0x100005A00`, décalage fichier 23 040, taille 1 593 840 ; protection initiale du segment `5` (lecture/exécution) |
| `LC_FUNCTION_STARTS` | L'entrée est présente parmi 8 770 débuts déclarés ; précédent `0x100019640`, suivant `0x100025F00` |
| Instructions initiales | `push rbp`, `mov rbp,rsp`, préparation d'une allocation de pile `0x1FE0`, appel, ajustement de RSP et sauvegarde des arguments RDI/RSI |
| Correspondance fichier | La VA d'entrée correspond au décalage `104032` (`0x19660`) |

L'index de reprise à 60 secondes, `/data/analysis/reports/macos-v1_6-deadline-retry-20261205/decompile-index.json`, a le SHA-256 `a43612888c93c19e0c224d7089b1876a6b8b8908baffb60b01e3b3ed13c50ab7`. Il conserve la ligne `Ui_frameRealtime::setupUi` avec `status=failed` et `failure.code=deadline`. Ses deux plages de corps restent une observation du fournisseur ; elles ne servent pas à prouver indépendamment l'étendue complète de la fonction.

La [preuve minimale](../analysis-data/macos-v1_6-realtime-ui-entry-proof-20261205.json) contient les champs Mach-O, le symbole, l'index, les 18 premières instructions et leurs octets exacts. Cette qualification établit davantage qu'une simple appartenance à une section exécutable. Elle ne garantit pas qu'un délai de décompilation plus long réussira, ni que le pseudocode obtenu sera correct. Le prochain début déclaré n'est pas assimilé à une frontière de fin exhaustive, et les VA sont celles de l'image statique, sans mesure du glissement ASLR à l'exécution.

## Vérification reproductible

Le [vérificateur statique](../scripts/verify_ui_retry_eligibility.py) a été exécuté sous `rea` sur les trois cibles. Il recontrôle les SHA des images/index/exports, les symboles et débuts Mach-O, les appels directs, les imports GUI, les chaînes et les sections préservées. Les [résultats de vérification](../analysis-data/ui-retry-eligibility-verification-20261205.json) enregistrent 18 instructions macOS, 82 enregistrements d'instructions V1.4 et 51 V1.7 ; les fenêtres Windows peuvent se chevaucher, ces nombres ne sont pas un inventaire de code distinct.

```bash
python3 scripts/verify_ui_retry_eligibility.py \
  --mac-proof analysis-data/macos-v1_6-realtime-ui-entry-proof-20261205.json \
  --windows-proof analysis-data/windows-v1_4-v1_7-realtime-ui-entry-proof-20261205.json
```

Cette commande lit les chemins absolus conservés dans les preuves ; elle ne lance aucun fournisseur natif.
