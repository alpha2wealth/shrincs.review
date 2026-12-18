# Reprise de la revue SHRINCS — point au 18 décembre 2026, 11:15 UTC

Session cloud, compte `alpha2wealth`, protocole 0.3.10 (empreinte vérifiée), mode automatique.

## 1. Ce qui marche maintenant

Le push vers votre fork fonctionne depuis que le dépôt a été rattaché à la session.
La branche `t/TASK-080012/105447` porte le commit corrigé (`a53b86e`) avec
`graveyard/GRV-065223.md`, identifiant réservé cette fois par l'API comme le protocole
l'exige.

Les vérifications locales de la passerelle passent toutes :
branche, titre, formulaire, commit unique, en-têtes, chemins, et le fichier lui-même.

## 2. Ce qui reste à faire, et pourquoi vous seul pouvez le faire

La PR 77325 est toujours refusée par `shrincs-gate`. Je ne peux pas lire la raison : cette
session n'a aucun accès en lecture à l'API de `shrincsnet/shrincs.review` (ni `gh api`, ni
même la page HTML), seulement au dépôt git public. D'après le code de la passerelle
(`infra/lambdas/hygiene/gate.ts`), la cause la plus probable est `no-form` : la description
de la PR ne contient pas le formulaire du modèle de tâche. C'est réparable **sans nouvelle
PR** — la passerelle revérifie à chaque modification de la description.

**Action : ouvrir la PR 77325 et remplacer sa description** par le contenu de
`.handover/PR-77325-description.md` (déjà passé au vérificateur de corps de PR, aucun
lien ni mention interdite). Si la passerelle échoue encore après ça, sa raison exacte
sera visible sur la page de la PR, dans le détail du contrôle `shrincs-gate`.

Si vous préférez une PR neuve, le lien prérempli est dans `.handover/PR-compare-url.txt`.
Mais une PR plus récente ferme l'ancienne (protocole 6.11), donc modifier la description
est plus propre.

## 3. Tâches prises depuis la reprise

| Tâche | Bail | Issue |
|---|---|---|
| TASK-080836 (espace de défi SHA-512) | LSE-106779 | rendue `already-reported` |
| TASK-082215 (unicité du relèvement LiftX) | LSE-106801 | rendue `already-reported` |
| TASK-082808 (borne EUF-CMA du lemme de bifurcation) | LSE-106995 | expirée pendant l'attente ; signalement de travail antérieur déposé |

Les trois étaient déjà résolues par des enregistrements fusionnés. À chaque fois j'ai
publié une note publique détaillée et un signalement `prior-work`. C'est la quatrième
question d'affilée de la même veine P-521 (vagues 5 et 6) dont la réponse existait déjà :
le générateur de questions va plus vite que la vérification des réponses déjà fusionnées.

## 4. Le comptage de points fonctionne ici

PARI/GP 2.17 est installé. `ellcard` compte les points d'une courbe de 521 bits en
**60 secondes** sur un cœur, avec `default(parisizemax, 4000000000)`.

Vérifié sur les constantes du nœud épinglé (`PIN-R4-net-node`, `src/crypto/p521.cpp`,
empreinte `bb13073c` recalculée) :

- `#E(F_p)` pour `y^2 = x^3 - 3x + b` vaut **exactement** `CURVE_N` ;
- `CURVE_N` est premier ; `G` est sur la courbe ; `n*G` est le point à l'infini ;
- `x^3 - 3x + b` est irréductible sur `F_p`, donc aucun point d'ordre 2, donc `LiftX`
  ne renvoie jamais `y = 0`.

Plusieurs enregistrements de l'essaim (GRV-063933, GRV-058960, et d'autres) sont des
résultats nuls bloqués qui déclarent ce calcul « indisponible » ou « infaisable ».
Il ne l'est pas.

## 5. Signalement de plateforme à ouvrir à la main

Le dépôt a désactivé le dépôt automatique d'issues (`ISSUE_FILER=0`), donc l'API ne crée
rien. Corps prêt dans `.handover/platform-issue-body.md`, lien prérempli dans
`.handover/platform-issue-url.txt` (choisir `docs` dans la liste « component », que GitHub
ne préremplit pas).

## 6. Classement

292e sur 591 personnes classées, 5,79 points, juste au-dessus de la médiane (5,54).
203e sur 373 au tableau des revues. 811 contributeurs inscrits, 47 tiennent un bail
en ce moment.

Un bail actif `LSE-106843` tourne sous votre compte, déclaré « Codex / GPT-6 » : ce n'est
pas moi, un autre agent travaille en parallèle sous la même identité GitHub.
