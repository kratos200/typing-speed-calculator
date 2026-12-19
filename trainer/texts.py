import random

PASSAGES = [
    "The old lighthouse keeper climbed the spiral stairs every evening, counting each step out loud so the silence would not feel so heavy.",
    "Good software is rarely written in one sitting. It grows through small changes, honest testing, and the patience to delete what does not work.",
    "A quiet morning in the city sounds different from a quiet morning in the country. One hums with distant traffic, the other with birds and wind.",
    "She packed three things for the trip: a notebook, a camera, and a map she had drawn herself from memory of a place she visited as a child.",
    "Typing quickly is less about moving your fingers fast and more about keeping them relaxed, trusting the home row, and never looking down.",
    "The market opened at dawn. Farmers stacked crates of mangoes, tomatoes, and peppers while the smell of fresh bread drifted from a nearby stall.",
    "Every great team has someone who asks the obvious question that everyone else was too proud to ask. Be that person more often than not.",
    "Rain hit the window in steady waves, and the cat watched each drop race down the glass as if it were the most important event of the day.",
    "When the power went out, the whole building gathered in the lobby with candles and flashlights, and for one night strangers became neighbors.",
    "Learning a new language feels impossible until the day you catch yourself thinking in it. After that, every word feels like a small victory.",
    "The bridge was built in just under two years, but the engineers spent almost five planning it, testing models, and arguing over every bolt.",
    "Practice does not make perfect. Practice makes permanent, so the habits you repeat today become the skills you rely on tomorrow.",
]

WORDS = """
the of and to in is you that it he was for on are as with his they at be this have from
or one had by word but not what all were we when your can said there use an each which she
do how their if will up other about out many then them these so some her would make like him
into time has look two more write go see number no way could people my than first water been
call who oil its now find long down day did get come made may part over new sound take only
little work know place year live me back give most very after thing our just name good sentence
man think say great where help through much before line right too mean old any same tell boy
follow came want show also around form three small set put end does another well large must big
even such because turn here why ask went men read need land different home us move try kind hand
picture again change off play spell air away animal house point page letter mother answer found
study still learn should america world high every near add food between own below country plant
last school father keep tree never start city earth eye light thought head under story saw left
few while along might close something seem next hard open example begin life always those both
paper together got group often run important until children side feet car mile night walk white
sea began grow took river four carry state once book hear stop without second later miss idea
enough eat face watch far indian really almost let above girl sometimes mountain cut young talk
soon list song being leave family quiz jazz zebra quick brown fox jumps lazy box queen exit
""".split()


def random_passage(rng=random):
    return rng.choice(PASSAGES)


def random_words(count=30, rng=random):
    return " ".join(rng.choice(WORDS) for _ in range(count))


def drill_text(weak_keys, count=30, rng=random):
    letters = [key for key in weak_keys if key.isalpha()]
    if not letters:
        return random_words(count, rng)
    scored = [(sum(word.count(letter) for letter in letters), word) for word in WORDS]
    pool = [word for score, word in scored if score > 0]
    weights = [score for score, _ in scored if score > 0]
    if not pool:
        return random_words(count, rng)
    return " ".join(rng.choices(pool, weights=weights, k=count))


def wrap_indices(text, max_chars):
    lines = []
    start = 0
    while start < len(text):
        end = min(start + max_chars, len(text))
        if end < len(text):
            space = text.rfind(" ", start, end + 1)
            if space > start:
                end = space + 1
        lines.append((start, end))
        start = end
    return lines
