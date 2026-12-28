"""Teaching card for the ACT English usage skill of rw_act.py. Same shape as the entries in teaching.py (title, body, key_points,
worked_example, screens[2-4])."""

TEACHING_ACT = {
    "usage_idioms": {
        "title": "Usage and Word Choice",
        "body": ("Some wrong answers are real words in the wrong place. The ACT asks about pairs that "
                 "are easily confused (affect and effect, than and then, fewer and less), about "
                 "comparisons, and about the word that says exactly what the writer means. Read for "
                 "the meaning first; then match the word to the job it has to do."),
        "key_points": [
            "Decide what the sentence needs, a noun or a verb, before you choose the word.",
            "Two things compared: -er or 'more'. Three or more: -est or 'most'.",
            "One negative in a sentence is enough.",
            "Cut a word that repeats an idea already stated ('reopen again').",
        ],
        "worked_example": ("'The frost did not ___ the harvest.' The sentence needs a verb, so 'affect' "
                           "(to influence), not the noun 'effect'."),
        "screens": [
            {"title": "Pairs that are easily confused",
             "body": ("'Affect' is usually the verb and 'effect' the noun. 'Than' compares; 'then' "
                      "tells when. 'Fewer' counts things; 'less' measures amounts. 'Lie' means to "
                      "recline (lie, lay, lain); 'lay' means to put something down (lay, laid, "
                      "laid) and always takes an object."),
             "key_points": ["The rain affected the game; it had an effect on the game.",
                            "Fewer cups, less water; a number of cups, an amount of water.",
                            "You lay a book on the table; the book lies there."]},
            {"title": "Who, that, and one 'not'",
             "body": ("Use 'who' for people and 'that' or 'which' for things: the engineer who "
                      "designed the bridge, the bridge that spans the gorge. 'Whose' shows "
                      "possession; 'who's' is short for 'who is' or 'who has'. One negative is "
                      "enough: 'could not find anything' or 'found nothing', never 'could not find "
                      "nothing'. 'Hardly' and 'scarcely' already mean 'almost not'."),
             "key_points": ["Try 'who is' in place of 'who's'; if it makes no sense, write 'whose'.",
                            "'Could hardly see', not 'couldn't hardly see'."]},
            {"title": "Two, or three or more",
             "body": ("Use -er or 'more' when exactly two things are compared and -est or 'most' for "
                      "three or more. Mark a comparison once: 'more shorter' and 'most tallest' are "
                      "always wrong. An adverb takes 'more' or 'most': she reads more quickly than "
                      "he does."),
             "key_points": ["Of the two routes, the coastal one is SHORTER.",
                            "Of the three routes, the coastal one is the SHORTEST."]},
            {"title": "The exact word, and only once",
             "body": ("Several choices may be close in meaning. Ask what each is said of: a color is "
                      "vivid, a rule is strict, a storm is severe. Then look for an idea said twice: "
                      "'reopen again', 'mutually agreed together' and 'final and last' each say one "
                      "thing two times."),
             "worked_example": "The museum will reopen (not 'reopen again') its east wing in May."},
        ],
    },
}
