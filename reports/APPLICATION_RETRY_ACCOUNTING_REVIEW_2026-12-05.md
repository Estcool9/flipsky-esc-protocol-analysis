# Revue indépendante — reprise des délais et pourcentages

**Verdict : aucun défaut bloquant trouvé dans le parcours de reprise préparé.** La revue porte sur les versions hashées dans `application-retry-independent-review-20261205.json`. Aucun job natif, décompilateur ou échantillon n'a été lancé. Les quatre fixtures d'intégration ont réussi.

## Invariants vérifiés

Le préparateur exige les 20 identités distinctes de la cohorte applicative et leur présence dans le snapshot initial. Il refuse un inventaire initial incomplet ou signalé comme invalide. Les candidats sont seulement les images comportant des lignes `failed`, et tous leurs codes d'échec doivent être `deadline`. Les corps déjà écrits, l'index, la mesure et le journal sont vérifiés avant copie dans un nouvel export. Des références séparées des métadonnées historiques sont archivées ; les chemins d'origine restent en place.

Le runner utilise la reprise `independent_fresh` dans ces copies. Son worker recontrôle après traitement le target, le provider, le profil, le layout et **l'ensemble exact des adresses**. Une ancienne ligne `external` doit rester externe ; une ligne `failed` ne peut devenir que `failed` ou `written`. Une conversion `failed → external` ne peut donc pas améliorer artificiellement le dénominateur. Chaque ancien corps écrit est rehashé à son chemin historique et dans la copie ; son chemin et son SHA doivent rester identiques dans l'index.

Le crédit pour une nouvelle ligne `written` dépend aussi de la mesure indépendante de tous les corps : leur présence, leur confinement dans l'export, leurs SHA et leur unicité sont contrôlés par `verify_decompile_index.py`. Le SHA de ce vérificateur déployé sur CT107 a été comparé en lecture seule au fichier relu localement : **égalité confirmée**. Un résultat du fournisseur, un code de sortie nul ou un compteur de succès ne suffisent pas seuls.

La consolidation utilise les **compteurs complets de l'index mesuré**, pas seulement ceux de la dernière tentative. Les anciennes lignes vérifiées et sautées par `--resume` restent donc comptées. Un résultat de reprise invalide conserve l'image historique. Une reprise valide remplace une observation du même target, au même profil, plutôt que d'ajouter un second export au numérateur. Les index et targets du snapshot final sont rehashés une nouvelle fois.

Enfin, `summarize_application_coverage.py` sélectionne seulement les hashes de l'univers applicatif fourni. Les wrappers restent exclus. Plusieurs observations/profils pour un même target rendent cette image ambiguë et ne lui donnent aucun crédit. Les images absentes conservent leur place dans le dénominateur d'images ; leur nombre de fonctions reste inconnu.

## Fixture adverse d'intégration

La fixture synthétique part d'une image contenant **1 corps écrit, 2 délais et 1 fonction externe**. Elle passe réellement par la vérification des fichiers, la préservation, la classification, la consolidation et le résumé applicatif, avec des fichiers temporaires et sans fournisseur natif.

| Cas | Résultat de la reprise | Fraction finale |
|---|---|---:|
| Un délai devient un nouveau corps présent et hashé | Accepté ; une seule observation finale | `2 / 3` |
| L'index annonce un nouveau corps, mais son fichier manque | Rejeté ; index historique conservé | `1 / 3` |
| Une ligne échouée disparaît de l'index | Rejeté ; dénominateur historique conservé | `1 / 3` |
| Le profil d'analyse change | Rejeté ; aucune substitution ni double comptage | `1 / 3` |

Reproduction :

```bash
python3 -m unittest discover -s tests -p test_application_retry_integrity_review.py -v
```

Les quatre tests et les hashes des scripts revus sont consignés dans la preuve JSON. Les cas complémentaires de corps historique altéré et de `failed → external` ont été examinés dans le code ; l'agent inventaire avait également exécuté ses propres fixtures sur ces cas.

## Limites à conserver dans le rapport final

Les SHA des corps prouvent leur état **au moment de la mesure**. La consolidation rehash les index et targets ; elle ne prétend pas refaire une lecture de tous les corps à chaque génération du tableau. Les horodatages et hashes des mesures restent donc nécessaires.

La sélection conserve les inventaires observés du fournisseur. Elle ne prouve ni la découverte de tout le code, ni la qualité sémantique du pseudocode, ni la validation matérielle. Un corps généré peut rester incomplet ou incorrect ; les diagnostics doivent rester séparés du pourcentage de fichiers écrits.

Un point de traçabilité a été signalé : le remplacement d'une image initialise ses `container_links` à vide avant de les reconstruire depuis les inventaires fournis. L'agent inventaire a confirmé que les snapshots finaux passent explicitement **`--native-inventory` et `--derived-manifest`**. Cela préserve les liens d'origine sans modifier les dénominateurs. Aucun changement de script n'a été demandé.

Cette revue valide les mécanismes de comptage et de conservation ; les **totaux finaux** doivent être calculés à partir du snapshot produit après les jobs, sans reprendre les valeurs synthétiques de cette fixture ni les chiffres d'un ancien checkpoint.
