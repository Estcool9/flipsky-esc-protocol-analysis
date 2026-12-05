# Revue indépendante du passage de 60 à 180 secondes — 5 décembre 2026

## Verdict

Aucun défaut bloquant n’a été relevé dans le diff des quatre scripts de reprise finale. La sélection est limitée à six images et les échecs choisis doivent tous être des deadlines corroborées par une preuve statique d’entrée de code. Les contrôles de conservation des exports historiques, de mesure indépendante et de consolidation restent en place. Cette revue n’a lancé aucun fournisseur natif ni exécuté de cible.

Le [JSON de revue](final-code-retry-diff-review-20261205.json) contient les huit SHA-256 des scripts avant et après modification, le hash de la sélection, les contrôles effectués et les limites. Le [patch](final-code-retry-reviewed-diff-20261205.patch) permet d’inspecter les changements exacts.

## Contrôles effectués

| Composant | Changement examiné | Garantie retenue dans ce périmètre |
|---|---|---|
| Préparateur | Sélection d’une à six images avec preuve d’éligibilité | SHA du snapshot, cible, index et profil confrontés ; l’ensemble des adresses en échec doit égaler l’ensemble des adresses corroborées ; tous les échecs doivent être de type deadline |
| Worker | Validation supplémentaire lorsque le délai par fonction dépasse 60 s | Le document d’éligibilité est hashé et son identité contrôlée avant l’appel du fournisseur ; une mesure sans cette validation ne peut pas être acceptée comme résultat valide de la vague prolongée |
| File de travail | Plafond de six jobs et délai par fonction de 180 s | Deux workers au maximum, 600 s par cible, 900 s globales et réserve de 210 s conservés ; seules les reprises préparées avec référence historique sont admises |
| Consolidateur | Import du worker revu et conservation de l’éligibilité | Le résultat accepté vient encore d’une mesure indépendante complète ; un changement de profil est refusé sans sélection explicite |

Les fonctions verify_seed et verify_preservation sont textuellement identiques entre les deux workers ; from_measurement est identique entre les deux consolidateurs. Leur source a été comparée après extraction par l’AST Python, puis hashée. Le JSON donne leurs SHA individuels.

Un ancien corps écrit ne peut pas être perdu ou modifié sans provoquer une anomalie de préservation. Une ancienne ligne en échec ne reçoit un crédit de résolution que si elle devient un corps écrit vérifié ; une transition vers external ne constitue pas un succès. Le consolidateur garde une seule mesure acceptée par cible et refuse les changements de profil. Il ne réduit pas le dénominateur pour masquer les échecs non sélectionnés.

La sélection finale comporte six images : Android V1.4 x86, Android V1.5 ARM32, Android V1.6 ARM32, macOS V1.6, Windows V1.4 du 26 août 2024 restauré, et Windows V1.7 extrait exactement du VFS. Son SHA est **235e64d61973f47a331517a5def73d1807fba9e819a2bbaf5b256968a4abb048**. Les adresses en échec sont toutes couvertes par les éléments de code_evidence correspondants. Les preuves de frontières de fonction sont des livrables séparés ; la revue de la file ne transforme pas ces observations statiques en validation matérielle.

## Préservation de la provenance après l’indisponibilité du workspace

Cette note, son JSON et le patch ont été reconstitués sur OpenTerminal à partir des huit scripts déployés sur CT107, dans /data/analysis/reports. Leurs SHA correspondent exactement aux valeurs relevées lors de la revue initiale. Les sources n’ont pas été modifiées et les scripts de reprise n’ont pas été réexécutés.

Le nouveau patch est produit avec difflib.unified_diff, trois lignes de contexte et les noms scripts/ des fichiers. Les documents reconstitués ne sont pas présentés comme des copies octet pour octet des anciens rapports locaux devenus inaccessibles. Le JSON enregistre explicitement cette provenance et le SHA du patch effectivement fourni : **b981b46df0d6b3b7d2e921d1b1ab2fe55630f2253956108d72ec4c3385353ad5**.

## Limites

Il s’agit d’une revue statique ciblée sur les changements et sur les mécanismes déjà examinés pour la vague de 60 secondes. Elle ne prouve pas l’absence de toute panne d’exécution possible. Aucun test miroir des seules nouvelles constantes n’a été ajouté. Les fixtures d’intégrité de la précédente revue restent des preuves distinctes ; elles ne sont pas présentées comme de nouveaux essais de la vague de 180 secondes.

Un résultat accepté prouve ici l’export et son intégrité selon les contrôles décrits. Il ne prouve ni l’exhaustivité des fonctions découvertes, ni la justesse du pseudocode, ni la compréhension sémantique. Les avertissements textuels ont fait l’objet d’un audit final séparé.
