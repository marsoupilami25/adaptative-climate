# Revue de SPEC.md et CARD_SPEC.md — revue 4

Quatrième revue, faite le 2026-12-11. Elle compare [SPEC.md](../SPEC.md)
et [CARD_SPEC.md](../CARD_SPEC.md) au
[standard de spec](../SPEC_STANDARD.md) (issue #18). Les revues
précédentes sont archivées dans [SPEC_REVIEW_1.md](SPEC_REVIEW_1.md),
[SPEC_REVIEW_2.md](SPEC_REVIEW_2.md) et [SPEC_REVIEW_3.md](SPEC_REVIEW_3.md).

**Revue close le 2026-12-12** : tous ses points sont traités. SPEC.md a
le statut « agreed » après 4 revues, et CARD_SPEC.md après 1 revue.

Approche :

- La revue porte sur la forme : en-tête, plan, règles, vocabulaire,
  diagrammes. Elle ne change aucun comportement.
- Un point se règle en corrigeant, en complétant ou en allégeant le texte
  (S05-09). La revue ne revient pas sur les décisions des revues 1 à 3.
- Les numéros repartent de 1 : « A1 » ici n'est le « A1 » d'aucune autre
  revue.
- Les références sont les identifiants de règles, les sections des specs
  et les items `Sxx-yy` du standard.
- Chaque point donne le constat, sa conséquence et la question à
  trancher. Aucune décision n'est prise ici.

Statuts : ✅ traité (décision appliquée) · ⏳ ouvert · ❌ abandonné.

## Vue d'ensemble

| Partie | Points | Ouverts |
|---|---|---|
| A. En-tête et plan | 5 | 0 |
| B. Règles | 5 | 0 |
| C. Vocabulaire | 3 | 0 |
| D. Chapitres complexes | 1 | 0 |
| E. Diagrammes | 1 | 0 |

Vérifié par script, sans anomalie :

- SPEC.md : 254 règles en 50 préfixes, ancres correctes, numérotation
  dans l'ordre du texte, sommaire complet, aucun tag OPEN.
- SPEC.md : chaque option du §3.1 a sa valeur par défaut, et le §3.3
  donne les contrôles entre options (S02-05).
- SPEC.md : les valeurs d'exemple ne sont ni 0, ni toutes à 1 (S03-06).
- CARD_SPEC.md : 78 règles, ancres correctes, sommaire complet.
- Les deux specs : tous les liens et toutes les ancres existent.

## A. En-tête et plan

- ✅ **A1. Le statut de SPEC.md est périmé.** L'en-tête dit « Status:
  **agreed** (2026-11-17, after three reviews). The code will follow the
  spec. »
  - Depuis, l'issue #9 a modifié la spec, et le code existe.
  - S02-01 donne la forme `after <n> reviews`, sans phrase sur le
    process.

  Conséquence : le statut ne dit plus l'état de la spec.

  Question : quel statut, et quelle date ? Par exemple « draft » pendant
  cette revue, puis « agreed (<date>, after 4 reviews) » à sa clôture.

  Décision : garder « agreed », car la revue 4 ne porte que sur la forme
  et le comportement reste validé. Appliqué : « Status: **agreed**
  (2026-12-09, after 3 reviews) », date du merge de l'issue #9, sans la
  phrase sur le process. À la clôture de la revue 4, le statut deviendra
  « agreed (<date de clôture>, after 4 reviews) ».

- ✅ **A2. Les conventions de SPEC.md n'ont pas deux points du
  modèle** ([§8 du standard](../SPEC_STANDARD.md#8-template)).
  - Il manque « A rule states one requirement in one or two sentences.
    Its rationale follows in a **Why** block. »
  - Il manque « What is defined elsewhere is not repeated: a link points
    to it. »

  CARD_SPEC.md a les deux.

  Conséquence : un lecteur ou un agent qui part de SPEC.md ne voit pas
  ces deux règles d'écriture.

  Question : aligner les conventions de SPEC.md sur le modèle ?

  Décision : un document ne répète rien de son standard. Il y renvoie au
  début, et le standard fait foi. Appliqué :
  - SPEC.md et CARD_SPEC.md : le bloc « Conventions » est remplacé par
    « This spec follows the spec standard ». SPEC.md perd aussi deux
    redites : la forme `event [guard] / activity` de sa notation, qui
    renvoie à la §6 du standard, et « They are not rules » au §5.
    CARD_SPEC.md garde le lien vers le glossaire de SPEC.md, en tête de
    son §0.
  - ARCHITECTURE.md et CARD_ARCHITECTURE.md : le bloc « Conventions » et
    la phrase « the spec wins » sont remplacés par « This architecture
    follows the architecture standard ». Ce qui est propre à
    ARCHITECTURE.md (« spec §… », colonnes « Spec », noms des événements)
    passe en tête de son §0.
  - Standards : S02-01 et A02-01 demandent cette ligne à la place des
    conventions, et ajoutent que le document ne répète rien du standard.
    A01-02 dit désormais que l'id d'une règle pointe vers la spec, que
    `§` seul pointe vers l'architecture, et que la spec fait foi. Les
    deux modèles suivent.

- ✅ **A3. L'en-tête de CARD_SPEC.md est incomplet** (S02-01).
  - Il n'a pas de ligne de statut.
  - ~~Ses conventions ne disent pas que les numéros suivent l'ordre du
    texte, ni que ce qui n'est pas une règle n'a pas de numéro.~~ Réglé
    par A2 : le bloc est remplacé par le renvoi au standard.

  Question : quel statut donner à CARD_SPEC.md ?

  Décision : « draft » tant que la revue 4, sa première revue, est
  ouverte. Appliqué : « Status: **draft** (2026-12-09) », date de son
  dernier changement (issue #9). À la clôture de la revue 4, le statut
  deviendra « agreed (<date de clôture>, after 1 review) », en même
  temps que celui de SPEC.md.

- ✅ **A4. Les données stockées de l'entité viennent en dernier**
  ([S07-03](../SPEC_STANDARD.md#7-reactive-systems)).
  - La source donne ses données stockées en deuxième
    ([§1.2.2](../SPEC.md#122-data-storage-management)), après ses
    événements, comme dans le modèle.
  - L'entité les donne à la fin
    ([§1.3.6](../SPEC.md#136-stored-data)), après toutes ses fonctions.

  Conséquence : les deux acteurs n'ont pas le même plan. Déplacer
  §1.3.6 en §1.3.2 renumérote les sections §1.3.2 à §1.3.5. Le code et
  les tests citent ces sections 56 fois.

  Question : déplacer §1.3.6, ou garder le plan actuel de l'entité ?

  Décision : garder le plan de l'entité. Son §1.3.6 résume ce que
  chaque fonction garde, et renvoie à leurs règles : à la fin, il ne
  cite que des notions déjà définies. Le déplacer renumérotait aussi 12
  fichiers de tests et une centaine de renvois. Appliqué dans le
  standard : S07-03 ne fixe plus la place des données stockées, seulement
  qu'elles ont leur section.

- ✅ **A5. Quatre machines à états n'ont pas une section par état**
  ([S06-03](../SPEC_STANDARD.md#6-diagrams-and-mock-ups)). Leurs règles
  sont groupées par thème :
  - la confirmation de requête de mode
    ([§1.2.4](../SPEC.md#124-mode-request-confirmation) : `CONFIRMING`,
    `RETRY_WAIT`) ;
  - la gestion des réglages
    ([§1.2.5](../SPEC.md#125-setting-request-management) : `HOLD`,
    `SETTLE`, `ACTIVE`) ;
  - la machine des phases
    ([§1.3.3.3.1](../SPEC.md#13331-state-machine)) ;
  - le cycle de vie d'un problème
    ([§4.4](../SPEC.md#44-problem-lifecycle-logs-and-events)).

  Les machines de la source (§1.2.3) et de l'entité (§1.3.2) ont une
  section par état.

  Conséquence : pour savoir ce qui se passe dans un état, il faut lire
  toute la section. Découper renumérote des règles, si leur ordre change.

  Question : découper ces sections par état ? Ou garder le regroupement
  par thème pour ces machines, et le permettre dans le standard ?

  Décision : garder ces quatre machines telles quelles. La plupart de
  leurs règles valent pour plusieurs états (SRC-SET-2 « in `SETTLE` and
  `ACTIVE` », le resync de SRC-SET-8, SRC-REQ-4) : découper les aurait
  répétées ou placées arbitrairement, et aurait renuméroté SRC-SET,
  SRC-REQ et ENT-PHASE. Appliqué dans le standard : S06-03 demande une
  section par état quand les états font des choses différentes, et un
  regroupement par thème quand la plupart des règles valent pour
  plusieurs états. S07-03 renvoie à S06-03.

## B. Règles

- ✅ **B1. CARD-HUM n'est pas dans l'ordre du texte**
  ([S03-02](../SPEC_STANDARD.md#3-rules)).
  [CARD-HUM-4](../CARD_SPEC.md#card-hum-4) vient avant
  [CARD-HUM-3](../CARD_SPEC.md#card-hum-3).

  Conséquence : renuméroter touche aussi les commentaires du code, les
  marqueurs de test et les scénarios manuels qui citent ces deux règles.

  Question : échanger les numéros 3 et 4 ?

  Décision : quand la spec évolue, les numéros ne suivent plus forcément
  l'ordre du texte. En règle générale, un numéro ne change jamais, et la
  numérotation n'a pas à suivre l'ordre du texte. Une renumérotation
  reste possible pour les règles ajoutées depuis la dernière version
  « agreed », jusqu'à la suivante, et dans un cas exceptionnel. Rien ne
  change dans CARD_SPEC.md. Appliqué :
  - S03-02 : un numéro ne change jamais et n'est jamais réutilisé ; une
    nouvelle règle prend le numéro libre suivant de son préfixe ; les
    deux exceptions ;
  - CONTRIBUTING.md garde la consigne sur les règles renumérotées, pour
    ces exceptions.

- ✅ **B2. Des règles portent plusieurs exigences**
  ([S03-03](../SPEC_STANDARD.md#3-rules)).
  - Dans SPEC.md, 39 règles dépassent 60 mots, et 18 ont plus de trois
    phrases.
  - Les plus longues sont [SRC-SET-11](../SPEC.md#src-set-11) (145 mots),
    [CFG-SENS-1](../SPEC.md#cfg-sens-1) (128),
    [ENT-TGT-10](../SPEC.md#ent-tgt-10) (116) et
    [MON-ROLE-1](../SPEC.md#mon-role-1) (98).
  - Suivent ENT-EXT-2, ENT-EXT-1, ENT-FAN-5, SRC-UNUS-2, ENT-WAIT-1 et
    EVT-1.
  - CFG-SENS-1 redit aussi l'entrée *Offset* du glossaire (S05-03).
  - Dans CARD_SPEC.md, CARD-DIAL-5 a 63 mots. CARD-DEV-3 et CARD-CONF-4
    ont quatre phrases chacune.

  Conséquence : une règle à plusieurs exigences se teste mal, et un
  renvoi vers elle reste vague.

  Questions :
  - Découper en plusieurs règles, où une partie garde le numéro et les
    autres prennent de nouveaux numéros (S03-02) ? Ou garder une règle,
    avec ses cas en puces imbriquées (S05-02) ?
  - Sur quel périmètre : les 39 règles, ou les dix plus longues ?

  Décision (appliquée) : les 39 règles de plus de 60 mots. Pour chaque
  règle, dans cet ordre :
  1. retirer les redites, c'est-à-dire ce qu'une règle citée dit déjà, et
     les définitions du glossaire (S05-03) ;
  2. découper ce qui reste s'il y a plusieurs exigences : la première
     garde le numéro, les autres prennent un nouveau numéro, et les
     marqueurs des tests suivent ;
  3. sinon, garder une règle, avec ses cas en puces imbriquées.

  B2, B3 et B4 s'appliquent ensemble, en une passe par partie de la spec
  (source, entité, configuration et monitoring), chacune relue en diff.
  Passe terminée le 2026-12-12.

  Avancement :
  - Partie 1, §1.1 et §1.2 (EVT, EXEC, END, SRC-*), faite le 2026-12-11.
    SRC-SET-11 est découpée : le changement de mode fait sur l'appareil
    devient SRC-SET-15 (un test, un scénario manuel et un commentaire du
    code suivent).
  - Partie 2, §1.3 (entité), faite le 2026-12-11. Aucune règle découpée :
    les règles longues n'ont qu'une exigence, mise en puces.
  - Partie 3, §2 à §4 (configuration et monitoring), faite le 2026-12-11.
    Aucune règle découpée.
  - Partie 4, CARD_SPEC.md, faite le 2026-12-12. Peu de changements : le
    document suivait déjà le style.

- ✅ **B3. Des justifications sont dans les exigences**
  ([S03-04](../SPEC_STANDARD.md#3-rules)).
  - SPEC.md a 18 blocs Why pour 254 règles. CARD_SPEC.md en a 34 pour 78
    règles.
  - Une recherche de « so that », « since », « because » et « in order
    to » trouve 20 règles de SPEC.md. Dans certaines, « since » est
    temporel : il faut les relire une à une. Ce sont SRC-DATA-13,
    SRC-STATE-2, SRC-UNDISC-2, SRC-UNUS-2, SRC-SET-12, ENT-INIT-4,
    ENT-CAP-4, ENT-CAP-7, ENT-RANGE-6, ENT-FAN-7, ENT-REF-6, ENT-EXT-5,
    ENT-TGT-4, ENT-TGT-6, ENT-TGT-8, ENT-FANV-1, ENT-HUM-10, ENT-HA-2,
    CFG-LIM-1 et CFG-CHECK-3.
  - [ENT-RANGE-6](../SPEC.md#ent-range-6) n'a pas d'exigence propre.
    C'est la justification de la règle qui précède, avec un exemple
    (S03-07).
  - Quatre blocs ont un titre, comme `> **Why kept at a restart:**`, au
    lieu de `> **Why:**`. Ils sont dans §1.3.3.2 et §1.3.3.3.2.

  Conséquence : la règle mêle ce qu'il faut faire et pourquoi, ce qui la
  rallonge (B2).

  Questions :
  - Faut-il sortir ces justifications en blocs Why ?
  - ENT-RANGE-6 devient-elle le Why et l'exemple de ENT-RANGE-5, en
    perdant son numéro ?
  - Les Why avec un titre restent-ils permis ?

  Décisions :
  - Appliqué dans la passe de B2 : chaque justification va dans un
    bloc `> **Why:**` sous sa règle. Un « since » de temps reste.
  - Appliqué : ENT-RANGE-6 devient le Why et l'exemple de
    ENT-RANGE-5. Son numéro n'est pas réutilisé : il passe dans la
    nouvelle section « 6. Retired rules (informative) » de SPEC.md, avec
    son ancre. Ses deux liens dans SPEC.md vont vers ENT-RANGE-5, ou
    disparaissent quand ENT-RANGE-5 est déjà cité. Son marqueur est
    retiré de `test_1_3_4_capabilities.py`, qui cite déjà ENT-RANGE-5,
    et devient ENT-RANGE-5 dans `test_1_3_5_3_targets.py`. La couverture
    des règles reste complète (`rule_coverage.py` : 0 manquante).
  - Appliqué dans les standards : S03-10 et A03-06 envoient une règle ou
    une décision supprimée dans une dernière section, « Retired rules »
    ou « Retired decisions » : un tableau où elle garde son ancre. Le
    numéro libre suivant compte les numéros retirés. Les modèles et les
    checklists suivent ; la checklist de la spec ne demande plus une
    numérotation dans l'ordre du texte.
  - Appliqué : S03-04 permet un titre au Why quand il porte sur une
    partie de la règle (`> **Why kept at a restart:**`). SPEC.md ne
    change pas.

- ✅ **B4. Des phrases ont des parenthèses et des énumérations en ligne**
  ([S05-01, S05-02](../SPEC_STANDARD.md#5-style)).
  - Les parenthèses explicatives, hors simples liens, sont dans environ
    155 règles de SPEC.md (compte approximatif).
  - Elles sont dans 12 règles de CARD_SPEC.md : CARD-LOOK-4, CARD-LOOK-8,
    CARD-LOOK-9, CARD-DIAL-2, CARD-DIAL-5, CARD-PHASE-4, CARD-DEV-1,
    CARD-DEV-7, CARD-MODE-6, CARD-LIST-6, CARD-HUM-1 et CARD-CONF-2.
  - Il y a des énumérations en ligne après deux-points dans EXEC-1,
    SRC-DATA-13, ENT-STATE-6, ENT-WAIT-1, ENT-SET-1, ENT-TGT-4,
    ENT-HUM-14, ENT-DATA-2, CFG-NAME-2, CFG-SENS-3, CFG-TIMER-1 et
    MON-SEND-2.
  - Dans CARD_SPEC.md, il y en a dans CARD-DIAL-1 et CARD-CONF-4.

  Conséquence : les phrases sont plus longues et plus dures à lire.

  Question : traiter ces phrases dans la même passe que B2 et B3, règle
  par règle ?

  Décisions :
  - Appliqué : S05-01 précise qu'une parenthèse, dans une exigence, ne
    contient qu'un lien, un nom ou une unité, jamais une explication.
  - Appliqué dans la passe de B2, sur toutes les règles concernées,
    pas seulement les 39 de B2 : une parenthèse explicative devient une
    phrase si elle dit quelque chose, un Why si c'est une raison, et
    disparaît si elle redit une règle citée. Les énumérations en ligne
    passent en puces. CARD_SPEC.md est une quatrième partie de la passe.

- ✅ **B5. La note « Repairs issues » porte des exigences**
  ([S03-07](../SPEC_STANDARD.md#3-rules)). C'est la note de
  l'introduction du [§4](../SPEC.md#4-monitoring).
  - Elle redit [ENT-HVAC-5](../SPEC.md#ent-hvac-5),
    [ENT-FAN-7](../SPEC.md#ent-fan-7) et
    [ENT-FAN-8](../SPEC.md#ent-fan-8) : l'issue est levée tout de suite,
    avec un avertissement dans les logs, et sa fin est loggée en info.
  - Elle ajoute ce qu'aucune règle ne dit : ces issues n'ont pas de
    délai, et elles n'allument pas de capteur de monitoring.

  Conséquence : une partie du comportement n'est que dans une note,
  hors des règles et donc des tests.

  Question : mettre ce que la note ajoute dans une règle, et réduire la
  note à une phrase avec des liens ?

  Décision : à la relecture, la note ne crée pas d'exigence. ENT-HVAC-5
  lève l'issue sans délai, et les problèmes du monitoring sont ceux des
  tableaux de §4.2 et §4.3, où les issues Repairs ne sont pas. La note
  explique la frontière entre Repairs et monitoring, ce qui est son
  rôle (S03-07) ; son défaut est la redite. Appliqué : la note est
  réduite à cette frontière, avec les liens vers les trois règles. La
  levée, l'avertissement et la fin loggée en info, déjà dans les règles,
  sont retirés.

## C. Vocabulaire

- ✅ **C1. « Step » nomme deux notions**
  ([S05-04](../SPEC_STANDARD.md#5-style)).
  - Le glossaire a deux entrées : *Step (temperature)*, le pas des
    cibles, et *Step (of an actor)*, le traitement d'un événement puis
    de la file interne ([EXEC-1](../SPEC.md#exec-1)).
  - L'entrée *Step (of an actor)* dit aussi quand l'entité envoie à ses
    sources, ce qui est une règle.

  Conséquence : dans une règle, « step » seul est ambigu.

  Question : renommer le pas d'un acteur ? Et réduire son entrée à une
  définition avec un lien ?

  Décision (appliquée le 2026-12-12) :
  - « step » seul reste le step d'un acteur, comme dans le code
    (`end_of_step()`) ;
  - le pas des cibles s'écrit « temperature step » ou « humidity step »,
    dans SPEC.md, CARD_SPEC.md et ARCHITECTURE.md. Le titre du §1.3.4.4
    devient « Temperature step », avec son ancre ;
  - le glossaire a les entrées *Temperature step, humidity step* et
    *Step*. L'entrée *Step* se réduit à sa définition et au lien vers
    EXEC-1 : la phrase sur l'envoi en fin de step, qui est une règle
    (ENT-SEND-3, MON-SEND-1), en sort.

- ✅ **C2. « Entity » et « AC entity » sont des synonymes**
  ([S05-04](../SPEC_STANDARD.md#5-style)).
  - Une seule entrée du glossaire donne les deux mots.
  - SPEC.md emploie « AC entity » 84 fois, et « entity » seul ailleurs.
  - CARD_SPEC.md emploie « AC entity » (20 fois), car la card montre
    aussi d'autres entités.

  Question : garder un seul mot dans chaque spec ? Lequel ?

  Décision (appliquée le 2026-12-12) : « AC entity » partout, dans les
  deux specs. Une entrée crée plusieurs entités Home Assistant (l'AC
  entity, les capteurs de monitoring, le switch du contrôle extérieur),
  et il y en aura d'autres : « entity » seul serait ambigu. « entity »
  seul garde le sens générique de Home Assistant. Le glossaire n'a plus
  que l'entrée *AC entity*. Le titre du §1.3 devient « AC entity
  behavior », avec son ancre. ARCHITECTURE.md suivra à l'étape de
  l'architecture.

- ✅ **C3. La notation `←` est dans une phrase**
  ([S05-07](../SPEC_STANDARD.md#5-style)). `x ← v` est une notation des
  diagrammes, définie avec eux en §1.1.
  [SRC-REQ-4](../SPEC.md#src-req-4) l'emploie dans sa phrase : « the
  state confirmed becomes the new one (`r ← r2`) ».

  Question : retirer la parenthèse, que la phrase dit déjà ?

  Décision (appliquée le 2026-12-12) : la parenthèse est retirée. Les
  autres `←` restent dans les tableaux d'activités et les notes des
  diagrammes.

## D. Chapitres complexes

- ✅ **D1. Peu de chapitres ont les parties Concepts, Algorithm et
  Details** ([S04-01](../SPEC_STANDARD.md#4-complex-chapters)). Seuls
  §1.3.3.2 (Mono-source) et §1.3.3.3.2 (Wanted phase) les ont. Des
  chapitres longs mêlent définitions, ordre des décisions et cas :
  - [§1.1.2](../SPEC.md#112-events-and-data) Events and data,
    environ 170 lignes ;
  - [§1.2.2.3](../SPEC.md#1223-update-on-each-change-of-the-source-entity)
    Update, environ 120 lignes ;
  - [§1.3.4.1](../SPEC.md#1341-principle) Principle, environ 120 lignes ;
  - [§1.3.5.3](../SPEC.md#1353-temperature-targets) Temperature targets,
    environ 260 lignes ;
  - [§1.3.5.4](../SPEC.md#1354-fan-and-swing-values) Fan and swing
    values, environ 110 lignes ;
  - [§1.3.5.5](../SPEC.md#1355-humidity) Humidity, environ 105 lignes.

  Les machines à états (§1.2.4, §1.2.5, §1.3.3.3.1) relèvent plutôt de
  A5.

  Conséquence : restructurer renumérote des sections. Les règles gardent
  leur numéro (S03-02).

  Questions :
  - Quels chapitres restructurer ?
  - Le standard ne dit pas ce qui rend un chapitre « complexe ». Faut-il
    le préciser ?

  Décision (appliquée le 2026-12-12) :
  - L'introduction du §4 du standard précise qu'un chapitre est complexe
    quand son comportement est une chaîne de décisions sur plusieurs
    notions, qu'on suit avec un algorithme. La longueur seule ne compte
    pas, et un chapitre rangé par événement ou par sujet, sous des
    sous-titres en gras, n'est pas complexe.
  - Aucun des six chapitres n'est restructuré : ce sont des tableaux de
    référence ou des règles rangées par événement. Rien n'est renuméroté.

## E. Diagrammes

- ✅ **E1. Les exemples de séquence ont des notes**
  ([S06-02](../SPEC_STANDARD.md#6-diagrams-and-mock-ups)). Les diagrammes
  du [§5](../SPEC.md#5-sequence-examples-informative) ont 91 lignes
  `Note`. S06-02 veut des diagrammes sans notes, et la subtilité
  expliquée sous le diagramme. Dans un exemple de séquence, les notes
  donnent l'état des acteurs à chaque pas.

  Question : appliquer S06-02 au §5, en passant les notes sous chaque
  diagramme ? Ou dire dans le standard que les exemples de séquence
  gardent leurs notes ?

  Décision (appliquée le 2026-12-12) : S06-02 était trop strict. Un
  label ou une note est permis quand il est nécessaire et ne surcharge
  pas le diagramme ; une explication plus longue va dans le texte sous
  le diagramme. Le §5 ne change pas.
