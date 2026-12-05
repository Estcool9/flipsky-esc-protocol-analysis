# Avertissements dans les exports de pseudocode — 5 décembre 2026

## Résultat et périmètre

Les **184 208 fichiers écrits** du snapshot immuable ont été relus et leurs SHA-256 vérifiés : **154 005** pour les **20 images applicatives principales**, **30 203** pour les **9 wrappers**. Les 29 index ont été vérifiés avant et après lecture. Aucune application ni aucun fournisseur natif n’a été exécuté.

Les motifs textuels retenus touchent **41 315 fichiers applicatifs** et **7 983 fichiers de wrappers**. Cela montre pourquoi un corps écrit et hash-valide ne peut pas être présenté comme une reconstruction correcte. Ces comptes ne mesurent cependant ni le nombre de fonctions incorrectes, ni la gravité des défauts, ni une couverture sémantique.

Snapshot : `decompilation-corpus-manifest-20261205T1412Z.json`, SHA-256 `b9da86111de83ad8daf458695f00d09bd2af5ccdf3f54f91e2c9ae3ef6b994e9`. Le classement principal/wrapper utilise les hashes de l’univers explicite des 20 images ; les 9 identités restantes sont vérifiées contre la liste déclarée de wrappers.

## Fichiers touchés et occurrences

| Motif | Fichiers principaux | Occurrences principales | Fichiers wrappers | Occurrences wrappers |
|---|---:|---:|---:|---:|
| Bad instruction / halt_baddata | 7 646 | 22 950 | 2 504 | 8 111 |
| Table de saut non récupérée | 7 571 | 7 862 | 3 441 | 3 573 |
| Saut indirect traité comme appel | 7 571 | 7 862 | 3 441 | 3 573 |
| Bloc inatteignable | 1 098 | 3 197 | 707 | 2 155 |
| Autre WARNING | 35 284 | 36 662 | 2 588 | 3 358 |

Au total  le scanner reconnaît **70 881** enregistrements `WARNING` dans les principales et **17 966** dans les wrappers.

Les catégories peuvent se chevaucher dans un même fichier. Il ne faut donc pas additionner leurs colonnes « fichiers » pour compter des fichiers distincts. La catégorie bad instruction/halt additionne deux marqueurs littéraux : un même problème peut produire un commentaire et un appel `halt_baddata()`. Ses occurrences ne représentent pas un nombre d’instructions défectueuses.

Les deux catégories de saut ont ici les mêmes nombres agrégés. Elles restent séparées : cette égalité ne prouve pas seule que les mêmes sites sont concernés et ne permet pas de les additionner comme deux ensembles indépendants de fonctions. La catégorie « autre WARNING » est le résidu des enregistrements ne correspondant à aucun des motifs nommés. Elle n’est pas un niveau de sévérité.

## Limite importante des motifs

Le scanner utilise une recherche textuelle **insensible à la casse** et ne parse pas le langage C. Un enregistrement commence au motif `WARNING:` — espaces tolérés avant les deux-points — et se termine au prochain motif, à une fermeture de commentaire ou à la fin du fichier. Les recherches spécifiques sont enregistrées intégralement dans la preuve JSON. Les chaînes de l’application et les variantes de formulation peuvent créer des faux positifs ; les formulations non reconnues peuvent être manquées.

Cette règle est plus large que le marqueur historique exact `WARNING:`. Les mesures historiques associées aux mêmes index et corps comptaient **41 292 fichiers principaux** et **7 964 fichiers wrappers** avec ce marqueur exact. La règle actuelle ajoute donc **23** et **19** fichiers. Ces différences sont explicites dans la comparaison de motifs et **ne sont pas attribuées à des erreurs supplémentaires du décompilateur**. Elles empêchent également de comparer deux campagnes sans conserver la même version de règle.

L’absence de tous ces motifs ne constitue pas un résultat de validation : un pseudocode silencieux peut encore omettre des chemins, avoir des types erronés ou mal représenter le comportement. Les exports comprennent aussi des imports, du code de framework et des artefacts de découverte du fournisseur. Aucune correction automatique de dénominateur n’est déduite des avertissements.

## Preuves conservées

- [Collecteur statique](../scripts/audit_pseudocode_warnings.py).
- [Relevé par image et groupe](../analysis-data/pseudocode-warning-audit-20261205T1412Z.json).
- [Comparaison avec le motif historique](../analysis-data/pseudocode-warning-pattern-comparison-20261205.json).
- [Deux fixtures de comptage](../tests/test_pseudocode_warning_counts.py) : chevauchement des catégories et distinction fichiers/occurrences ; elles ont été exécutées avec succès.

SHA-256 du relevé : `5dd9122052477eb0e7dcf94249dd066856718a87bec5c9f1b32efde8bf8e4b71`. SHA-256 du collecteur exécuté : `f0ac4c9407925e60a2448ad00568c1f1ba16043dd7a018d2e79c5ae2d3922990`. Empreinte des règles : `f70521eb89b74f30523ac026164c2df4c5c14ce27712347ebfebfba373876141`.

Deux fichiers compressés sont conservés sur l’hôte d’analyse, sans texte de pseudocode :

| Fichier sous `/data/analysis/reports/pseudocode-warning-audit-20261205T1412Z/` | Contenu | SHA-256 |
|---|---|---|
| `body-diagnostic-references.jsonl.gz` | Image, adresse, SHA du corps, taille ; 184 208 références | `acef1de3f54ec6038570b5524545026429f572fa40fa2861b4bdf226563ec231` |
| `body-diagnostic-cache.json.gz` | Compteurs par SHA de corps et empreinte de règle ; 184 208 SHA distincts | `83ce0665efafe5da8507ac72c6ec787ce0e4e6a57afdb99cb5c5f22d9d4a7586` |

Les index et profils de chaque image sont conservés dans le relevé. Les références lient les comptes aux hashes exacts des corps ; aucun corps brut n’est inclus dans les livrables GitHub.

## Réutilisation après la reprise

Le cache permet de classifier seulement les nouveaux SHA du snapshot final. En mode normal, chaque fichier est tout de même relu pour vérifier son SHA. Pour réutiliser les anciens diagnostics après la mesure indépendante et la vérification de préservation de la campagne, l’option explicite ci-dessous évite de relire les corps déjà connus :

```bash
python3 audit_pseudocode_warnings_20261205.py \
  --snapshot /data/analysis/reports/SNAPSHOT_FINAL.json \
  --universe /data/analysis/reports/warning-audit-application-universe-20261205.json \
  --cache /data/analysis/reports/pseudocode-warning-audit-20261205T1412Z/body-diagnostic-cache.json.gz \
  --reuse-measured-diagnostics \
  --output-dir /data/analysis/reports/pseudocode-warning-audit-SNAPSHOT_FINAL
```

Le résultat distingue alors les fichiers fraîchement relus et hashés des diagnostics repris du cache. Ce mode s’appuie sur les mesures indépendantes du snapshot et ne prétend pas effectuer une nouvelle vérification physique de chaque ancien corps. L’index est toujours rehashé, les nouvelles valeurs SHA sont toujours lues et vérifiées, et un changement de règles rend le cache incompatible. Les sorties historiques ne sont pas écrasées.
