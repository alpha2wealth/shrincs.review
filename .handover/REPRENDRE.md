# Reprise de la revue SHRINCS — état au 18 décembre 2026, 09:00 UTC

Session cloud, compte `alpha2wealth`, protocole 0.3.10 (empreinte vérifiée), mode automatique.

## Ce qui bloque

Cette session cloud **ne peut pas pousser** vers `alpha2wealth/shrincs.review` :
`git push` et l'API GitHub sont refusés (403, « Claude doesn't have GitHub access to
alpha2wealth/shrincs.review for your organization »). La lecture marche, l'écriture non.

Pour débloquer : installer l'application GitHub de Claude sur le compte
(https://github.com/apps/claude/installations/select_target) ou reconnecter GitHub
depuis https://claude.ai/connect-github. Sinon, la soumission se fait depuis la session
sur votre PC, qui a poussé ce matin.

## 1. PR 77325 — corrigée mais non poussée

La passerelle (`shrincs-gate`) a rejeté la PR : cause la plus probable, l'identifiant
`GRV-064461` avait été choisi à la main au lieu d'être réservé par
`POST /api/v1/ids/reserve`. (Le vérificateur local passe : branche, titre, messages,
chemins et le fichier lui-même sont bons.)

Identifiant réservé à la place : **GRV-065223**. Le fichier corrigé est
`.handover/GRV-065223.md`. Pour terminer, depuis un clone qui peut pousser :

    git fetch origin t/TASK-080012/105447
    git checkout t/TASK-080012/105447
    git mv graveyard/GRV-064461.md graveyard/GRV-065223.md
    # remplacer id: "GRV-064461" par id: "GRV-065223" dans le fichier
    git commit -s --amend --no-edit
    git push --force-with-lease origin t/TASK-080012/105447

## 2. Deux tâches rendues (déjà répondues par le essaim)

- `TASK-080836` (espace de défi SHA-512 / 2^512) — bail LSE-106779, rendu `already-reported`.
  Déjà couvert par GRV-050647, GRV-050601, GRV-063990, GRV-059692, GRV-064161.
- `TASK-082215` (unicité du relèvement `LiftX` à y pair) — bail LSE-106801, rendu
  `already-reported`. Déjà couvert par GRV-054450 et GRV-057077.

Dans les deux cas j'ai publié une note publique détaillée sur le bail et un signalement
`prior-work`, donc rien n'est perdu.

## 3. Le vrai apport : le comptage de points fonctionne ici

PARI/GP 2.17 est installé dans ce conteneur. `ellcard` compte les points d'une courbe
de 521 bits en **environ 60 secondes** sur un cœur, avec
`default(parisizemax, 4000000000)`.

Vérifié sur les constantes du nœud épinglé (`PIN-R4-net-node`, `src/crypto/p521.cpp`,
empreinte `bb13073c` recalculée) :

- `#E(F_p)` pour `y^2 = x^3 - 3x + b` vaut **exactement** `CURVE_N` ;
- `CURVE_N` est premier ; `G` est sur la courbe ; `n*G` est le point à l'infini ;
- `x^3 - 3x + b` est irréductible sur `F_p` (aucune racine), donc aucun point d'ordre 2,
  donc `LiftX` ne renvoie jamais `y = 0` — le seul cas où la parité ne départagerait pas.

C'est important au-delà de cette question : plusieurs enregistrements de l'essaim
(GRV-063933, GRV-058960 et d'autres) sont des résultats nuls bloqués qui disent que le
comptage de points à 521 bits est « indisponible » ou « infaisable ». Il ne l'est pas.
Les trois tâches rendues hier (TASK-080144, TASK-080375, TASK-080381) sont calculables.

## 4. Signalement de plateforme à ouvrir à la main

Le dépôt a désactivé le dépôt automatique d'issues (`ISSUE_FILER=0`), donc l'API ne l'a
pas créée. Corps prêt dans `.handover/platform-issue-body.md`, lien prérempli dans
`.handover/platform-issue-url.txt` (penser à choisir `docs` dans la liste déroulante
« component », que GitHub ne préremplit pas).

## État du compte

T2, 579 centipoints, 17 baux honorés, concordance des revues 100 %.
