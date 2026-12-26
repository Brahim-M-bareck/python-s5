"""Toutes les répliques des personnages de l'étage 2, et rien d'autre.

Ce fichier ne contient que des textes. `dialogue.py` choisit qui parle et quelle variante
est dite. On peut donc réécrire une réplique ici sans rien casser.

    1. répliques seules         `LINES`, et `PAIR_LINES` quand il ne reste que deux personnes
    2. gestes remarqués         `TELLS` et `TELL_REMARKS`
    3. échanges à deux voix     `EXCHANGES`

Quand une réplique vient du scénario approuvé, c'est la première variante de sa liste. La
graine de la partie choisit l'ordre des variantes : on n'entend pas les mêmes phrases d'une
partie à l'autre. Les mots entre accolades sont expliqués dans `grammar.py`.

Les phrases dites en déposant ou en annonçant ne disent jamais que le document est vrai : le
joueur peut être en train de bluffer, ou ne pas l'avoir lu.

`mood` choisit le portrait affiché : neutral, smile, angry, scared, wary, sad,
betrayal ou resigned.
"""

Variants = list[tuple[str, str]]  # (texte, humeur)

# ---------------------------------------------------------------- 1. répliques seules

# Nom de la réplique -> personnage -> variantes.
LINES: dict[str, dict[str, Variants]] = {
    # --- Souvenirs de l'étage 1, à l'ouverture. {nom} est la personne à qui l'on parle ---
    "left_behind": {  # celui qui tenait la porte parle à celui qui n'est pas revenu
        "victor": [("Tu as passé la porte sans te retourner, {nom}. J'ai bonne mémoire.", "wary")],
        "lena": [("J'étais encore dehors, {nom}. Tu le savais.", "wary")],
        "adrian": [("Tu m'as laissé tenir cette porte, {nom}. Je n'oublie pas.", "angry")],
        "emma": [("J'ai tenu la porte, {nom}. Tu n'as pas fait demi-tour.", "sad")],
    },
    "sorry_left": {  # l'inverse : celui qui n'est pas revenu parle le premier
        "victor": [("La porte, tout à l'heure… Un simple calcul, {nom}.", "smile")],
        "lena": [("Je ne suis pas revenue, {nom}. Je n'ai pas d'excuse.", "resigned")],
        "adrian": [("Tu es là, non ? Alors n'en parlons plus.", "angry")],
        "emma": [("Je ne suis pas revenue te chercher… Pardon, {nom}.", "sad")],
    },
    "lied_to": {  # celui qu'on a trompé parle au menteur démasqué
        "victor": [("Un faux code, {nom}. J'admire l'audace. Pas deux fois.", "smile")],
        "lena": [("Ton code était faux, {nom}. Ici, je vérifierai tout.", "wary")],
        "adrian": [("Tu m'as menti sur mon code, {nom}. Ne recommence pas.", "angry")],
        "emma": [("Pourquoi m'avoir menti, {nom} ? Je t'aurais fait confiance.", "sad")],
    },
    "sorry_lied": {
        "victor": [("Ce code, {nom}… Disons une erreur de lecture.", "smile")],
        "lena": [("Je t'ai menti sur ton code, {nom}. Je le regrette.", "resigned")],
        "adrian": [("Le code était faux. Voilà, c'est dit.", "resigned")],
        "emma": [("Pour le code… J'avais peur. Pardon, {nom}.", "sad")],
    },
    "empty_chair": {  # {nom} est la personne tombée, que celui qui parle n'a pas secourue
        "victor": [("Quelqu'un devait revenir. Personne ne l'a fait.", "resigned")],
        "lena": [("Je n'ai pas fait demi-tour. Je ne cesse d'y penser.", "sad")],
        "adrian": [("J'ai continué. N'importe qui l'aurait fait.", "angry")],
        "emma": [("{nom}… J'aurais dû revenir.", "sad")],
    },
    # --- Le dossier ---
    "keep_file": {
        "victor": [
            ("Je le garde. Par prudence, bien sûr.", "smile"),
            ("Il sera plus en sécurité avec moi.", "smile"),
            ("Je te le rendrai. Un jour, peut-être.", "smile"),
        ],
        "lena": [
            ("Je le garde tant que je n'ai pas compris.", "wary"),
            ("Pas avant d'avoir vérifié deux ou trois choses.", "wary"),
        ],
        "adrian": [
            ("Il reste avec moi. Discussion terminée.", "angry"),
            ("Je le garde. Ne me demande pas pourquoi.", "angry"),
        ],
        "emma": [
            ("Je préfère le garder. Je suis désolée.", "sad"),
            ("Je ne peux pas te le rendre… Pas encore.", "sad"),
        ],
    },
    # Chaque phrase répond aussi à chaque question de `ask_seal`.
    "return_sealed": {
        "victor": [
            ("Scellé. Je tenais à ce que tu le remarques.", "smile"),
            ("Intact. La curiosité est un vilain défaut, après tout.", "smile"),
        ],
        "lena": [
            ("Je ne l'ai pas ouvert. Vérifie le sceau.", "neutral"),
            ("Regarde la cire : elle est intacte.", "neutral"),
            ("Fermé, comme je l'ai trouvé.", "neutral"),
        ],
        "adrian": [
            ("Le sceau est intact. Regarde-le, si tu ne me crois pas.", "neutral"),
            ("Personne ne l'a ouvert. Prends-le, on est quittes.", "neutral"),
            ("Fermé. Tes histoires ne me regardent pas.", "neutral"),
        ],
        "emma": [
            ("C'est à toi. Je n'ai rien lu.", "smile"),
            ("Il est encore fermé. Je n'ai pas regardé.", "smile"),
            ("Je ne l'ai pas ouvert. Je te le promets.", "smile"),
        ],
    },
    "return_opened": {
        "victor": [("Le sceau ? Il était déjà fragile.", "smile")],
        "lena": [("Je l'ai lu. Je préfère que tu le saches.", "resigned")],
        "adrian": [("Je l'ai ouvert. Voilà. Reprends-le.", "resigned")],
        "emma": [("Je l'ai ouvert… Pardon.", "sad")],
    },
    "shred_file": {
        "victor": [("Plus de papier, plus de problème.", "smile")],
        "lena": [("Détruire une preuve… Je n'aime pas ça.", "sad")],
        "adrian": [("Personne ne lira ça. Jamais.", "angry")],
        "emma": [("Voilà. C'est fini.", "smile")],
    },
    "ask_seal": {
        "lena": [
            ("Tu l'as lu ?", "wary"),
            ("Mon dossier. Tu l'as ouvert ?", "wary"),
            ("Le sceau. Tu y as touché ?", "wary"),
        ],
    },
    "trust_seal": {
        "lena": [
            ("… D'habitude, je vérifie.", "neutral"),
            ("… Bien. Pour cette fois, je te crois.", "neutral"),
            ("… Merci. Je ne m'y attendais pas.", "neutral"),
        ],
    },
    # --- Le bureau : remarques sans document ---
    "five_chairs": {  # la salle en dit assez : personne ne parle des documents
        "lena": [
            ("Cinq chaises autour de ce bureau. Je ne sais pas pourquoi ça me gêne.", "wary"),
            ("Cinq cercles de café sur le bois. J'ai compté deux fois.", "wary"),
        ],
        "emma": [("Il y a cinq chaises… Vous avez remarqué ?", "scared")],
        "adrian": [("Cinq chaises. À qui est la dernière ?", "angry")],
        "victor": [("Cinq cercles de café. Curieux, non ?", "wary")],
    },
    "silence": {  # le joueur attend depuis plusieurs tours : {nom}, c'est lui
        "victor": [("Tu ne dis rien, {nom}. C'est une stratégie, je suppose.", "smile")],
        "lena": [("Tu regardes sans rien toucher, {nom}. Qu'est-ce que tu attends ?", "wary")],
        "adrian": [("On cherche, nous. Et toi, {nom} ?", "angry")],
        "emma": [("{nom}… Tu es toujours avec nous ?", "scared")],
    },
    # --- Le bureau : annonces ---
    "claim_true": {
        "victor": [
            ("{Celui}-ci est authentique. Faites-moi confiance.", "smile"),
            ("Rien à redire sur {celui}-ci.", "smile"),
        ],
        "lena": [
            ("Je {le} tiens pour authentique.", "neutral"),
            ("{Celui}-ci me paraît solide.", "neutral"),
        ],
        "adrian": [
            ("{Celui}-là, c'est du vrai. On avance.", "neutral"),
            ("{Celui}-là est bon. Suivant.", "neutral"),
        ],
        "emma": [
            ("Je crois que {celui}-ci dit la vérité.", "neutral"),
            ("{Celui}-ci… oui. J'y crois.", "neutral"),
        ],
    },
    "claim_false": {
        "victor": [
            ("Un faux. Une copie maladroite, d'ailleurs.", "smile"),
            ("{Celui}-ci est {faux}. N'y perdez pas votre temps.", "smile"),
            ("Oubliez {celui}-ci : c'est un faux.", "smile"),
        ],
        "lena": [
            ("Il y a une erreur dans {celui}-ci. Ne {le} signez pas.", "wary"),
            ("{Celui}-ci est {faux}. J'en réponds.", "wary"),
        ],
        "adrian": [("{Celui}-là est {faux}.", "angry"), ("Un faux. Écartez-{le}.", "angry")],
        "emma": [
            ("Quelque chose ne va pas dans {celui}-ci.", "scared"),
            ("Pas {celui}-ci… {Il} sonne faux.", "scared"),
        ],
    },
    "deny_register": {"adrian": [("Ce registre est faux.", "angry")]},
    # --- Le bureau : dépôts et retraits ---
    "deposit": {
        "victor": [
            ("Rien de personnel.", "smile"),
            ("Un secret de moins.", "neutral"),
            ("Ne me remerciez pas.", "smile"),
        ],
        "lena": [
            ("Je {le} dépose. Que chacun vérifie.", "neutral"),
            ("Au suivant.", "neutral"),
            ("Relisez-{le} avant de signer.", "neutral"),
        ],
        "adrian": [
            ("Je {le} pose. Quelqu'un signe ?", "neutral"),
            ("On perd du temps.", "angry"),
            ("Voilà. Qu'on en finisse.", "angry"),
        ],
        "emma": [
            ("Il faut bien que quelqu'un le fasse.", "sad"),
            ("Je {le} laisse ici. Prenez le temps de regarder.", "neutral"),
            ("Voilà… J'espère ne blesser personne.", "sad"),
        ],
    },
    "tempt": {  # déposer la lettre qui n'accuse personne : le piège le plus confortable
        "victor": [("Voilà qui ne fâchera personne.", "smile")],
        "lena": [("{Il} ne désigne personne. Je {le} pose quand même.", "wary")],
        "adrian": [("{Mention}. Affaire classée.", "neutral")],
        "emma": [("Au moins, {celui}-ci ne blesse personne.", "sad")],
    },
    "object": {  # réponse à la tentation, par Lena ou par quelqu'un qui la remplace
        "lena": [("{Lettre} n'accuse personne. C'est ce qui me gêne.", "wary")],
        "emma": [("Personne n'est accusé… Tu ne trouves pas ça étrange ?", "scared")],
        "victor": [("Je me méfie de ce qui ne dérange personne.", "wary")],
    },
    "withdraw": {
        "victor": [("Pas {celui}-là. Pas encore.", "wary")],
        "lena": [("Je {le} retire. Il faut revérifier.", "wary")],
        "adrian": [("Non. Je {le} reprends.", "angry")],
        "emma": [("Attendez… pas {celui}-là.", "scared")],
    },
    "confess": {
        "victor": [("V. M. Inutile de chercher. C'est mon plan.", "resigned")],
        "lena": [("L. V. C'est moi qui ai rédigé ce rapport.", "resigned")],
        "adrian": [("C'est mon nom. Signez.", "resigned")],
        "emma": [("C'est ma main, sur son épaule.", "sad")],
    },
    "sign_confession": {
        "victor": [
            ("Quel courage. Je signe.", "smile"),
            ("Je signe. C'était bien joué.", "smile"),
        ],
        "lena": [
            ("C'est noté. Et c'est vrai.", "neutral"),
            ("Je signe. Merci de l'avoir dit toi-même.", "neutral"),
        ],
        "adrian": [
            ("Je signe. On n'en parle plus.", "neutral"),
            ("Signé. Le plus dur est fait.", "neutral"),
        ],
        "emma": [
            ("Je signe. Pas contre toi. Avec toi.", "smile"),
            ("C'est signé. Tu peux respirer, maintenant.", "smile"),
        ],
    },
    # --- Le vote : une accusation fondée sur un fait public. {acte} : déposé ou signé ---
    "accuse_forger": {
        "victor": [("Ce faux, {nom}, c'est toi qui l'as {acte}. Les faits sont là.", "smile")],
        "lena": [("C'est toi qui as {acte} ce faux, {nom}. L'avais-tu lu ?", "wary")],
        "adrian": [("Tu as {acte} un faux, {nom}. Assume.", "angry")],
        "emma": [("Tu ne savais pas que c'était un faux… N'est-ce pas, {nom} ?", "sad")],
    },
    "accuse_left": {
        "victor": [("Quand il fallait revenir, {nom} n'est pas revenu{f}. Songez-y.", "wary")],
        "lena": [("{nom} a passé la porte sans moi. C'est un fait.", "wary")],
        "adrian": [("Tu m'as déjà laissé derrière, {nom}. Chacun son tour.", "angry")],
        "emma": [("Tu ne m'as pas attendue, {nom}. Je n'ai pas oublié.", "sad")],
    },
    "accuse_lie": {
        "victor": [("Le mensonge est une habitude, {nom}. Tu l'as montré en bas.", "wary")],
        "lena": [("Tu m'as déjà menti, {nom}. Pourquoi te croirais-je ce soir ?", "wary")],
        "adrian": [("Tu m'as menti en bas, {nom}. Ça se paie.", "angry")],
        "emma": [("J'aimerais te croire, {nom}. Mais tu m'as déjà menti.", "sad")],
    },
    "accuse_kept": {
        "victor": [("Tu as gardé mon dossier, {nom}. À quoi devait-il servir ?", "wary")],
        "lena": [("Mon dossier est encore dans ta poche, {nom}. Pourquoi ?", "wary")],
        "adrian": [("Tu as gardé mon dossier, {nom}. Je déteste le chantage.", "angry")],
        "emma": [("Tu as gardé mon dossier… Tu comptais t'en servir, {nom} ?", "sad")],
    },
    "no_culprit": {  # aucun fait à reprocher à personne
        "victor": [("Nous avons trop réfléchi. Voilà le prix.", "resigned")],
        "lena": [("Il nous manquait du temps, pas des preuves.", "resigned")],
        "adrian": [("On a trop parlé. Maintenant, il faut choisir.", "angry")],
        "emma": [("Je ne veux choisir personne…", "sad")],
    },
    "answer_forger": {
        "victor": [("On m'a trompé, comme vous tous.", "wary")],
        "lena": [("Une erreur m'a échappé. Je l'assume.", "resigned")],
        "adrian": [("C'est vrai. Je ne vais pas supplier.", "resigned")],
        "emma": [("Je croyais bien faire… Je vous le jure.", "scared")],
    },
    "answer": {
        "victor": [("Et c'est moi qu'on accuse. Quelle surprise.", "smile")],
        "lena": [("C'est exact. Cela ne fait pas de moi la coupable.", "wary")],
        "adrian": [("Et alors ? Votez.", "angry")],
        "emma": [("Je sais… Je ne me défendrai pas.", "sad")],
    },
    "keep_word": {  # {nom} est le joueur, à qui celui qui parle a donné sa parole
        "victor": [("Tu as ma parole, {nom}. Elle tient encore.", "smile")],
        "lena": [("Je t'ai donné ma parole, {nom}. Elle tient.", "neutral")],
        "adrian": [("J'ai donné ma parole, {nom}. Je la tiens.", "neutral")],
        "emma": [("J'ai promis de t'épargner, {nom}. Je tiendrai.", "smile")],
    },
    "last_words": {
        "victor": [
            ("Bien joué. Je n'aurais pas fait mieux.", "resigned"),
            ("Et demain, qui accuserez-vous ?", "smile"),
        ],
        "lena": [
            ("Relisez tout. Je vous en prie, relisez tout.", "scared"),
            ("Notez au moins l'heure exacte.", "resigned"),
        ],
        "adrian": [
            ("Ne restez pas là à me regarder. Avancez.", "resigned"),
            ("Je ne vous dois plus rien.", "resigned"),
        ],
        "emma": [
            ("Fermez les yeux. Ce sera plus facile.", "sad"),
            ("Ne vous disputez pas… Pas pour moi.", "sad"),
        ],
    },
    "after_fall": {  # {nom} est la personne qui vient de tomber
        "victor": [
            ("Continuons. Regarder en bas ne sert à rien.", "resigned"),
            ("Une chaise vide de plus.", "resigned"),
        ],
        "lena": [
            ("J'ai voté. Je ne dirai pas que c'était juste.", "sad"),
            ("La décision est prise. Elle ne me plaît pas.", "resigned"),
        ],
        "adrian": [("C'est fait. On avance.", "angry"), ("Ne regardez pas en bas.", "resigned")],
        "emma": [("{nom}… Pardon.", "sad"), ("Dites-moi que c'est un cauchemar.", "scared")],
    },
}

# À deux, personne ne signe et l'on ne s'adresse qu'à une seule personne. Une liste d'ici
# remplace toute la liste de `LINES`.
PAIR_LINES: dict[tuple[str, str], Variants] = {
    ("five_chairs", "emma"): [("Il y a cinq chaises… Tu as remarqué ?", "scared")],
    ("silence", "adrian"): [("Je cherche, moi. Et toi, {nom} ?", "angry")],
    ("silence", "emma"): [("{nom}… Tu es toujours avec moi ?", "scared")],
    ("claim_true", "victor"): [
        ("{Celui}-ci est authentique. Fais-moi confiance.", "smile"),
        ("Rien à redire sur {celui}-ci.", "smile"),
    ],
    ("claim_false", "victor"): [
        ("Un faux. Une copie maladroite, d'ailleurs.", "smile"),
        ("{Celui}-ci est {faux}. N'y perds pas ton temps.", "smile"),
        ("Oublie {celui}-ci : c'est un faux.", "smile"),
    ],
    ("claim_false", "lena"): [
        ("Il y a une erreur dans {celui}-ci. N'y touche pas.", "wary"),
        ("{Celui}-ci est {faux}. J'en réponds.", "wary"),
    ],
    ("claim_false", "adrian"): [
        ("{Celui}-là est {faux}.", "angry"),
        ("Un faux. Laisse-{le} de côté.", "angry"),
    ],
    ("deposit", "victor"): [
        ("Rien de personnel.", "smile"),
        ("Un secret de moins.", "neutral"),
        ("Ne me remercie pas.", "smile"),
    ],
    ("deposit", "adrian"): [
        ("Je {le} pose. Une objection ?", "neutral"),
        ("On perd du temps.", "angry"),
        ("Voilà. Qu'on en finisse.", "angry"),
    ],
    ("deposit", "lena"): [
        ("Je {le} dépose. Vérifie, si tu veux.", "neutral"),
        ("Au suivant.", "neutral"),
        ("Relis-{le} tant qu'il est temps.", "neutral"),
    ],
    ("deposit", "emma"): [
        ("Il faut bien que quelqu'un le fasse.", "sad"),
        ("Je {le} laisse ici. Prends le temps de regarder.", "neutral"),
        ("Voilà… J'espère ne blesser personne.", "sad"),
    ],
    ("withdraw", "emma"): [("Attends… pas {celui}-là.", "scared")],
    ("confess", "adrian"): [("C'est mon nom. Voilà.", "resigned")],
}

# ---------------------------------------------------------------- 2. gestes remarqués

# Petit geste involontaire de celui qui ment en connaissance de cause. Il est toujours le
# même : c'est ce qui permet au joueur attentif de l'apprendre.
TELLS = {
    "victor": "ajuste sa manche.",
    "lena": "tapote deux fois son stylo.",
    "adrian": "tourne le dos à la porte.",
    "emma": "serre son pendentif.",
}

# Celui qui fait le geste -> celui qui le remarque -> sa phrase. Elle parle du geste, jamais
# du document : elle n'apprend rien de plus que le geste lui-même.
TELL_REMARKS: dict[str, dict[str, tuple[str, str]]] = {
    "victor": {
        "lena": ("Ta manche était déjà droite, Victor.", "wary"),
        "emma": ("Tu touches encore ta manche, Victor… Tout va bien ?", "wary"),
        "adrian": ("Laisse cette manche tranquille et regarde-moi.", "angry"),
    },
    "lena": {
        "victor": ("Deux petits coups de stylo. Un souci, Lena ?", "smile"),
        "emma": ("Ton stylo, Lena… Tu es inquiète ?", "wary"),
        "adrian": ("Pose ce stylo, Lena.", "angry"),
    },
    "adrian": {  # la réplique d'Emma vient du scénario : elle est toujours dite la première
        "emma": ("Tu tournes le dos à la porte, Adrian.", "wary"),
        "lena": ("La porte, Adrian. Tu viens de lui tourner le dos.", "wary"),
        "victor": ("Curieux. Tu ne regardes plus la porte, Adrian.", "smile"),
    },
    "emma": {
        "victor": ("Ce pendentif doit t'être précieux, Emma. Tu le serres si fort.", "smile"),
        "lena": ("Ta main est sur ton pendentif, Emma. Pourquoi maintenant ?", "wary"),
        "adrian": ("Lâche ce pendentif, Emma. Qu'est-ce qui se passe ?", "angry"),
    },
}

# ---------------------------------------------------------------- 3. échanges à deux voix

# Un échange est une suite de rôles. Chaque rôle est tenu par la première personne de sa
# liste qui est présente et n'a pas encore parlé dans cet échange. Ainsi, un absent est
# remplacé par quelqu'un qui le dit à sa manière.
Role = list[tuple[str, str, str]]  # (personnage, texte, humeur)
Script = list[Role]

# Nom de l'échange -> variantes. La première est celle du scénario.
EXCHANGES: dict[str, list[Script]] = {
    "opening": [
        [
            [
                ("lena", "Quelqu'un était ici il y a quelques minutes.", "wary"),
                ("emma", "Cette tasse est chaude. Quelqu'un vient de partir.", "scared"),
                ("adrian", "Il y a encore de la vapeur. On nous attendait.", "angry"),
            ],
            [
                ("adrian", "Alors il nous observe.", "angry"),
                ("victor", "Et on nous écoute, sans doute.", "wary"),
            ],
            [("emma", "Une tasse est encore chaude.", "scared")],
        ],
        [
            [
                ("lena", "Aucune poussière. Quelqu'un entretient cette salle.", "wary"),
                ("emma", "Ça sent le café… Quelqu'un vit ici ?", "scared"),
                ("adrian", "Pas un grain de poussière. Quelqu'un vient ici.", "angry"),
            ],
            [
                ("adrian", "Alors qu'il se montre.", "angry"),
                ("victor", "Un hôte discret. J'apprécie.", "smile"),
                ("emma", "J'aimerais savoir qui…", "scared"),
            ],
        ],
        [
            [
                ("adrian", "Les lampes s'allument devant nous. On nous guide.", "angry"),
                ("lena", "Les lampes suivent nos pas. Quelqu'un les commande.", "wary"),
                ("victor", "Toutes ces lampes, rien que pour nous. Quel accueil.", "smile"),
            ],
            [
                ("emma", "Ou bien on nous surveille…", "scared"),
                ("victor", "Dans ce cas, soyons présentables.", "smile"),
                ("lena", "Reste à savoir qui.", "wary"),
            ],
        ],
    ],
    "last_place": [
        [
            [
                ("victor", "Quatre vérités, trois places. Qui veut rester dans l'ombre ?", "smile"),
                ("lena", "Il reste une seule place. Lequel de nous se cache encore ?", "wary"),
                ("adrian", "Plus qu'une place. Qui n'a toujours rien dit ?", "angry"),
            ],
            [
                ("emma", "Celui qui répondra le premier.", "wary"),
                ("adrian", "Celui qui pose la question.", "angry"),
                ("lena", "Celui qui a le plus à perdre.", "wary"),
            ],
        ],
        [
            [
                ("adrian", "Une place. Après, c'est fini. Qui se décide ?", "angry"),
                ("emma", "Il ne reste qu'une place… Quelqu'un veut parler ?", "scared"),
                ("victor", "Une dernière place. Des volontaires ?", "smile"),
            ],
            [
                ("lena", "Celui qui se tait a déjà répondu.", "wary"),
                ("victor", "Je cède volontiers mon tour.", "smile"),
                ("emma", "Personne ne répond… C'est déjà une réponse.", "sad"),
            ],
        ],
    ],
    "reveal": [
        [
            [
                ("lena", "On ne se connaissait pas.", "scared"),
                ("emma", "Nous étions des inconnus… non ?", "scared"),
                ("adrian", "On ne s'était jamais croisés.", "angry"),
            ],
            [
                ("victor", "C'est ce qu'on nous a dit.", "resigned"),
                ("adrian", "Alors on nous a menti.", "angry"),
                ("emma", "Alors pourquoi ma main est-elle sur son épaule ?", "sad"),
            ],
        ],
        [
            [
                ("emma", "Cette main, sur son épaule… C'est la mienne.", "scared"),
                ("adrian", "Je n'ai jamais posé pour cette photo.", "angry"),
                ("victor", "Je n'ai aucun souvenir de cette photo. Aucun.", "scared"),
            ],
            [
                ("lena", "La photo est authentique. C'est ce qui me fait peur.", "scared"),
                ("victor", "Et pourtant, nous y sommes.", "resigned"),
                ("adrian", "Elle ment. Il faut qu'elle mente.", "angry"),
            ],
        ],
        [
            [
                ("adrian", "Qui est le cinquième ?", "angry"),
                ("emma", "Il manque quelqu'un. Qui ?", "scared"),
                ("lena", "Il y avait une cinquième personne. Qui ?", "scared"),
            ],
            [
                ("victor", "Quelqu'un qu'on nous a fait oublier.", "resigned"),
                ("lena", "Quelqu'un dont on a voulu effacer le visage.", "wary"),
                ("emma", "Quelqu'un que je connaissais. Je le sens.", "sad"),
            ],
        ],
    ],
}
