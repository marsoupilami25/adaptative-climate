# Revue d'ARCHITECTURE.md et CARD_ARCHITECTURE.md — revue 1

Première revue des architectures, faite le 2026-12-12. Elle compare
[ARCHITECTURE.md](../ARCHITECTURE.md) et
[CARD_ARCHITECTURE.md](../CARD_ARCHITECTURE.md) au
[standard d'architecture](../ARCHITECTURE_STANDARD.md) (issue #18). Elle
suit la revue 4 des specs, archivée dans
[SPEC_REVIEW_4.md](SPEC_REVIEW_4.md).

Approche :

- La revue porte sur la forme et le périmètre : en-tête, plan,
  décisions, contenu, vocabulaire. Elle ne change aucun choix de
  conception.
- Les numéros repartent de 1 : « A1 » ici n'est le « A1 » d'aucune revue
  des specs.
- Les références sont les identifiants des décisions, les sections des
  documents et les items `Axx-yy` du standard. Le style suit le standard
  de spec (`Sxx-yy`), comme le dit l'introduction du standard
  d'architecture.
- Chaque point donne le constat, sa conséquence et la question à
  trancher. Aucune décision n'est prise ici.

Statuts : ✅ traité (décision appliquée) · ⏳ ouvert · ❌ abandonné.

## Vue d'ensemble

| Partie | Points | Ouverts |
|---|---|---|
| A. En-tête et plan | 5 | 0 |
| B. Décisions | 7 | 0 |
| C. Contenu | 6 | 0 |
| D. Vocabulaire et style | 4 | 0 |

Vérifié par script ou à la lecture, sans anomalie :

- Les deux documents : tous les liens et toutes les ancres existent.
- ARCH-1 à ARCH-19 et CARD-ARCH-1 à CARD-ARCH-22 : chaque numéro existe
  une fois, avec son ancre. Aucune décision n'a été supprimée, donc il
  n'y a pas besoin d'une section *Retired decisions* (A03-06).
- A01-04 : le fichier de la card est décrit dans ARCHITECTURE.md §13, et
  CARD_ARCHITECTURE.md y renvoie.
- A04-02 : les ports du §6 d'ARCHITECTURE.md sont décrits dans les mots
  du cœur.
- A04-04 : le code copié de la card (§4 et §7) dit ce qui est copié, de
  quelle version, où, comment il est mis à jour et patché, et quand un
  élément est copié ou utilisé tel quel.
- A03-03 pour ARCHITECTURE.md : le cœur pur (ARCH-1), les ports et
  adapters (ARCH-2) et les vues (ARCH-8) sont nommés, avec leur raison.

## A. En-tête et plan

- ✅ **A1. Le statut d'ARCHITECTURE.md est périmé.** L'en-tête dit
  « Status: **draft** (2026-11-17), built from `SPEC.md` (agreed
  2026-11-17). »
  - SPEC.md est maintenant « agreed (2026-12-12, after 4 reviews) ».
  - ARCHITECTURE.md a changé depuis : humidité, puis issue #9 (ARCH-16 à
    ARCH-19).
  - A02-01 ne prévoit que « draft ». Il n'a ni statut « agreed » ni
    nombre de revues, contrairement à S02-01.

  Conséquence : le lecteur ne sait ni sur quelle version de la spec
  l'architecture s'appuie, ni si elle est validée.

  Question : quel statut, et quelle date ? Faut-il que A02-01 permette
  « agreed (<date>, after <n> reviews) », comme pour la spec ?

  Décision : aligner A02-01 sur S02-01. Le statut est « draft (<date>) »
  ou « agreed (<date>, after <n> reviews) », suivi dans les deux cas de
  « built from SPEC.md (agreed <date>) ». Appliqué : « Status: **draft**
  (2026-12-09), built from `SPEC.md` (agreed 2026-12-12). » La date est
  celle du dernier changement de fond (issue #9). Le document reste
  « draft » car il n'a jamais eu de revue, comme CARD_SPEC.md à la
  revue 4. À la clôture de cette revue, il passera à « agreed (<date de
  clôture>, after 1 review) ».

- ✅ **A2. CARD_ARCHITECTURE.md n'a pas de statut** (A02-01). Le
  document commence par son titre, puis la ligne du standard.

  Question : quel statut ? Par exemple « draft (<date>), built from
  `CARD_SPEC.md` (agreed 2026-12-12) ».

  Décision : comme ARCHITECTURE.md. Appliqué : « Status: **draft**
  (2026-12-09), built from `CARD_SPEC.md` (agreed 2026-12-12). » La
  date est celle du dernier changement de fond (issue #9). À la clôture
  de cette revue, il passera à « agreed (<date de clôture>, after 1
  review) ». A02-01 et le modèle du standard écrivent maintenant
  `<spec>` au lieu de `SPEC.md` : le fichier de la spec que suit
  l'architecture (A01-04).

- ✅ **A3. Le plan d'ARCHITECTURE.md ne suit pas A02-02.**
  - Le §11 s'appelle « Python package layout ». Le standard dit « Source
    tree ».
  - Le §13 « Card and release » vient après le §12 Traceability. Le
    standard met les sujets avant l'arbre et la traçabilité.

  Conséquence : renommer ou déplacer change les numéros des §11 à §13.
  Une vingtaine de renvois les citent :
  - les liens de CONTRIBUTING.md, dev/README.md et
    CARD_ARCHITECTURE.md ;
  - les commentaires du code : « ARCHITECTURE §11 » dans les modules
    d'interface, « §13 » dans `card.py`, `release.yml` et deux tests ;
  - les liens internes du document.

  Question : déplacer le §13 avant l'arbre (§11 Card and release, §12
  Source tree, §13 Traceability) ? Ou garder le plan et dire dans A02-02
  que l'ordre est indicatif ?

  Décision : le code ne cite plus aucune section, seulement
  des ids. Les sections peuvent alors suivre A02-02. Dans l'issue #18, en
  cinq étapes :
  1. les règles : *Cite ids, not sections* dans CONTRIBUTING, A03-07,
     S03-11 et l'id `SEQ-<n>` des exemples de séquence (S07-05) ;
  2. une décision pour tout ce que le code cite sans décision (une partie
     de B5 et B6), et les ids SEQ dans SPEC.md ;
  3. les renvois du code vers les sections des architectures, remplacés
     par des ids ;
  4. la réorganisation des deux architectures (A3, A4) ;
  5. les renvois du code et des tests vers les sections des specs,
     remplacés par des ids, et les fichiers de tests renommés sans numéro
     de section.

  Avancement : étapes 1 à 4 faites le 2026-12-12. Appliqué pour
  ARCHITECTURE.md : le §13 Card and release devient le §11, le §11
  Python package layout devient le §12 Source tree, le §12 Traceability
  devient le §13. Les liens des documents suivent. Étape 5 : le code de
  l'intégration et ses tests citent des ids, les fichiers des tests de
  la spec sont nommés par fonction (`test_source_state.py`), la card et
  ses tests citent des ids. Les cinq étapes sont faites : le code ne cite
  plus aucune section.

- ✅ **A4. Le plan de CARD_ARCHITECTURE.md ne suit pas A02-02.**
  - Le §1 s'appelle « Context », et non « System context ».
  - L'arbre (§3) vient avant les composants (§5) et les sujets (§4, §6 à
    §8). Le standard le met après.
  - Les composants (§5) viennent après le code copié (§4). Le standard
    les met en §3.

  Conséquence : remettre l'ordre renumérote les §1 à §8. Une trentaine
  de renvois les citent :
  - les liens de CONTRIBUTING.md, dev/README.md, CARD_TESTS.md et
    ARCHITECTURE_STANDARD.md ;
  - les commentaires du code : « CARD_ARCHITECTURE.md §4 » dans les
    shims et les scripts, « §8 » dans `vite.config.ts`, `.gitignore` et
    `card.py` ;
  - deux de ces commentaires sont dans le code copié et viennent du
    patch `plus-minus-buttons` : les changer oblige à réécrire le patch.

  Question : réordonner ? Ou garder le plan, comme pour A3 ?

  Décision : réordonner selon A02-02, à l'étape 4 de la décision de
  [A3](#a-en-tête-et-plan). Appliqué : 0 Terms, 1 System context, 2
  Principles, 3 Components, 4 Layout of the features, 5 Copied code, 6
  Update of the copy, 7 Build, 8 Source tree, 9 Traceability. Les liens
  des documents suivent.

- ✅ **A5. Les tableaux de termes.**
  - ARCHITECTURE.md définit package, component et module deux fois :
    dans son §0 et au début de son §3 (S05-03).
  - Le tableau de CARD_ARCHITECTURE.md n'a pas la colonne *More*
    (A02-02).
  - Il ne reprend aucun terme de CARD_SPEC.md, comme *feature*, *HA
    feature* ou *list*. Le §1 emploie pourtant « HA features ».
  - Il ne dit pas ce qu'est un composant (A04-05).

  Question : retirer la définition du §3 d'ARCHITECTURE.md, avec un lien
  vers le §0 ? Compléter le tableau de la card : colonne *More*, termes
  de CARD_SPEC.md en lien, et *component* ?

  Décision (2026-12-12) : dans ARCHITECTURE.md, les exemples passent dans
  la ligne du §0, et l'intro du §3 renvoie au §0. Le §0 de
  CARD_ARCHITECTURE.md a deux groupes avec une colonne *More* : les termes
  de la card spec qu'il emploie (*Feature*, *HA feature* vers
  CARD-HAF-1, *Dial*, *Header*), puis ses propres termes, avec
  *Component* en plus et un lien vers la décision de chacun.

## B. Décisions

- ✅ **B1. ARCH-1 à ARCH-11 ont un `*Why:*` en ligne.** A03-01 demande
  un bloc `> **Why:**`. ARCH-12 à ARCH-19 et toutes les décisions de la
  card ont déjà le bloc.

  Conséquence : deux formes dans le même document.

  Question : passer les onze en bloc, sans changer leur texte ?

  Décision (2026-12-12) : oui. Les onze passent en bloc `> **Why:**`,
  texte inchangé.

- ✅ **B2. Des décisions n'ont pas de Why** (A03-02) :
  - ARCH-14, une seule version ;
  - CARD-ARCH-3, les trois niveaux de changement ;
  - CARD-ARCH-8, la vérification avec `superstruct` ;
  - CARD-ARCH-10, 11 et 13, la mise en page des features. Le Why de
    CARD-ARCH-12 sert peut-être aussi à CARD-ARCH-10 et 11.

  Question : écrire un Why pour chacune ? Certaines ne sont peut-être pas
  des décisions ([C2](#c-contenu)).

  Décision (2026-12-12) : un Why pour chacune des six. Le texte que C2
  remet en cause (la valeur de CARD-ARCH-13, les définitions de
  CARD-ARCH-10 et 11) reste à trancher en C2.

- ✅ **B3. Des décisions n'ont pas de nom en gras** (A03-01) :
  - ARCH-16 ;
  - CARD-ARCH-7 à CARD-ARCH-22. CARD-ARCH-10 a seulement un mot en gras
    dans sa phrase ;
  - CARD-ARCH-3 a un nom en gras, mais sans point : « **Three levels of
    change**, from… ».

  Conséquence : seize décisions de la card ne se repèrent qu'à leur
  numéro.

  Question : donner un nom à chacune ?

  Décision (2026-12-12) : un nom court en gras, terminé par un point,
  pour chacune des dix-huit. ARCH-16 perd sa première phrase, que le nom
  redit ; CARD-ARCH-10 et 11 perdent le gras dans leur phrase.

- ✅ **B4. Des décisions longues contiennent leur mécanisme** (A03-04).

  | Décision | Mots | Ce qu'elle contient en plus du choix |
  |---|---|---|
  | ARCH-3 | environ 230 | les deux niveaux de files, le début et la fin d'un stimulus, quand la file des stimuli se remplit, le démarrage |
  | ARCH-7 | environ 160 | les deux côtés d'un timer, un diagramme de séquence, le numéro de chaque démarrage |
  | ARCH-4 | environ 150 | le lancement des appels, le retour des erreurs et de la prévision |
  | ARCH-11 | environ 140 | pourquoi un stimulus finit, la limite de 1000 steps, ce que fait le garde |

  Le §5 redit déjà une partie d'ARCH-3 : le début et la fin d'un
  stimulus.

  Question : garder dans chaque décision le choix et sa raison, et
  déplacer le mécanisme dans une section ? Par exemple le §5 pour ARCH-3
  et ARCH-4, et une section des timers pour ARCH-7.

  Décision (2026-12-12) : chaque décision garde son choix et son Why. Le
  mécanisme part dans une section existante : le §5 pour ARCH-3 (la file
  des stimuli, le démarrage), ARCH-4 (*Outgoing calls*) et ARCH-11 (la
  spec garantit qu'un stimulus finit, dans *Bounds of the queues*) ; le
  §6 pour ARCH-7 (*Timers*, avec le diagramme). ARCH-23 reste tel quel :
  ses puces sont le choix lui-même.

- ✅ **B5. Des choix sont écrits dans les sections, sans numéro ni
  Why** (A03-01). Exemples :
  - §4.2 : l'ordre des fonctions de l'AC entity dans un step (`ACstm`,
    `ACmom`, `ACcam`, `ACsem`), « so that a step is deterministic ». Le
    code le cite : « ARCHITECTURE §4.2 » dans `entity.py` ;
  - §4.1 : les capacités provisoires, gardées en mémoire seulement ;
  - §6 : les offsets, appliqués par l'AC entity et non par les adapters ;
  - §7 : un `Store` par entrée, une partie par acteur ;
  - §8 : l'empreinte de la configuration, stockée par l'AC entity ;
  - §8 : les vues, ajoutées avant le stimulus de démarrage ;
  - card §8 : Vite en mode librairie, les dépendances embarquées.

  Conséquence : une revue ou un commentaire de code ne peut citer que la
  section. Certains choix n'ont pas de raison écrite.

  Question : numéroter ces choix (ARCH-20 et suivants, CARD-ARCH-23 et
  suivants), et laisser le reste des sections décrire le mécanisme ? Ou
  admettre qu'une section porte des choix non numérotés ?

  Avancement : l'étape 2 de la décision de [A3](#a-en-tête-et-plan) a
  créé une décision pour tout ce que le code cite : ARCH-20 (modules
  d'interface), ARCH-21 (ordre des fonctions), ARCH-22 (un store par
  entrée), ARCH-23 (empreinte de la configuration), ARCH-24 (ordre du
  setup), CARD-ARCH-23 (la copie reste le code du frontend), CARD-ARCH-24
  (shims), CARD-ARCH-25 (mise à jour par script), CARD-ARCH-26 (build).
  Les autres choix de la liste restent à trancher ici.

  Décision (2026-12-12) : un choix qui a une raison est une décision
  numérotée, une section décrit le mécanisme (A03-07). Les offsets et les
  unités deviennent ARCH-25 *Units at the edge, offsets in the core*, dans
  le §6. Les capacités provisoires du §4.1 ne sont pas un choix
  d'architecture (la spec le décide, SRC-DATA-13) : la redite « in memory
  only » est retirée.

- ✅ **B6. La stack n'est pas une décision** (A04-07).
  - ARCHITECTURE.md ne dit rien du langage, de la version minimale de
    Home Assistant (2026.6.0 dans `hacs.json`) ni de l'absence de
    dépendance (`requirements` vide).
  - Le §8 de CARD_ARCHITECTURE.md liste Vite, TypeScript, Lit et les
    dépendances embarquées en puces, sans numéro ni Why.

  Question : une décision de stack par document ?

  Avancement : CARD-ARCH-26 fixe la stack de la card (étape 2 de la
  décision de [A3](#a-en-tête-et-plan)). Reste ARCHITECTURE.md.

  Décision (2026-12-12) : ARCH-26 *Python and Home Assistant only*, dans
  le §2 : Python dans la version de Home Assistant, pas de `requirements`,
  la stack de la card renvoyée à CARD-ARCH-26.

- ✅ **B7. CARD_ARCHITECTURE.md ne nomme pas son pattern** (A03-03). La
  card montre l'état de l'AC entity et appelle ses services, sans logique
  de l'intégration. L'AC entity est le modèle, la card la vue et le
  contrôleur : c'est le pattern MVC. Le §1 ne cite que
  [CARD-GEN-4](../CARD_SPEC.md#card-gen-4).

  Question : ajouter un principe qui nomme MVC, avec sa raison ?

  Décision (2026-12-12) : CARD-ARCH-27 *Model, view, controller*, en tête
  du §2. La phrase du §1 « It holds no logic of the integration » y
  renvoie.

## C. Contenu

- ✅ **C1. Les architectures redisent du comportement** (A01-02).
  Exemples :
  - §4.1 : l'AC entity n'utilise les capacités provisoires que pour
    afficher et accepter ([ENT-CAP-5](../SPEC.md#ent-cap-5)). Les
    confirmations de suppression de l'humidité ne sont pas annulées quand
    la source entity quitte son mode
    ([SRC-DATA-14](../SPEC.md#src-data-14)) ;
  - §4.2 : rien n'est envoyé à une source `UNDISCOVERED`. Les issues
    Repairs ne sont pas des problèmes du monitoring (note du §4 de
    SPEC.md) ;
  - §8 : à l'unload, rien n'est envoyé aux source entities et aucun
    événement n'est émis ([END-1](../SPEC.md#end-1)) ;
  - §9 : le sort d'une entrée YAML invalide
    ([CFG-YAML-5](../SPEC.md#cfg-yaml-5)), rien n'est refusé au
    démarrage ([CFG-MODE-5](../SPEC.md#cfg-mode-5)), pas d'options flow
    pour une entrée importée ([CFG-YAML-3](../SPEC.md#cfg-yaml-3)) ;
  - §10 : `available` à false en `INIT` et `NO_SOURCE`, le switch
    seulement avec le capteur extérieur et `rest_management` ;
  - CARD-ARCH-17 : pas de libellé, la valeur au milieu de la barre, la
    couleur du mode mêlée au fond
    ([CARD-HUM-4](../CARD_SPEC.md#card-hum-4)).

  Conséquence : deux textes à tenir à jour. S'ils divergent, la spec
  fait foi (A01-02), mais le lecteur ne le voit pas.

  Question : réduire chaque passage au lien, et ne garder que ce que fait
  le code ?

  Décision (2026-12-12) : oui. Chaque passage garde ce que fait le code
  (fonction, port, module), et le lien porte le comportement. L'entrée
  YAML invalide n'est plus décrite qu'une fois, en lien (§8, §9). Le
  tableau du §10 cite ENT-INIT-3 et ENT-NOSRC-2. « An imported entry has
  no options flow » reste au §9 : il dit où la règle s'applique.

- ✅ **C2. Des passages ne sont pas des décisions** (A01-03).
  - ARCHITECTURE.md §13, « Testability of ENT-CARD-1 » : c'est une
    stratégie de test, qui irait dans TESTS.md.
  - ARCH-13 : « When the file is missing (not built), the integration
    logs a warning ». C'est un comportement observable, que la spec ne
    donne pas.
  - CARD-ARCH-19 : « `ac-device` centers the device line in the height
    of the row », et son Why « the bubbles show under the row ». C'est
    l'exemple rejeté de A01-03 : de la spec et un commentaire de code.
  - CARD-ARCH-13 : « about 140 px, set in the code and tuned in the
    manual tests ». C'est une valeur du code.
  - CARD-ARCH-10 et 11 définissent la hauteur « automatique » et « room
    in height ». [CARD-LOOK-5](../CARD_SPEC.md#card-look-5) et
    [CARD-LOOK-6](../CARD_SPEC.md#card-look-6) emploient ces notions
    sans les définir : ce sont peut-être des définitions de la spec.

  Question : envoyer chaque passage à sa place (spec, commentaire de
  code, TESTS.md), ou le garder ?

  Décision (2026-12-12) : la testabilité d'ENT-CARD-1 passe dans le §2 de
  TESTS.md. ARCH-13 garde le fichier manquant : seul un checkout de
  développement ne l'a pas (ARCH-15). CARD-ARCH-19 perd le centrage
  (CARD-HAF-3 le dit) et les bulles, que le commentaire de
  `ha-features.ts` porte. CARD-ARCH-13 perd la valeur, que le commentaire
  de `LIST_MIN_WIDTH` porte. *Automatic height* et *Room in height* sont
  définis dans le §0 de CARD_SPEC.md ; CARD-ARCH-10 et 11 gardent
  comment la card les détecte.

- ✅ **C3. Le capteur d'humidité manque à plusieurs endroits**
  (A04-01). La spec a `H=>AC_humidity(h)`, `humidity@H`,
  `S=>AC_humidity(h)` et `humidity@S`. Ils manquent :
  - au diagramme du §1, qui n'a pas de capteur d'humidité ;
  - à ARCH-2, dans la liste des événements que font les adapters ;
  - à ARCH-6, dans la liste des données ;
  - au §5 : dans le tableau des événements initiaux, et dans la borne de
    la file externe de l'AC entity.

  Les §4.2, §6 et §8 les ont déjà.

  Question : compléter ces cinq endroits ?

  Décision (2026-12-12) : oui. Le diagramme du §1 a un capteur
  d'humidité, ARCH-2 cite `H=>AC_humidity`, ARCH-6 `humidity@S` et
  `humidity@H`, le §5 `H=>AC_humidity` et `S=>AC_humidity` (borne
  « about 6 »).

- ✅ **C4. Le §7 ne dit pas où est défini le format stocké** (A04-03).
  Il dit ce qui est stocké, quand c'est sauvegardé et comment un ancien
  format est relu. Le format est défini dans `core/entity/stored.py`,
  `core/source/storage.py` et, pour les capacités,
  `core/model/values.py`.

  Question : ajouter ces modules au tableau du §7 ?

  Décision (2026-12-12) : oui, dans une colonne *Format*. Le composant qui
  stocke chaque partie est déjà donné par la colonne *Part* et ARCH-22.

- ✅ **C5. L'arbre et la traçabilité de la card** (A04-05, A04-06).
  - Au §3, `src/ac/` tient en une ligne. L'arbre ne suit pas les
    composants du §5, qui citent pourtant `monitoring.ts`,
    `ha-features.ts` ou `localize.ts`.
  - Le tableau du §9 n'a pas de colonne des modules.

  Question : détailler `src/ac/` par composant, et ajouter les modules à
  la traçabilité ?

  Décision (2026-12-12) : l'arbre du §8 détaille `src/ac/`, un module par
  ligne avec son composant. Le tableau du §9 reste au niveau des
  composants : l'arbre donne les modules, et le code de la card ne suit
  pas les sections de la spec (A04-06).

- ✅ **C6. Deux exigences de la spec n'ont pas d'id** (S03-01,
  S03-11). Trouvé à l'étape 5 de la décision de
  [A3](#a-en-tête-et-plan), quand le code a cessé de citer les sections.
  - [§2.1](../SPEC.md#21-entities-created) : l'entity id des entités
    créées ne suit pas la langue de Home Assistant, seul le nom affiché
    la suit. Le texte ne le dit pas, mais le code le fait
    (`monitoring_sensors.py`, `outside_switch.py`).
  - [§2.2](../SPEC.md#22-attributes-of-the-ac-entity) : « Home
    Assistant shows the names of the extra attributes in the language of
    the user… » est une exigence écrite en prose, après le tableau, sans
    numéro (`climate_view.py`).

  Conséquence : le code ne peut pas citer ces exigences. Il dit
  seulement « as the spec asks » ou « the entity id of the spec ». Un
  test ne peut pas les marquer non plus.

  Question : en faire des règles (par exemple ENT-HA-4 et ENT-HA-5, dans
  le §2.3, ou un nouveau préfixe pour le §2), avec leurs tests ?

  Décision (2026-12-12) : un nouveau préfixe, ENT-LANG (comme CARD-LANG).
  ENT-LANG-1, dans le §2.1 : les entity ids ne suivent pas la langue.
  ENT-LANG-2, dans le §2.2, à la place de la prose : les noms des
  attributs et les valeurs traduits. Les deux tests qui les vérifiaient
  ont leur marqueur, le code cite les deux règles.

## D. Vocabulaire et style

- ✅ **D1. Le vocabulaire de la revue 4 n'est pas encore appliqué.**
  - « AC entity » ([décision C2 de la revue
    4](SPEC_REVIEW_4.md#c-vocabulaire)) : ARCHITECTURE.md dit encore
    « the entity » 30 fois, CARD_ARCHITECTURE.md 6 fois. Quelques-uns ont
    un autre sens, comme « the entity called », qui est la source
    entity.
  - « humidity step » (décision C1) : CARD-ARCH-17 dit « the step and
    range of the entity ». ARCHITECTURE.md est déjà à jour (ARCH-16).

  Question : appliquer les deux décisions, en relisant chaque
  occurrence ?

  Décision (2026-12-12) : appliquées, occurrence par occurrence.
  ARCHITECTURE.md dit « the AC entity » 24 fois de plus. « The entity
  called » reste : c'est la source entity. CARD_ARCHITECTURE.md dit
  « humidity step and range of the AC entity » (CARD-ARCH-17), « modes of
  the AC entity » et « when the AC entity has one ». « The entity of its
  card » et « without the entity » restent : ils sont génériques.

- ✅ **D2. Des liens vers une section de la spec n'ont pas « of the
  spec ».**
  - Le §0 d'ARCHITECTURE.md pose la convention « §… of the spec ».
    A01-02 dit que `§` seul désigne l'architecture.
  - Cinq liens ne la suivent pas : dans ARCH-8 (§1.3.6), dans les Why
    d'ARCH-17 (§1.3.3.2, §1.3.3.3), d'ARCH-18 (§1.3.2 à §1.3.5) et
    d'ARCH-19 (§1.3.5.6), et au §9 (§3.1.3).
  - CARD_ARCHITECTURE.md n'a pas cette convention. Ses liens vers les
    sections de CARD_SPEC.md sont dans des colonnes *Spec* ou *Rules*.

  Question : corriger les cinq liens ? Et déplacer la convention du §0
  vers A01-02, pour que les deux architectures la suivent sans la
  répéter ?

  Décision (2026-12-12) : oui aux deux. Les cinq liens finissent par
  « of the spec ». La phrase du §0 d'ARCHITECTURE.md est retirée : A01-02
  donne la convention (« §… of the spec », ou « spec §… » quand la place
  manque).

- ✅ **D3. Des identifiants de règles pointent vers une section.** Dans
  le tableau des composants de la card (§5), cinq groupes pointent vers
  leur section : « CARD-CONF-1 to 3, 6, 7 », « CARD-LOOK-1, 2, 4 to 7 »,
  « CARD-LIST-2, 3 », « CARD-CONF-4, 5 » et « CARD-HAF-1 to 4, 9, 10 ».
  Le tableau des patches fait autrement : « CARD-DIAL-3, 4 » pointe vers
  CARD-DIAL-3.

  Question : un lien par règle, ou un lien vers la première règle du
  groupe ?

  Décision (2026-12-12) : un lien par règle, partout où une règle est
  citée, par exemple « CARD-CONF-1 to CARD-CONF-3, CARD-CONF-6,
  CARD-CONF-7 », chaque id avec son lien.

- ✅ **D4. Le style de la spec n'est pas appliqué** (S05-01, S05-02).
  - ARCHITECTURE.md : environ 60 parenthèses explicatives, 67
    points-virgules, des énumérations en ligne (ARCH-2, ARCH-3, ARCH-10,
    le Setup du §8…).
  - CARD_ARCHITECTURE.md : environ 15 parenthèses explicatives.

  Question : faire la même passe que B2 à B4 de la revue 4, par parties ?
  Elle viendrait après les points B et C, qui touchent les mêmes
  phrases.

  Décision (2026-12-12) : passe faite en une fois, après B et C, sans
  changer le sens. Les énumérations en ligne et les chaînes de
  points-virgules sont devenues des listes, les parenthèses explicatives
  des phrases. Il reste des parenthèses qui ne contiennent qu'un lien, un
  nom ou une unité (S05-01), et les points-virgules des cellules de
  tableaux. Seule réduction de contenu : CARD-ARCH-23 ne répète plus la
  liste des éléments copiés, il renvoie au tableau du §5 (S05-03).
