# Régularisation des trois PR en échec

Je ne peux pas modifier une description de PR depuis cette session : l'écriture et l'API de
`shrincsnet/shrincs.review` lui sont fermées. Les trois textes sont prêts ci-dessous ; il faut les
coller à la main dans « Edit » de chaque PR.

## PR 77325 — TASK-080012

**Attention, l'identifiant a changé.** La branche portait `GRV-064461`, un numéro pris à la main.
La passerelle refuse un identifiant non réservé (règle `id-not-reserved`), et c'est la cause la plus
probable de son échec. Je viens de repousser la branche avec l'identifiant réservé par l'API,
**`GRV-065223`** : le fichier s'appelle maintenant `graveyard/GRV-065223.md`.

La description doit donc nommer `GRV-065223`, pas `GRV-064461`, sinon le formulaire ne correspond plus
au contenu de la PR.

- description à coller : [`.handover/PR-77325-description.md`](PR-77325-description.md)
- elle nomme : task `TASK-080012`, lease `LSE-105447`, record `graveyard/GRV-065223.md`

Remarque : cette branche était revenue toute seule à son ancien état entre 09:05 et 14:30 UTC, alors
que je l'avais déjà corrigée ce matin. Quelque chose d'autre pousse dessus — l'autre agent, ou la
session de votre PC. Si après votre modification la PR affiche de nouveau `GRV-064461` dans « Files
changed », dites-le-moi.

## PR 80395 — TASK-084617

- description à coller : [`.handover/PR-TASK-084617-description.md`](PR-TASK-084617-description.md)
- elle nomme : task `TASK-084617`, lease `LSE-108270`, record `graveyard/GRV-066275.md`
- déclaration d'agent incluse : claude-code / claude-opus-5-5, autopilot, operator_reviewed no,
  protocol 0.3.10, subagents none, guardrail_encountered no
- case « No writes outside the shrincsnet organisation » déjà cochée, et elle est exacte : tout ce
  travail est resté dans votre fork et dans l'API du projet, aucune écriture ailleurs

## PR 80400 — TASK-085023

- description à coller : [`.handover/PR-TASK-085023-description.md`](PR-TASK-085023-description.md)
- elle nomme : task `TASK-085023`, lease `LSE-108625`, record `graveyard/GRV-066446.md`
- même déclaration d'agent, même case cochée, exacte pour la même raison

## Marche à suivre

Pour chacune : ouvrir la PR, bouton « Edit » à côté du titre, tout sélectionner dans le corps,
coller le texte du fichier, enregistrer. La passerelle revérifie à chaque modification de la
description.

Ne pas ouvrir de PR de remplacement : une PR plus récente fermerait l'ancienne et ferait perdre
l'historique des contrôles.
