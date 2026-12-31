"""Public-domain nursery rhymes with their traditional tunes.

Each line is a string of notes: ``text|phonemes|pitch|beats``.
- text: the syllable as shown on screen; a trailing "-" joins it to the next syllable of the same word
  (shown without the hyphen and sung as one word). Spelled-out letters like "E-I-E-I-O" keep their hyphens.
- phonemes: what the singer sings (Kokoro IPA; ˈ marks the stressed syllable).
- pitch: note name like C4, or R for a rest.
- beats: length in quarter-note beats.
``brk`` is how many syllables go on the first lyric row.
"""

STYLE = (
    "Cute 3D cartoon illustration for a toddlers' nursery rhyme video, soft pastel colours, warm gentle light, "
    "rounded friendly shapes, big expressive eyes, polished children's animation film still, simple uncluttered "
    "background, vertical portrait composition with the main subject in the upper two thirds and plain ground or "
    "grass in the bottom quarter, no text, no letters, no words, no watermark"
)


def L(scene, brk, notes):
    return {"scene": scene, "brk": brk, "notes": notes}


TWINKLE_A = "Twin-|twˈɪŋ|C4|1 kle,|kəl|C4|1 twin-|twˈɪŋ|G4|1 kle,|kəl|G4|1 lit-|lˈɪ|A4|1 tle|ɾəl|A4|1 star,|stˈɑːɹ|G4|2"
TWINKLE_B = "How|hˈaʊ|F4|1 I|ˈaɪ|F4|1 won-|wˈʌn|E4|1 der|dɚ|E4|1 what|wˈʌt|D4|1 you|jˈuː|D4|1 are!|ˈɑːɹ|C4|2"

RHYMES = [
    {
        "id": "twinkle",
        "title": "Twinkle Twinkle Little Star",
        "key": "C",
        "bpm": 120,
        "window": 2,
        "cast": "a smiling golden star with a cute happy face and a little girl in blue pyjamas with stars on them",
        "scenes": {
            "sky": "a big smiling golden star with a cute happy face glowing in a purple night sky full of twinkling stars above soft rolling hills",
            "child": "a little girl in blue star pyjamas sitting on a grassy hill at night looking up in wonder at a smiling golden star",
            "world": "a smiling golden star high above a tiny round planet Earth with fluffy clouds, dreamy night sky",
            "diamond": "a sparkling blue diamond shining like a star in the night sky with rainbow light rays",
            "window": "a cosy cottage at night with a warm lit window where a little girl in blue pyjamas waves at a smiling golden star",
        },
        "lines": [
            L("sky", 4, TWINKLE_A),
            L("child", 4, TWINKLE_B),
            L("world", 4, "Up|ˈʌp|G4|1 a-|ə|G4|1 bove|bˈʌv|F4|1 the|ðə|F4|1 world|wˈɜːld|E4|1 so|sˈoʊ|E4|1 high,|hˈaɪ|D4|2"),
            L("diamond", 4, "Like|lˈaɪk|G4|1 a|ə|G4|1 dia-|dˈaɪ|F4|1 mond|mənd|F4|1 in|ˈɪn|E4|1 the|ðə|E4|1 sky.|skˈaɪ|D4|2"),
            L("sky", 4, TWINKLE_A),
            L("window", 4, TWINKLE_B),
        ],
    },
    {
        "id": "baa-baa",
        "title": "Baa Baa Black Sheep",
        "key": "C",
        "bpm": 118,
        "window": 2,
        "cast": "a fluffy black sheep with a sweet smile",
        "scenes": {
            "sheep": "a fluffy black sheep with a sweet smile standing in a sunny green meadow with daisies",
            "bags": "a fluffy black sheep with a sweet smile proudly showing three big sacks of soft wool by a red barn",
            "master": "a friendly farmer with a straw hat and a kind lady in an apron each holding a sack of wool at a farm gate",
            "lane": "a little boy in a red jumper happily carrying a sack of wool down a winding country lane past cottages",
        },
        "lines": [
            L(
                "sheep",
                4,
                "Baa,|bˈɑː|C4|1 baa,|bˈɑː|C4|1 black|blˈæk|G4|1 sheep,|ʃˈiːp|G4|1 have|hˈæv|A4|0.5 you|jˈuː|A4|0.5 an-|ˈɛ|A4|0.5 y|ni|A4|0.5 wool?|wˈʊl|G4|2",
            ),
            L(
                "bags",
                4,
                "Yes|jˈɛs|F4|1 sir,|sˈɜːɹ|F4|1 yes|jˈɛs|E4|1 sir,|sˈɜːɹ|E4|1 three|θɹˈiː|D4|1 bags|bˈæɡz|D4|1 full!|fˈʊl|C4|2",
            ),
            L(
                "master",
                5,
                "One|wˈʌn|G4|1 for|fɔːɹ|G4|0.5 the|ðə|G4|0.5 mas-|mˈæs|F4|1 ter,|tɚ|F4|1 and|ænd|E4|0.5 one|wˈʌn|E4|0.5 for|fɔːɹ|E4|0.5 the|ðə|E4|0.5 dame,|dˈeɪm|D4|2",
            ),
            L(
                "lane",
                7,
                "and|ænd|G4|0.5 one|wˈʌn|G4|0.5 for|fɔːɹ|G4|0.5 the|ðə|G4|0.5 lit-|lˈɪ|F4|0.5 tle|ɾəl|F4|0.5 boy|bˈɔɪ|F4|1 who|hˈuː|E4|0.5 lives|lˈɪvz|E4|0.5 down|dˈaʊn|E4|0.5 the|ðə|E4|0.5 lane.|lˈeɪn|D4|2",
            ),
            L(
                "sheep",
                4,
                "Baa,|bˈɑː|C4|1 baa,|bˈɑː|C4|1 black|blˈæk|G4|1 sheep,|ʃˈiːp|G4|1 have|hˈæv|A4|0.5 you|jˈuː|A4|0.5 an-|ˈɛ|A4|0.5 y|ni|A4|0.5 wool?|wˈʊl|G4|2",
            ),
            L(
                "bags",
                4,
                "Yes|jˈɛs|F4|1 sir,|sˈɜːɹ|F4|1 yes|jˈɛs|E4|1 sir,|sˈɜːɹ|E4|1 three|θɹˈiː|D4|1 bags|bˈæɡz|D4|1 full!|fˈʊl|C4|2",
            ),
        ],
    },
    {
        "id": "mary-lamb",
        "title": "Mary Had a Little Lamb",
        "key": "C",
        "bpm": 126,
        "window": 2,
        "cast": "a little girl named Mary with brown pigtails and a yellow dress, and a tiny fluffy white lamb",
        "scenes": {
            "meadow": "a little girl with brown pigtails and a yellow dress hugging a tiny fluffy white lamb in a flowery meadow",
            "snow": "a tiny fluffy lamb with snow-white fleece sparkling in the sunshine next to a little girl with brown pigtails",
            "path": "a little girl with brown pigtails and a yellow dress skipping along a village path followed by a tiny fluffy white lamb",
            "school": "a tiny fluffy white lamb happily following a little girl with brown pigtails to a small red schoolhouse",
        },
        "lines": [
            L("meadow", 4, "Ma-|mˈɛ|E4|1 ry|ɹi|D4|1 had|hˈæd|C4|1 a|ɐ|D4|1 lit-|lˈɪ|E4|1 tle|ɾəl|E4|1 lamb,|lˈæm|E4|2"),
            L("meadow", 3, "lit-|lˈɪ|D4|1 tle|ɾəl|D4|1 lamb,|lˈæm|D4|2 lit-|lˈɪ|E4|1 tle|ɾəl|G4|1 lamb,|lˈæm|G4|2"),
            L(
                "snow",
                4,
                "Ma-|mˈɛ|E4|1 ry|ɹi|D4|1 had|hˈæd|C4|1 a|ɐ|D4|1 lit-|lˈɪ|E4|1 tle|ɾəl|E4|1 lamb,|lˈæm|E4|1 its|ɪts|E4|1",
            ),
            L("snow", 3, "fleece|flˈiːs|D4|1 was|wʌz|D4|1 white|wˈaɪt|E4|1 as|æz|D4|1 snow.|snˈoʊ|C4|4"),
            L("path", 4, "Ev-|ˈɛv|E4|1 ery-|ɹi|D4|1 where|wˈɛɹ|C4|1 that|ðæt|D4|1 Ma-|mˈɛ|E4|1 ry|ɹi|E4|1 went,|wˈɛnt|E4|2"),
            L("path", 3, "Ma-|mˈɛ|D4|1 ry|ɹi|D4|1 went,|wˈɛnt|D4|2 Ma-|mˈɛ|E4|1 ry|ɹi|G4|1 went,|wˈɛnt|G4|2"),
            L(
                "school",
                4,
                "ev-|ˈɛv|E4|1 ery-|ɹi|D4|1 where|wˈɛɹ|C4|1 that|ðæt|D4|1 Ma-|mˈɛ|E4|1 ry|ɹi|E4|1 went,|wˈɛnt|E4|1 the|ðə|E4|1",
            ),
            L("school", 3, "lamb|lˈæm|D4|1 was|wʌz|D4|1 sure|ʃˈʊɹ|E4|1 to|tə|D4|1 go.|ɡˈoʊ|C4|4"),
        ],
    },
    {
        "id": "row-boat",
        "title": "Row Row Row Your Boat",
        "key": "C",
        "bpm": 116,
        "window": 1.5,
        "cast": "a cheerful little boy and a little bear rowing a small wooden boat",
        "scenes": {
            "boat": "a cheerful little boy and a cuddly teddy bear rowing a small wooden boat on a calm blue river with green banks",
            "stream": "a small wooden boat floating gently down a sparkling stream between willow trees, ducks swimming beside it",
            "merry": "a happy little boy and a cuddly teddy bear laughing in a small wooden boat, butterflies and flowers all around",
            "dream": "a small wooden boat drifting on a river at sunset under a pink and lilac dreamy sky with soft clouds",
        },
        "lines": [
            L("boat", 3, "Row,|ɹˈoʊ|C4|1.5 row,|ɹˈoʊ|C4|1.5 row|ɹˈoʊ|C4|1 your|jʊɹ|D4|0.5 boat|bˈoʊt|E4|1.5"),
            L("stream", 3, "gent-|dʒˈɛnt|E4|1 ly|li|D4|0.5 down|dˈaʊn|E4|1 the|ðə|F4|0.5 stream.|stɹˈiːm|G4|3"),
            L(
                "merry",
                6,
                "Mer-|mˈɛ|C5|0.5 ri-|ɹə|C5|0.5 ly,|li|C5|0.5 mer-|mˈɛ|G4|0.5 ri-|ɹə|G4|0.5 ly,|li|G4|0.5 mer-|mˈɛ|E4|0.5 ri-|ɹə|E4|0.5 ly,|li|E4|0.5 mer-|mˈɛ|C4|0.5 ri-|ɹə|C4|0.5 ly,|li|C4|0.5",
            ),
            L("dream", 3, "life|lˈaɪf|G4|1 is|ɪz|F4|0.5 but|bʌt|E4|1 a|ɐ|D4|0.5 dream.|dɹˈiːm|C4|3"),
            L("boat", 3, "Row,|ɹˈoʊ|C4|1.5 row,|ɹˈoʊ|C4|1.5 row|ɹˈoʊ|C4|1 your|jʊɹ|D4|0.5 boat|bˈoʊt|E4|1.5"),
            L("stream", 3, "gent-|dʒˈɛnt|E4|1 ly|li|D4|0.5 down|dˈaʊn|E4|1 the|ðə|F4|0.5 stream.|stɹˈiːm|G4|3"),
            L(
                "merry",
                6,
                "Mer-|mˈɛ|C5|0.5 ri-|ɹə|C5|0.5 ly,|li|C5|0.5 mer-|mˈɛ|G4|0.5 ri-|ɹə|G4|0.5 ly,|li|G4|0.5 mer-|mˈɛ|E4|0.5 ri-|ɹə|E4|0.5 ly,|li|E4|0.5 mer-|mˈɛ|C4|0.5 ri-|ɹə|C4|0.5 ly,|li|C4|0.5",
            ),
            L("dream", 3, "life|lˈaɪf|G4|1 is|ɪz|F4|0.5 but|bʌt|E4|1 a|ɐ|D4|0.5 dream.|dɹˈiːm|C4|3"),
        ],
    },
    {
        "id": "hot-cross-buns",
        "title": "Hot Cross Buns",
        "key": "C",
        "bpm": 118,
        "window": 2,
        "cast": "a smiling baker with a tall white hat and a tray of round hot cross buns",
        "scenes": {
            "buns": "a tray of warm round hot cross buns with smiling faces on a cosy bakery counter, steam rising",
            "baker": "a smiling round baker with a tall white chef hat holding out a tray of hot cross buns in a cheerful little bakery",
            "children": "a little girl and a little boy happily sharing hot cross buns at a sunny kitchen table",
        },
        "lines": [
            L("buns", 3, "Hot|hˈɑːt|E4|1 cross|kɹˈɔːs|D4|1 buns!|bˈʌnz|C4|2 Hot|hˈɑːt|E4|1 cross|kɹˈɔːs|D4|1 buns!|bˈʌnz|C4|2"),
            L(
                "baker",
                8,
                "One|wˈʌn|C4|0.5 a|ɐ|C4|0.5 pen-|pˈɛ|C4|0.5 ny,|ni|C4|0.5 two|tˈuː|D4|0.5 a|ɐ|D4|0.5 pen-|pˈɛ|D4|0.5 ny,|ni|D4|0.5 hot|hˈɑːt|E4|1 cross|kɹˈɔːs|D4|1 buns!|bˈʌnz|C4|2",
            ),
            L(
                "children",
                6,
                "If|ˈɪf|C4|0.5 you|juː|C4|0.5 have|hæv|C4|0.5 no|nˈoʊ|C4|0.5 daugh-|dˈɔː|D4|0.5 ters,|ɾɚz|D4|0.5 give|ɡˈɪv|D4|0.5 them|ðəm|D4|0.5 to|tˈuː|E4|1 your|jʊɹ|D4|1 sons!|sˈʌnz|C4|2",
            ),
            L(
                "baker",
                8,
                "One|wˈʌn|C4|0.5 a|ɐ|C4|0.5 pen-|pˈɛ|C4|0.5 ny,|ni|C4|0.5 two|tˈuː|D4|0.5 a|ɐ|D4|0.5 pen-|pˈɛ|D4|0.5 ny,|ni|D4|0.5 hot|hˈɑːt|E4|1 cross|kɹˈɔːs|D4|1 buns!|bˈʌnz|C4|2",
            ),
        ],
    },
    {
        "id": "london-bridge",
        "title": "London Bridge Is Falling Down",
        "key": "C",
        "bpm": 126,
        "window": 2,
        "cast": "a cartoon stone bridge over a river and two smiling children",
        "scenes": {
            "bridge": "a cute old stone bridge with towers over a sparkling river in a storybook city, a few bricks wobbling",
            "falling": "a playful cartoon bridge with bricks gently tumbling into the river while smiling ducks watch",
            "lady": "a kind smiling lady in a pretty pink dress and hat waving from the riverbank by a storybook bridge",
            "build": "two smiling children in hard hats happily building a strong bridge with shiny iron bars and bricks",
        },
        "lines": [
            L(
                "bridge",
                4,
                "Lon-|lˈʌn|G4|1.5 don|dən|A4|0.5 Bridge|bɹˈɪdʒ|G4|1 is|ɪz|F4|1 fall-|fˈɔː|E4|1 ing|lɪŋ|F4|1 down,|dˈaʊn|G4|2",
            ),
            L("falling", 3, "fall-|fˈɔː|D4|1 ing|lɪŋ|E4|1 down,|dˈaʊn|F4|2 fall-|fˈɔː|E4|1 ing|lɪŋ|F4|1 down,|dˈaʊn|G4|2"),
            L(
                "bridge",
                4,
                "Lon-|lˈʌn|G4|1.5 don|dən|A4|0.5 Bridge|bɹˈɪdʒ|G4|1 is|ɪz|F4|1 fall-|fˈɔː|E4|1 ing|lɪŋ|F4|1 down,|dˈaʊn|G4|2",
            ),
            L("lady", 2, "my|mˈaɪ|D4|2 fair|fˈɛɹ|G4|2 la-|lˈeɪ|E4|2 dy!|di|C4|2"),
            L("build", 4, "Build|bˈɪld|G4|1.5 it|ɪt|A4|0.5 up|ˈʌp|G4|1 with|wɪð|F4|1 i-|ˈaɪ|E4|1 ron|ɚn|F4|1 bars,|bˈɑːɹz|G4|2"),
            L("build", 3, "i-|ˈaɪ|D4|1 ron|ɚn|E4|1 bars,|bˈɑːɹz|F4|2 i-|ˈaɪ|E4|1 ron|ɚn|F4|1 bars,|bˈɑːɹz|G4|2"),
            L("build", 4, "Build|bˈɪld|G4|1.5 it|ɪt|A4|0.5 up|ˈʌp|G4|1 with|wɪð|F4|1 i-|ˈaɪ|E4|1 ron|ɚn|F4|1 bars,|bˈɑːɹz|G4|2"),
            L("lady", 2, "my|mˈaɪ|D4|2 fair|fˈɛɹ|G4|2 la-|lˈeɪ|E4|2 dy!|di|C4|2"),
        ],
    },
]

# Old MacDonald, one video per animal.
ANIMALS = [
    ("cow", "kˈaʊ", "moo", "mˈuː", "a happy brown and white cow"),
    ("pig", "pˈɪɡ", "oink", "ˈɔɪŋk", "a happy little pink pig"),
    ("duck", "dˈʌk", "quack", "kwˈæk", "a happy yellow duck"),
    ("sheep", "ʃˈiːp", "baa", "bˈɑː", "a happy fluffy white sheep"),
    ("horse", "hˈɔːɹs", "neigh", "nˈeɪ", "a happy brown pony"),
]
FARM = "Old|ˈoʊld|G4|1 Mac-|mək|G4|1 Don-|dˈɑː|G4|1 ald|nəld|D4|1 had|hˈæd|E4|1 a|ɐ|E4|1 farm,|fˈɑːɹm|D4|2"
EIEIO = "E-|ˈiː|B4|1 I-|ˈaɪ|B4|1 E-|ˈiː|A4|1 I-|ˈaɪ|A4|1 O!|ˈoʊ|G4|3"
for name, ipa, snd, sipa, desc in ANIMALS:
    art, aph = ("an", "ən") if snd[0] in "aeiou" else ("a", "ɐ")
    RHYMES.append(
        {
            "id": f"old-macdonald-{name}",
            "title": f"Old MacDonald Had a Farm ({name.capitalize()})",
            "key": "G",
            "bpm": 128,
            "window": 2,
            "cast": f"a jolly old farmer with a white beard, blue overalls and a straw hat, and {desc}",
            "scenes": {
                "farm": "a jolly old farmer with a white beard, blue overalls and a straw hat waving in front of a red barn on a sunny farm",
                "animal": f"{desc} standing in front of a red barn on a sunny farm, a jolly old farmer in blue overalls beside it",
                "sound": f"{desc} singing joyfully with musical notes floating in the air on a sunny farmyard",
            },
            "lines": [
                L("farm", 4, FARM),
                L("farm", 5, EIEIO),
                L(
                    "animal",
                    4,
                    f"And|ænd|D4|1 on|ˈɑːn|G4|1 that|ðæt|G4|1 farm|fˈɑːɹm|G4|1 he|hi|D4|1 had|hˈæd|E4|1 a|ɐ|E4|1 {name},|{ipa}|D4|2",
                ),
                L("animal", 5, EIEIO),
                L(
                    "sound",
                    5,
                    f"With|wɪð|D4|0.5 {art}|{aph}|D4|0.5 {snd}|{sipa}|G4|1 {snd}|{sipa}|G4|1 here,|hˈɪɹ|G4|1 and|ænd|D4|0.5 {art}|{aph}|D4|0.5 {snd}|{sipa}|G4|1 {snd}|{sipa}|G4|1 there,|ðˈɛɹ|G4|1",
                ),
                L(
                    "sound",
                    6,
                    f"here|hˈɪɹ|G4|0.5 {art}|{aph}|G4|0.5 {snd},|{sipa}|G4|1 there|ðˈɛɹ|G4|0.5 {art}|{aph}|G4|0.5 {snd},|{sipa}|G4|1 ev-|ˈɛv|G4|0.5 ery-|ɹi|G4|0.5 where|wˈɛɹ|G4|0.5 {art}|{aph}|G4|0.5 {snd}|{sipa}|G4|0.5 {snd}!|{sipa}|G4|2.5",
                ),
                L("farm", 4, FARM),
                L("farm", 5, EIEIO.replace("G4|3", "G4|4")),
            ],
        }
    )


# ------------------------------------------------------------------ newer rhymes, 3D only

RHYMES.append(
    {
        "id": "itsy-bitsy-spider",
        "title": "The Itsy Bitsy Spider",
        "key": "G",
        "bpm": 120,
        "window": 1.5,
        "cast": "a friendly little purple spider with big eyes, a garden water spout, rain clouds and a smiling sun",
        "scenes": {
            "spout": "a friendly little spider climbing up a shiny garden water spout on a cottage wall",
            "rain": "rain pouring from a grey cloud and washing the little spider out of the water spout",
            "sun": "a big smiling sun coming out and drying up the puddles in the garden",
        },
        "lines": [
            L("spout", 7, "The|ðə|D4|0.5 it-|ˈɪt|G4|1 sy|si|G4|0.5 bit-|bˈɪt|G4|1 sy|si|A4|0.5 spi-|spˈaɪ|B4|1.5 der|dɚ|B4|1 climbed|klˈaɪmd|B4|0.5 up|ˈʌp|A4|1 the|ðə|G4|0.5 wa-|wˈɔː|A4|1 ter|ɾɚ|B4|0.5 spout.|spˈaʊt|G4|3"),
            L("rain", 4, "Down|dˈaʊn|B4|1.5 came|kˈeɪm|B4|1 the|ðə|C5|0.5 rain|ɹˈeɪn|D5|2.5 and|ænd|D5|0.5 washed|wˈɑːʃt|C5|1 the|ðə|B4|0.5 spi-|spˈaɪ|C5|1 der|dɚ|D5|0.5 out!|ˈaʊt|B4|3"),
            L("sun", 4, "Out|ˈaʊt|G4|1.5 came|kˈeɪm|G4|1 the|ðə|A4|0.5 sun|sˈʌn|B4|2.5 and|ænd|B4|0.5 dried|dɹˈaɪd|A4|1 up|ˈʌp|G4|0.5 all|ˈɔːl|A4|1 the|ðə|B4|0.5 rain,|ɹˈeɪn|G4|2"),
            L("spout", 8, "And|ænd|D4|0.5 the|ðə|D4|0.5 it-|ˈɪt|G4|1 sy|si|G4|0.5 bit-|bˈɪt|G4|1 sy|si|A4|0.5 spi-|spˈaɪ|B4|1.5 der|dɚ|B4|1 climbed|klˈaɪmd|B4|0.5 up|ˈʌp|A4|1 the|ðə|G4|0.5 spout|spˈaʊt|A4|1 a-|ɐ|B4|0.5 gain!|ɡˈɛn|G4|3"),
        ],
    }
)


RHYMES.append(
    {
        "id": "are-you-sleeping",
        "title": "Are You Sleeping, Brother John",
        "key": "F",
        "bpm": 120,
        "window": 2,
        "cast": "a sleepy little boy in a night cap, his big sister, a cosy bedroom and a church bell tower outside the window",
        "scenes": {
            "bed": "a little boy in a striped night cap fast asleep in a cosy bed while his sister peeks in",
            "sister": "a cheerful little girl gently waking her sleepy brother in his bed",
            "bells": "a church bell tower outside a bedroom window, its golden bell swinging in the morning sun",
            "awake": "the little boy sitting up in bed, stretching and smiling as the morning sun shines in",
        },
        "lines": [
            L("bed", 4, "Are|ɑːɹ|F4|1 you|juː|G4|1 sleep-|slˈiː|A4|1 ing,|pɪŋ|F4|1 are|ɑːɹ|F4|1 you|juː|G4|1 sleep-|slˈiː|A4|1 ing,|pɪŋ|F4|1"),
            L("sister", 3, "Broth-|bɹˈʌ|A4|1 er|ðɚ|A#4|1 John,|dʒˈɑːn|C5|2 Broth-|bɹˈʌ|A4|1 er|ðɚ|A#4|1 John?|dʒˈɑːn|C5|2"),
            L("bells", 6, "Morn-|mˈɔːɹ|C5|0.5 ing|nɪŋ|D5|0.5 bells|bˈɛlz|C5|0.5 are|ɑːɹ|A#4|0.5 ring-|ɹˈɪŋ|A4|1 ing,|ɪŋ|F4|1 morn-|mˈɔːɹ|C5|0.5 ing|nɪŋ|D5|0.5 bells|bˈɛlz|C5|0.5 are|ɑːɹ|A#4|0.5 ring-|ɹˈɪŋ|A4|1 ing,|ɪŋ|F4|1"),
            L("bells", 3, "Ding,|dˈɪŋ|F4|1 dang,|dˈæŋ|C4|1 dong!|dˈɔːŋ|F4|2 Ding,|dˈɪŋ|F4|1 dang,|dˈæŋ|C4|1 dong!|dˈɔːŋ|F4|2"),
            L("sister", 4, "Are|ɑːɹ|F4|1 you|juː|G4|1 sleep-|slˈiː|A4|1 ing,|pɪŋ|F4|1 are|ɑːɹ|F4|1 you|juː|G4|1 sleep-|slˈiː|A4|1 ing,|pɪŋ|F4|1"),
            L("awake", 3, "Broth-|bɹˈʌ|A4|1 er|ðɚ|A#4|1 John,|dʒˈɑːn|C5|2 Broth-|bɹˈʌ|A4|1 er|ðɚ|A#4|1 John?|dʒˈɑːn|C5|2"),
            L("bells", 6, "Morn-|mˈɔːɹ|C5|0.5 ing|nɪŋ|D5|0.5 bells|bˈɛlz|C5|0.5 are|ɑːɹ|A#4|0.5 ring-|ɹˈɪŋ|A4|1 ing,|ɪŋ|F4|1 morn-|mˈɔːɹ|C5|0.5 ing|nɪŋ|D5|0.5 bells|bˈɛlz|C5|0.5 are|ɑːɹ|A#4|0.5 ring-|ɹˈɪŋ|A4|1 ing,|ɪŋ|F4|1"),
            L("awake", 3, "Ding,|dˈɪŋ|F4|1 dang,|dˈæŋ|C4|1 dong!|dˈɔːŋ|F4|2 Ding,|dˈɪŋ|F4|1 dang,|dˈæŋ|C4|1 dong!|dˈɔːŋ|F4|4"),
        ],
    }
)


RHYMES.append(
    {
        "id": "rain-rain-go-away",
        "title": "Rain Rain Go Away",
        "key": "C",
        "bpm": 116,
        "window": 2,
        "cast": "a little girl in a yellow raincoat with a red umbrella, two ducklings, rain clouds and a rainbow",
        "scenes": {
            "rain": "grey clouds and gentle rain over a little village garden",
            "girl": "a little girl in a yellow raincoat holding a red umbrella in the rain",
            "play": "a little girl splashing in a puddle with two happy ducklings",
            "sun": "the sun coming out with a bright rainbow over the garden",
        },
        "lines": [
            L("rain", 3, "Rain,|ɹˈeɪn|G4|1 rain,|ɹˈeɪn|E4|1 go|ɡˈoʊ|G4|0.5 a-|ɐ|G4|0.5 way,|wˈeɪ|E4|1"),
            L("girl", 3, "Come|kˈʌm|G4|0.5 a-|ɐ|G4|0.5 gain|ɡˈɛn|E4|0.5 an-|ɐn|A4|0.5 oth-|ˈʌ|G4|0.5 er|ðɚ|G4|0.5 day.|dˈeɪ|E4|1"),
            L("play", 4, "Lit-|lˈɪ|G4|0.5 tle|ɾəl|G4|0.5 chil-|tʃˈɪl|E4|0.5 dren|dɹən|A4|0.5 want|wˈɑːnt|G4|0.5 to|tə|G4|0.5 play,|plˈeɪ|E4|1"),
            L("rain", 3, "Rain,|ɹˈeɪn|G4|1 rain,|ɹˈeɪn|E4|1 go|ɡˈoʊ|G4|0.5 a-|ɐ|G4|0.5 way!|wˈeɪ|E4|1"),
            L("sun", 3, "Rain,|ɹˈeɪn|G4|1 rain,|ɹˈeɪn|E4|1 go|ɡˈoʊ|G4|0.5 a-|ɐ|G4|0.5 way,|wˈeɪ|E4|1"),
            L("girl", 3, "Come|kˈʌm|G4|0.5 a-|ɐ|G4|0.5 gain|ɡˈɛn|E4|0.5 an-|ɐn|A4|0.5 oth-|ˈʌ|G4|0.5 er|ðɚ|G4|0.5 day.|dˈeɪ|E4|1"),
            L("play", 4, "Lit-|lˈɪ|G4|0.5 tle|ɾəl|G4|0.5 chil-|tʃˈɪl|E4|0.5 dren|dɹən|A4|0.5 want|wˈɑːnt|G4|0.5 to|tə|G4|0.5 play,|plˈeɪ|E4|1"),
            L("sun", 3, "Rain,|ɹˈeɪn|G4|1 rain,|ɹˈeɪn|E4|3 go|ɡˈoʊ|G4|0.5 a-|ɐ|G4|0.5 way!|wˈeɪ|E4|3"),
        ],
    }
)


RHYMES.append(
    {
        "id": "abc-song",
        "title": "The ABC Song",
        "key": "C",
        "bpm": 120,
        "window": 2,
        "cast": "a little girl and her teddy bear with big colourful alphabet blocks that light up letter by letter",
        "scenes": {
            "row1": "big colourful alphabet blocks A to G on the grass",
            "row2": "alphabet blocks H to P lighting up one by one",
            "row3": "alphabet blocks Q to V bouncing as they are sung",
            "row4": "alphabet blocks W, X, Y and Z",
            "sing": "a little girl and her teddy bear singing in front of the whole alphabet",
        },
        "lines": [
            L("row1", 7, "A|ˈeɪ|C4|1 B|bˈiː|C4|1 C|sˈiː|G4|1 D|dˈiː|G4|1 E|ˈiː|A4|1 F|ˈɛf|A4|1 G,|dʒˈiː|G4|2"),
            L("row2", 9, "H|ˈeɪtʃ|F4|1 I|ˈaɪ|F4|1 J|dʒˈeɪ|E4|1 K|kˈeɪ|E4|1 L|ˈɛl|D4|0.5 M|ˈɛm|D4|0.5 N|ˈɛn|D4|0.5 O|ˈoʊ|D4|0.5 P,|pˈiː|C4|2"),
            L("row3", 3, "Q|kjˈuː|G4|1 R|ˈɑːɹ|G4|1 S,|ˈɛs|F4|2 T|tˈiː|E4|1 U|jˈuː|E4|1 V,|vˈiː|D4|2"),
            L("row4", 3, "dou-|dˈʌ|G4|0.5 ble|bəl|G4|0.5 U,|jˈuː|G4|1 X,|ˈɛks|F4|2 Y|wˈaɪ|E4|1 and|ænd|E4|1 Z.|zˈiː|D4|2"),
            L("sing", 4, "Now|nˈaʊ|C4|1 I|ˈaɪ|C4|1 know|nˈoʊ|G4|1 my|maɪ|G4|1 A|ˈeɪ|A4|1 B|bˈiː|A4|1 Cs,|sˈiːz|G4|2"),
            L("sing", 4, "Next|nˈɛkst|F4|1 time|tˈaɪm|F4|1 won't|wˈoʊnt|E4|1 you|juː|E4|1 sing|sˈɪŋ|D4|1 with|wɪð|D4|1 me?|mˈiː|C4|3"),
        ],
    }
)


# ------------------------------------------------------------------ learning songs: our own words on traditional tunes

RHYMES.append(
    {
        "id": "counting-ducks",
        "title": "Count to Ten with Ducks",
        "key": "C",
        "bpm": 120,
        "window": 2,
        "cast": "a little boy counting ten little yellow ducks by a pond, each with a big number",
        "scenes": {
            "one": "little yellow ducks popping up one by one in a line, a big number over each",
            "ten": "the last little ducks, eight, nine and ten, at the end of the line by the pond",
            "boy": "a little boy waving and counting with the ducks by a pond",
        },
        "lines": [
            L("one", 4, "One,|wˈʌn|E4|1 two,|tˈuː|D4|1 three,|θɹˈiː|C4|1 four,|fˈɔːɹ|D4|1 five,|fˈaɪv|E4|1 six,|sˈɪks|E4|1 sev-|sˈɛ|E4|1 en,|vən|E4|1"),
            L("ten", 3, "eight,|ˈeɪt|D4|1 nine,|nˈaɪn|D4|1 ten!|tˈɛn|D4|2"),
            L("boy", 3, "Count|kˈaʊnt|E4|1 a-|ɐ|G4|1 gain!|ɡˈɛn|G4|2"),
            L("one", 4, "One,|wˈʌn|E4|1 two,|tˈuː|D4|1 three,|θɹˈiː|C4|1 four,|fˈɔːɹ|D4|1 five,|fˈaɪv|E4|1 six,|sˈɪks|E4|1 sev-|sˈɛ|E4|1 en,|vən|E4|1"),
            L("ten", 3, "eight,|ˈeɪt|E4|1 nine,|nˈaɪn|D4|1 ten!|tˈɛn|D4|1 Yay,|jˈeɪ|E4|1 yay,|jˈeɪ|D4|1 yay!|jˈeɪ|C4|4"),
        ],
    }
)


RHYMES.append(
    {
        "id": "colours-song",
        "title": "The Colours Song",
        "key": "C",
        "bpm": 120,
        "window": 2,
        "cast": "a little girl letting go of nine balloons, one for each colour, each with its name",
        "scenes": {
            "warm": "red, yellow, green and blue balloons floating up one by one",
            "more": "purple and orange balloons joining them in the sky",
            "rainbow": "a little girl laughing under a rainbow of balloons",
            "last": "pink, white and brown balloons floating up last",
        },
        "lines": [
            L("warm", 4, "Red|ɹˈɛd|G4|1.5 and|ænd|A4|0.5 yel-|jˈɛ|G4|1 low,|loʊ|F4|1 green|ɡɹˈiːn|E4|1 and|ænd|F4|1 blue,|blˈuː|G4|2"),
            L("more", 3, "pur-|pˈɜː|D4|1 ple|pəl|E4|1 too,|tˈuː|F4|2 or-|ˈɔː|E4|1 ange|ɹɪndʒ|F4|1 too,|tˈuː|G4|2"),
            L("rainbow", 4, "Rain-|ɹˈeɪn|G4|1.5 bow|boʊ|A4|0.5 col-|kˈʌ|G4|1 ours,|lɚz|F4|1 look|lˈʊk|E4|1 at|æt|F4|1 you!|jˈuː|G4|2"),
            L("last", 2, "Pink,|pˈɪŋk|D4|2 white,|wˈaɪt|G4|2 and|ænd|E4|1 brown!|bɹˈaʊn|C4|3"),
            L("warm", 4, "Red|ɹˈɛd|G4|1.5 and|ænd|A4|0.5 yel-|jˈɛ|G4|1 low,|loʊ|F4|1 green|ɡɹˈiːn|E4|1 and|ænd|F4|1 blue,|blˈuː|G4|2"),
            L("more", 3, "pur-|pˈɜː|D4|1 ple|pəl|E4|1 too,|tˈuː|F4|2 or-|ˈɔː|E4|1 ange|ɹɪndʒ|F4|1 too,|tˈuː|G4|2"),
            L("rainbow", 4, "Rain-|ɹˈeɪn|G4|1.5 bow|boʊ|A4|0.5 col-|kˈʌ|G4|1 ours,|lɚz|F4|1 look|lˈʊk|E4|1 at|æt|F4|1 you!|jˈuː|G4|2"),
            L("last", 2, "Pink,|pˈɪŋk|D4|2 white,|wˈaɪt|G4|2 and|ænd|E4|1 brown!|bɹˈaʊn|C4|4"),
        ],
    }
)


RHYMES.append(
    {
        "id": "animal-sounds",
        "title": "Animal Sounds on the Farm",
        "key": "C",
        "bpm": 116,
        "window": 1.5,
        "cast": "a cow, a pig, a sheep, a duck, a horse and a bear singing their sounds in a sunny farmyard",
        "scenes": {
            "cow": "a friendly cow saying moo in a sunny farmyard",
            "pig": "a happy pink pig saying oink by the barn",
            "sheep": "a fluffy sheep saying baa on the grass",
            "duck": "a little duck saying quack by the water trough",
            "all": "all the farm animals singing their sounds one after another",
            "sing": "the whole farmyard of animals singing along together",
        },
        "lines": [
            L("cow", 3, "Cow|kˈaʊ|C4|1.5 says|sˈɛz|C4|1.5 moo,|mˈuː|C4|1 moo,|mˈuː|D4|0.5 moo!|mˈuː|E4|1.5"),
            L("pig", 3, "Pig|pˈɪɡ|E4|1 says|sˈɛz|D4|0.5 oink,|ˈɔɪŋk|E4|1 oink,|ˈɔɪŋk|F4|0.5 oink!|ˈɔɪŋk|G4|3"),
            L("all", 6, "baa|bˈɑː|C5|0.5 baa|bˈɑː|C5|0.5 baa|bˈɑː|C5|0.5 quack|kwˈæk|G4|0.5 quack|kwˈæk|G4|0.5 quack|kwˈæk|G4|0.5 neigh|nˈeɪ|E4|0.5 neigh|nˈeɪ|E4|0.5 neigh|nˈeɪ|E4|0.5 roar|ɹˈɔːɹ|C4|0.5 roar|ɹˈɔːɹ|C4|0.5 roar|ɹˈɔːɹ|C4|0.5"),
            L("sing", 3, "Farm|fˈɑːɹm|G4|1 friends|fɹˈɛndz|F4|0.5 sing|sˈɪŋ|E4|1 a-|ɐ|D4|0.5 long!|lˈɔːŋ|C4|3"),
            L("sheep", 3, "Sheep|ʃˈiːp|C4|1.5 says|sˈɛz|C4|1.5 baa,|bˈɑː|C4|1 baa,|bˈɑː|D4|0.5 baa!|bˈɑː|E4|1.5"),
            L("duck", 3, "Duck|dˈʌk|E4|1 says|sˈɛz|D4|0.5 quack,|kwˈæk|E4|1 quack,|kwˈæk|F4|0.5 quack!|kwˈæk|G4|3"),
            L("all", 6, "moo|mˈuː|C5|0.5 moo|mˈuː|C5|0.5 moo|mˈuː|C5|0.5 oink|ˈɔɪŋk|G4|0.5 oink|ˈɔɪŋk|G4|0.5 oink|ˈɔɪŋk|G4|0.5 neigh|nˈeɪ|E4|0.5 neigh|nˈeɪ|E4|0.5 neigh|nˈeɪ|E4|0.5 roar|ɹˈɔːɹ|C4|0.5 roar|ɹˈɔːɹ|C4|0.5 roar|ɹˈɔːɹ|C4|0.5"),
            L("sing", 3, "Farm|fˈɑːɹm|G4|1 friends|fɹˈɛndz|F4|0.5 sing|sˈɪŋ|E4|1 a-|ɐ|D4|0.5 long!|lˈɔːŋ|C4|4"),
        ],
    }
)


RHYMES.append(
    {
        "id": "shapes-song",
        "title": "The Shapes Song",
        "key": "C",
        "bpm": 120,
        "window": 2,
        "cast": "a little girl and five big floating shapes: a circle, a square, a triangle, a star and a heart",
        "scenes": {
            "shapes": "a big circle, square and triangle floating over the grass, with a star and a heart",
            "circle": "a big red circle rolling round and round",
            "square": "a blue square showing its four straight sides",
            "triangle": "a green triangle bouncing, its three sides lit up",
            "all": "all five shapes dancing around a little girl",
        },
        "lines": [
            L("shapes", 4, "Cir-|sˈɜː|C4|1 cle,|kəl|C4|1 square|skwˈɛɹ|G4|1 and|ænd|G4|1 tri-|tɹˈaɪ|A4|1 an-|æŋ|A4|1 gle,|ɡəl|G4|2"),
            L("shapes", 3, "stars|stˈɑːɹz|F4|1 and|ænd|F4|1 hearts,|hˈɑːɹts|E4|1 look|lˈʊk|E4|1 at|æt|D4|1 them|ðɛm|D4|1 all!|ˈɔːl|C4|2"),
            L("circle", 4, "Round|ɹˈaʊnd|G4|1 and|ænd|G4|1 round|ɹˈaʊnd|F4|1 the|ðə|F4|1 cir-|sˈɜː|E4|1 cle|kəl|E4|1 goes,|ɡˈoʊz|D4|2"),
            L("square", 4, "square|skwˈɛɹ|G4|1 has|hæz|G4|1 four|fˈɔːɹ|F4|1 sides,|sˈaɪdz|F4|1 nice|nˈaɪs|E4|1 and|ænd|E4|1 straight,|stɹˈeɪt|D4|2"),
            L("triangle", 4, "Tri-|tɹˈaɪ|C4|1 an-|æŋ|C4|1 gle|ɡəl|G4|1 has|hæz|G4|1 three|θɹˈiː|A4|1 sides,|sˈaɪdz|A4|1 see!|sˈiː|G4|2"),
            L("all", 4, "Shapes|ʃˈeɪps|F4|1 are|ɑːɹ|F4|1 fun|fˈʌn|E4|1 to|tə|E4|1 find|fˈaɪnd|D4|1 each|ˈiːtʃ|D4|1 day!|dˈeɪ|C4|3"),
        ],
    }
)


RHYMES.append(
    {
        "id": "this-old-man",
        "title": "This Old Man",
        "key": "C",
        "bpm": 120,
        "window": 2,
        "cast": "a jolly old man with a white beard and a hat, a little brown puppy with a bone, and a cottage",
        "scenes": {
            "man": "a jolly old man with a white beard holding up a big number",
            "knick": "the old man tapping knick-knack on his thumb, music notes popping out",
            "dog": "a little brown puppy wagging its tail as it gets a bone",
            "home": "the jolly old man rolling all the way home to his cottage",
        },
        "lines": [
            L("man", 3, "This|ðɪs|G4|1 old|ˈoʊld|E4|1 man,|mˈæn|G4|2 he|hi|G4|1 played|plˈeɪd|E4|1 one,|wˈʌn|G4|2"),
            L("knick", 4, "he|hi|A4|1 played|plˈeɪd|G4|1 knick-|nˈɪk|F4|1 knack|næk|E4|1 on|ɑːn|D4|1 my|maɪ|E4|1 thumb,|θˈʌm|F4|2"),
            L("dog", 7, "with|wɪð|E4|0.5 a|ɐ|F4|0.5 knick-|nˈɪk|G4|1 knack,|næk|C4|1 pad-|pˈæ|C4|0.5 dy|di|C4|0.5 whack,|wˈæk|C4|1 give|ɡˈɪv|C4|0.5 a|ɐ|D4|0.5 dog|dˈɑːɡ|E4|0.5 a|ɐ|F4|0.5 bone,|bˈoʊn|G4|1"),
            L("home", 3, "this|ðɪs|G4|1 old|ˈoʊld|D4|1 man|mˈæn|D4|1 came|kˈeɪm|F4|1 roll-|ɹˈoʊ|E4|1 ing|lɪŋ|D4|1 home.|hˈoʊm|C4|2"),
            L("man", 3, "This|ðɪs|G4|1 old|ˈoʊld|E4|1 man,|mˈæn|G4|2 he|hi|G4|1 played|plˈeɪd|E4|1 two,|tˈuː|G4|2"),
            L("knick", 4, "he|hi|A4|1 played|plˈeɪd|G4|1 knick-|nˈɪk|F4|1 knack|næk|E4|1 on|ɑːn|D4|1 my|maɪ|E4|1 shoe,|ʃˈuː|F4|2"),
            L("dog", 7, "with|wɪð|E4|0.5 a|ɐ|F4|0.5 knick-|nˈɪk|G4|1 knack,|næk|C4|1 pad-|pˈæ|C4|0.5 dy|di|C4|0.5 whack,|wˈæk|C4|1 give|ɡˈɪv|C4|0.5 a|ɐ|D4|0.5 dog|dˈɑːɡ|E4|0.5 a|ɐ|F4|0.5 bone,|bˈoʊn|G4|1"),
            L("home", 3, "this|ðɪs|G4|1 old|ˈoʊld|D4|1 man|mˈæn|D4|1 came|kˈeɪm|F4|1 roll-|ɹˈoʊ|E4|1 ing|lɪŋ|D4|1 home.|hˈoʊm|C4|4"),
        ],
    }
)


RHYMES.append(
    {
        "id": "farmer-in-the-dell",
        "title": "The Farmer in the Dell",
        "key": "F",
        "bpm": 124,
        "window": 1.5,
        "cast": "a jolly farmer, his wife and their little girl dancing in a ring in a green valley",
        "scenes": {
            "farmer": "a jolly farmer in a straw hat dancing in a green valley",
            "wife": "the farmer and his wife holding hands and dancing",
            "child": "the farmer, his wife and their little girl dancing together",
            "dance": "everyone dancing round in a ring, hi-ho the derry-o",
        },
        "lines": [
            L("farmer", 6, "The|ðə|C4|0.5 far-|fˈɑːɹ|F4|1 mer|mɚ|F4|0.5 in|ɪn|F4|1 the|ðə|F4|0.5 dell,|dˈɛl|F4|2.5"),
            L("farmer", 6, "the|ðə|G4|0.5 far-|fˈɑːɹ|A4|1 mer|mɚ|A4|0.5 in|ɪn|A4|1 the|ðə|A4|0.5 dell,|dˈɛl|A4|2.5"),
            L("dance", 3, "Hi-|hˈaɪ|C5|0.5 ho,|hˈoʊ|C5|1 the|ðə|D5|0.5 der-|dˈɛ|C5|1 ry-|ɹi|A4|0.5 o,|ˈoʊ|F4|2.5"),
            L("farmer", 6, "the|ðə|G4|0.5 far-|fˈɑːɹ|A4|1 mer|mɚ|A4|0.5 in|ɪn|G4|1 the|ðə|G4|0.5 dell,|dˈɛl|F4|3"),
            L("wife", 6, "The|ðə|C4|0.5 far-|fˈɑːɹ|F4|1 mer|mɚ|F4|0.5 takes|tˈeɪks|F4|1 a|ɐ|F4|0.5 wife,|wˈaɪf|F4|2.5"),
            L("wife", 6, "the|ðə|G4|0.5 far-|fˈɑːɹ|A4|1 mer|mɚ|A4|0.5 takes|tˈeɪks|A4|1 a|ɐ|A4|0.5 wife,|wˈaɪf|A4|2.5"),
            L("dance", 3, "Hi-|hˈaɪ|C5|0.5 ho,|hˈoʊ|C5|1 the|ðə|D5|0.5 der-|dˈɛ|C5|1 ry-|ɹi|A4|0.5 o,|ˈoʊ|F4|2.5"),
            L("wife", 6, "the|ðə|G4|0.5 far-|fˈɑːɹ|A4|1 mer|mɚ|A4|0.5 takes|tˈeɪks|G4|1 a|ɐ|G4|0.5 wife,|wˈaɪf|F4|3"),
            L("child", 5, "The|ðə|C4|0.5 wife|wˈaɪf|F4|1.5 takes|tˈeɪks|F4|1 a|ɐ|F4|0.5 child,|tʃˈaɪld|F4|2.5"),
            L("child", 5, "the|ðə|G4|0.5 wife|wˈaɪf|A4|1.5 takes|tˈeɪks|A4|1 a|ɐ|A4|0.5 child,|tʃˈaɪld|A4|2.5"),
            L("dance", 3, "Hi-|hˈaɪ|C5|0.5 ho,|hˈoʊ|C5|1 the|ðə|D5|0.5 der-|dˈɛ|C5|1 ry-|ɹi|A4|0.5 o,|ˈoʊ|F4|2.5"),
            L("child", 5, "the|ðə|G4|0.5 wife|wˈaɪf|A4|1.5 takes|tˈeɪks|G4|1 a|ɐ|G4|0.5 child,|tʃˈaɪld|F4|3"),
        ],
    }
)


RHYMES.append(
    {
        "id": "weather-song",
        "title": "What's the Weather Song",
        "key": "F",
        "bpm": 120,
        "window": 2,
        "cast": "a little girl and boy in a garden as the weather changes from sunshine to rain to snow, with a smiling sun and a snowman",
        "scenes": {
            "ask": "a little girl and boy looking up at the sky and wondering what the weather is",
            "sun": "a big smiling sun shining over the garden while the children dance",
            "rain": "grey clouds and raindrops, the children under a red umbrella",
            "snow": "snowflakes falling on a snowy garden with a smiling snowman",
        },
        "lines": [
            L("ask", 4, "What's|wˈʌts|F4|1 the|ðə|G4|1 weath-|wˈɛ|A4|1 er,|ðɚ|F4|1 what's|wˈʌts|F4|1 the|ðə|G4|1 weath-|wˈɛ|A4|1 er|ðɚ|F4|1"),
            L("ask", 3, "like|lˈaɪk|A4|1 to-|tə|A#4|1 day?|dˈeɪ|C5|2 Like|lˈaɪk|A4|1 to-|tə|A#4|1 day?|dˈeɪ|C5|2"),
            L("sun", 6, "The|ðə|C5|0.5 sun|sˈʌn|D5|0.5 is|ɪz|C5|0.5 shin-|ʃˈaɪ|A#4|0.5 ing|nɪŋ|A4|1 bright,|bɹˈaɪt|F4|1 the|ðə|C5|0.5 sun|sˈʌn|D5|0.5 is|ɪz|C5|0.5 shin-|ʃˈaɪ|A#4|0.5 ing|nɪŋ|A4|1 bright,|bɹˈaɪt|F4|1"),
            L("sun", 3, "Sun-|sˈʌ|F4|1 ny|ni|C4|1 day!|dˈeɪ|F4|2 sun-|sˈʌ|F4|1 ny|ni|C4|1 day!|dˈeɪ|F4|2"),
            L("ask", 4, "What's|wˈʌts|F4|1 the|ðə|G4|1 weath-|wˈɛ|A4|1 er,|ðɚ|F4|1 what's|wˈʌts|F4|1 the|ðə|G4|1 weath-|wˈɛ|A4|1 er|ðɚ|F4|1"),
            L("ask", 3, "like|lˈaɪk|A4|1 to-|tə|A#4|1 day?|dˈeɪ|C5|2 Like|lˈaɪk|A4|1 to-|tə|A#4|1 day?|dˈeɪ|C5|2"),
            L("rain", 6, "Pit-|pˈɪ|C5|0.5 ter|tɚ|D5|0.5 pat-|pˈæ|C5|0.5 ter|tɚ|A#4|0.5 rain-|ɹˈeɪn|A4|1 drops,|dɹɑːps|F4|1 pit-|pˈɪ|C5|0.5 ter|tɚ|D5|0.5 pat-|pˈæ|C5|0.5 ter|tɚ|A#4|0.5 rain-|ɹˈeɪn|A4|1 drops,|dɹɑːps|F4|1"),
            L("rain", 3, "Rain-|ɹˈeɪ|F4|1 y|ni|C4|1 day!|dˈeɪ|F4|2 rain-|ɹˈeɪ|F4|1 y|ni|C4|1 day!|dˈeɪ|F4|2"),
            L("ask", 4, "What's|wˈʌts|F4|1 the|ðə|G4|1 weath-|wˈɛ|A4|1 er,|ðɚ|F4|1 what's|wˈʌts|F4|1 the|ðə|G4|1 weath-|wˈɛ|A4|1 er|ðɚ|F4|1"),
            L("ask", 3, "like|lˈaɪk|A4|1 to-|tə|A#4|1 day?|dˈeɪ|C5|2 Like|lˈaɪk|A4|1 to-|tə|A#4|1 day?|dˈeɪ|C5|2"),
            L("snow", 6, "See|sˈiː|C5|0.5 the|ðə|D5|0.5 snow|snˈoʊ|C5|0.5 is|ɪz|A#4|0.5 fall-|fˈɔː|A4|1 ing,|lɪŋ|F4|1 see|sˈiː|C5|0.5 the|ðə|D5|0.5 snow|snˈoʊ|C5|0.5 is|ɪz|A#4|0.5 fall-|fˈɔː|A4|1 ing,|lɪŋ|F4|1"),
            L("snow", 3, "Snow-|snˈoʊ|F4|1 y|i|C4|1 day!|dˈeɪ|F4|2 snow-|snˈoʊ|F4|1 y|i|C4|1 day!|dˈeɪ|F4|4"),
        ],
    }
)


# The vehicles song: our words on the Old MacDonald tune, two vehicles and their sounds.
ROAD = "Down|dˈaʊn|G4|1 the|ðə|G4|1 road|ɹˈoʊd|G4|1 the|ðə|D4|1 cars|kˈɑːɹz|E4|1 all|ˈɔːl|E4|1 go,|ɡˈoʊ|D4|2"
HOORAY = "Here|hˈɪɹ|B4|1 they|ðeɪ|B4|1 come,|kˈʌm|A4|1 hoo-|hʊ|A4|1 ray!|ɹˈeɪ|G4|3"


def _vehicle(name, ipa, snd, sipa, art="a", aph="ɐ"):
    return [
        L(name, 4, f"And|ænd|D4|1 on|ˈɑːn|G4|1 the|ðə|G4|1 road|ɹˈoʊd|G4|1 there|ðɛɹ|D4|1 is|ɪz|E4|1 a|ɐ|E4|1 {name},|{ipa}|D4|2"),
        L(name, 4, HOORAY),
        L(f"{name}-sound", 5, f"With|wɪð|D4|0.5 {art}|{aph}|D4|0.5 {snd}|{sipa}|G4|1 {snd}|{sipa}|G4|1 here,|hˈɪɹ|G4|1 and|ænd|D4|0.5 "
          f"{art}|{aph}|D4|0.5 {snd}|{sipa}|G4|1 {snd}|{sipa}|G4|1 there,|ðˈɛɹ|G4|1"),
        L(f"{name}-sound", 6, f"here|hˈɪɹ|G4|0.5 {art}|{aph}|G4|0.5 {snd},|{sipa}|G4|1 there|ðˈɛɹ|G4|0.5 {art}|{aph}|G4|0.5 {snd},|{sipa}|G4|1 "
          f"ev-|ˈɛv|G4|0.5 ery-|ɹi|G4|0.5 where|wˈɛɹ|G4|0.5 {art}|{aph}|G4|0.5 {snd}|{sipa}|G4|0.5 {snd}!|{sipa}|G4|2.5"),
    ]


RHYMES.append(
    {
        "id": "vehicles-song",
        "title": "Cars and Buses Go Beep Beep",
        "key": "G",
        "bpm": 128,
        "window": 2,
        "cast": "a little red car and a big yellow bus with smiling faces driving down a sunny town road, two children waving",
        "scenes": {
            "road": "two children waving by a sunny town road",
            "car": "a little red car with a smiling face driving down the road",
            "car-sound": "the little red car bouncing along and beeping its horn",
            "bus": "a big yellow bus with a smiling face driving down the road",
            "bus-sound": "the big yellow bus honking happily as it drives past the children",
        },
        "lines": [L("road", 4, ROAD), L("road", 4, HOORAY)]
        + _vehicle("car", "kˈɑːɹ", "beep", "bˈiːp")
        + _vehicle("bus", "bˈʌs", "honk", "hˈɑːŋk")
        + [L("road", 4, ROAD), L("road", 4, HOORAY.replace("G4|3", "G4|4"))],
    }
)


# Body parts: our words on the London Bridge tune; the children do each action as it is sung.
RHYMES.append(
    {
        "id": "body-parts-song",
        "title": "Touch Your Head and Touch Your Nose",
        "key": "C",
        "bpm": 120,
        "window": 2,
        "cast": "a little girl and boy in a sunny garden touching their head, nose, toes and knees, clapping, stamping and waving",
        "scenes": {
            "touch": "a little girl and boy touching their heads and noses",
            "nose": "the children touching their noses and giggling",
            "toes": "the children bending down to touch their toes",
            "clap": "the children clapping their hands",
            "stamp": "the children stamping their feet",
            "knees": "the children touching their knees",
            "wave": "the children waving their arms up in the air",
            "air": "the children waving their arms high up in the air",
            "hooray": "the children jumping and shouting hooray",
        },
        "lines": [
            L("touch", 4, "Touch|tˈʌtʃ|G4|1.5 your|jɔːɹ|A4|0.5 head|hˈɛd|G4|1 and|ænd|F4|1 touch|tˈʌtʃ|E4|1 your|jɔːɹ|F4|1 nose,|nˈoʊz|G4|2"),
            L("nose", 3, "touch|tˈʌtʃ|D4|1 your|jɔːɹ|E4|1 nose,|nˈoʊz|F4|2 touch|tˈʌtʃ|E4|1 your|jɔːɹ|F4|1 nose,|nˈoʊz|G4|2"),
            L("touch", 4, "Touch|tˈʌtʃ|G4|1.5 your|jɔːɹ|A4|0.5 head|hˈɛd|G4|1 and|ænd|F4|1 touch|tˈʌtʃ|E4|1 your|jɔːɹ|F4|1 nose,|nˈoʊz|G4|2"),
            L("toes", 3, "Now|nˈaʊ|D4|2 touch|tˈʌtʃ|G4|2 your|jɔːɹ|E4|1 toes!|tˈoʊz|C4|3"),
            L("clap", 4, "Clap|klˈæp|G4|1.5 your|jɔːɹ|A4|0.5 hands|hˈændz|G4|1 and|ænd|F4|1 stamp|stˈæmp|E4|1 your|jɔːɹ|F4|1 feet,|fˈiːt|G4|2"),
            L("stamp", 3, "stamp|stˈæmp|D4|1 your|jɔːɹ|E4|1 feet,|fˈiːt|F4|2 stamp|stˈæmp|E4|1 your|jɔːɹ|F4|1 feet,|fˈiːt|G4|2"),
            L("clap", 4, "Clap|klˈæp|G4|1.5 your|jɔːɹ|A4|0.5 hands|hˈændz|G4|1 and|ænd|F4|1 stamp|stˈæmp|E4|1 your|jɔːɹ|F4|1 feet,|fˈiːt|G4|2"),
            L("knees", 3, "Now|nˈaʊ|D4|2 touch|tˈʌtʃ|G4|2 your|jɔːɹ|E4|1 knees!|nˈiːz|C4|3"),
            L("wave", 4, "Wave|wˈeɪv|G4|1.5 your|jɔːɹ|A4|0.5 arms|ˈɑːɹmz|G4|1 up|ˈʌp|F4|1 in|ɪn|E4|1 the|ðə|F4|1 air,|ˈɛɹ|G4|2"),
            L("air", 3, "in|ɪn|D4|1 the|ðə|E4|1 air,|ˈɛɹ|F4|2 in|ɪn|E4|1 the|ðə|F4|1 air,|ˈɛɹ|G4|2"),
            L("wave", 4, "Wave|wˈeɪv|G4|1.5 your|jɔːɹ|A4|0.5 arms|ˈɑːɹmz|G4|1 up|ˈʌp|F4|1 in|ɪn|E4|1 the|ðə|F4|1 air,|ˈɛɹ|G4|2"),
            L("hooray", 3, "And|ænd|D4|2 shout|ʃˈaʊt|G4|2 hoo-|hʊ|E4|1 ray!|ɹˈeɪ|C4|4"),
        ],
    }
)


# Days of the week: our words on the This Old Man tune, a train with a carriage for each day.
RHYMES.append(
    {
        "id": "days-of-the-week",
        "title": "Days of the Week Train Song",
        "key": "C",
        "bpm": 120,
        "window": 2,
        "cast": "a smiling toy train with seven colourful carriages, one for each day of the week, and a little girl driving it",
        "scenes": {
            "week": "a smiling toy train with a little girl in the cab, puffing steam",
            "sing": "the toy train and its seven colourful carriages at a sunny station",
            "days": "each carriage bouncing as its day is sung, Sunday to Thursday",
            "hooray": "Friday and Saturday carriages bouncing, the girl cheering",
        },
        "lines": [
            L("week", 3, "Here's|hˈɪɹz|G4|1 the|ðə|E4|1 week,|wˈiːk|G4|2 sev-|sˈɛ|G4|1 en|vən|E4|1 days,|dˈeɪz|G4|2"),
            L("sing", 4, "Let|lˈɛt|A4|1 us|ʌs|G4|1 sing|sˈɪŋ|F4|1 them|ðɛm|E4|1 all|ˈɔːl|D4|1 to-|tə|E4|1 day,|dˈeɪ|F4|2"),
            L("days", 7, "Sun-|sˈʌn|E4|0.5 day,|deɪ|F4|0.5 Mon-|mˈʌn|G4|1 day,|deɪ|C4|1 Tues-|tˈuːz|C4|0.5 day,|deɪ|C4|0.5 Wednes-|wˈɛnz|C4|1 day,|deɪ|C4|0.5 then|ðɛn|D4|0.5 comes|kʌmz|E4|0.5 Thurs-|θˈɜːz|F4|0.5 day,|deɪ|G4|1"),
            L("hooray", 3, "Fri-|fɹˈaɪ|G4|1 day,|deɪ|D4|1 Sat-|sˈæ|D4|1 ur-|ɾɚ|F4|1 day,|deɪ|E4|1 hoo-|hʊ|D4|1 ray!|ɹˈeɪ|C4|2"),
            L("week", 3, "Sing|sˈɪŋ|G4|1 a-|ɐ|E4|1 long,|lˈɔːŋ|G4|2 one|wˈʌn|G4|1 more|mˈɔːɹ|E4|1 time,|tˈaɪm|G4|2"),
            L("sing", 4, "All|ˈɔːl|A4|1 the|ðə|G4|1 sev-|sˈɛ|F4|1 en|vən|E4|1 days|dˈeɪz|D4|1 in|ɪn|E4|1 line,|lˈaɪn|F4|2"),
            L("days", 7, "Sun-|sˈʌn|E4|0.5 day,|deɪ|F4|0.5 Mon-|mˈʌn|G4|1 day,|deɪ|C4|1 Tues-|tˈuːz|C4|0.5 day,|deɪ|C4|0.5 Wednes-|wˈɛnz|C4|1 day,|deɪ|C4|0.5 then|ðɛn|D4|0.5 comes|kʌmz|E4|0.5 Thurs-|θˈɜːz|F4|0.5 day,|deɪ|G4|1"),
            L("hooray", 3, "Fri-|fɹˈaɪ|G4|1 day,|deɪ|D4|1 Sat-|sˈæ|D4|1 ur-|ɾɚ|F4|1 day,|deɪ|E4|1 hoo-|hʊ|D4|1 ray!|ɹˈeɪ|C4|4"),
        ],
    }
)


# Fruits: our words on the Mary Had a Little Lamb tune; big smiling fruits join a picnic.
RHYMES.append(
    {
        "id": "fruits-song",
        "title": "Yummy Fruits Song",
        "key": "C",
        "bpm": 120,
        "window": 2,
        "cast": "a little girl and boy at a picnic with a big smiling red apple, a yellow banana and a bunch of purple grapes",
        "scenes": {
            "apple": "a big shiny red apple with a smiling face at a sunny picnic",
            "apple-close": "the smiling red apple bouncing on the picnic blanket",
            "banana": "a long yellow banana with a smiling face joining the picnic",
            "banana-close": "the smiling banana wiggling on the picnic blanket",
            "grapes": "a bunch of purple grapes with a smiling face joining the picnic",
            "grapes-close": "the smiling grapes bouncing on the picnic blanket",
            "yum": "the children cheering yum yum yum at the picnic with the fruits",
        },
        "lines": [
            L("apple", 4, "Ap-|ˈæ|E4|1 ples|pəlz|D4|1 are|ɑːɹ|C4|1 so|sˈoʊ|D4|1 red|ɹˈɛd|E4|1 and|ænd|E4|1 round,|ɹˈaʊnd|E4|2"),
            L("apple-close", 3, "red|ɹˈɛd|D4|1 and|ænd|D4|1 round,|ɹˈaʊnd|D4|2 red|ɹˈɛd|E4|1 and|ænd|G4|1 round,|ɹˈaʊnd|G4|2"),
            L("apple", 4, "Ap-|ˈæ|E4|1 ples|pəlz|D4|1 are|ɑːɹ|C4|1 so|sˈoʊ|D4|1 red|ɹˈɛd|E4|1 and|ænd|E4|1 round,|ɹˈaʊnd|E4|1 so|soʊ|E4|1"),
            L("yum", 3, "crunch-|kɹˈʌn|D4|1 y,|tʃi|D4|1 yum|jˈʌm|E4|1 yum|jˈʌm|D4|1 yum!|jˈʌm|C4|4"),
            L("banana", 4, "Yel-|jˈɛ|E4|1 low,|loʊ|D4|1 long|lˈɔːŋ|C4|1 ba-|bə|D4|1 nan-|nˈæ|E4|1 as|nəz|E4|1 too,|tˈuː|E4|2"),
            L("banana-close", 3, "peel|pˈiːl|D4|1 and|ænd|D4|1 eat,|ˈiːt|D4|2 peel|pˈiːl|E4|1 and|ænd|G4|1 eat,|ˈiːt|G4|2"),
            L("banana", 4, "Yel-|jˈɛ|E4|1 low,|loʊ|D4|1 long|lˈɔːŋ|C4|1 ba-|bə|D4|1 nan-|nˈæ|E4|1 as|nəz|E4|1 too,|tˈuː|E4|1 so|soʊ|E4|1"),
            L("yum", 3, "yum-|jˈʌ|D4|1 my,|mi|D4|1 yum|jˈʌm|E4|1 yum|jˈʌm|D4|1 yum!|jˈʌm|C4|4"),
            L("grapes", 4, "Grapes|ɡɹˈeɪps|E4|1 are|ɑːɹ|D4|1 pur-|pˈɜː|C4|1 ple,|pəl|D4|1 small|smˈɔːl|E4|1 and|ænd|E4|1 sweet,|swˈiːt|E4|2"),
            L("grapes-close", 3, "small|smˈɔːl|D4|1 and|ænd|D4|1 sweet,|swˈiːt|D4|2 small|smˈɔːl|E4|1 and|ænd|G4|1 sweet,|swˈiːt|G4|2"),
            L("grapes", 4, "Grapes|ɡɹˈeɪps|E4|1 are|ɑːɹ|D4|1 pur-|pˈɜː|C4|1 ple,|pəl|D4|1 small|smˈɔːl|E4|1 and|ænd|E4|1 sweet,|swˈiːt|E4|1 so|soʊ|E4|1"),
            L("yum", 3, "jui-|dʒˈuː|D4|1 cy,|si|D4|1 yum|jˈʌm|E4|1 yum|jˈʌm|D4|1 yum!|jˈʌm|C4|4"),
        ],
    }
)


# Wash your hands: our words on the Row Row Row Your Boat tune; two children at a bathroom sink.
RHYMES.append(
    {
        "id": "wash-hands-song",
        "title": "Wash Your Hands Song",
        "key": "C",
        "bpm": 116,
        "window": 2,
        "cast": "a little girl and boy at a bathroom sink washing their hands, with soap bubbles, a rubber duck and a fluffy towel",
        "scenes": {
            "wash": "a little girl and boy at a bathroom sink with a bar of soap",
            "bubbles": "the children rubbing their hands with lots of soap bubbles floating up",
            "rinse": "water running from the tap as the children rinse their hands",
            "splash": "the children splashing water happily at the sink",
            "dry": "the children drying their hands on a fluffy pink towel",
            "five": "the children giving each other high fives with clean hands",
        },
        "lines": [
            L("wash", 3, "Wash,|wˈɑːʃ|C4|1.5 wash,|wˈɑːʃ|C4|1.5 wash|wˈɑːʃ|C4|1 your|jɚ|D4|0.5 hands,|hˈændz|E4|1.5"),
            L("wash", 3, "make|mˈeɪk|E4|1 them|ðɛm|D4|0.5 nice|nˈaɪs|E4|1 and|ænd|F4|0.5 clean,|klˈiːn|G4|3"),
            L("bubbles", 6, "rub|ɹˈʌb|C5|0.5 a|ɐ|C5|0.5 dub,|dˈʌb|C5|0.5 rub|ɹˈʌb|G4|0.5 a|ɐ|G4|0.5 dub,|dˈʌb|G4|0.5 rub|ɹˈʌb|E4|0.5 a|ɐ|E4|0.5 dub,|dˈʌb|E4|0.5 rub|ɹˈʌb|C4|0.5 a|ɐ|C4|0.5 dub,|dˈʌb|C4|0.5"),
            L("bubbles", 3, "bub-|bˈʌ|G4|1 bles|bəlz|F4|0.5 in|ɪn|E4|1 be-|bɪ|D4|0.5 tween!|twˈiːn|C4|3"),
            L("rinse", 3, "Rinse,|ɹˈɪns|C4|1.5 rinse,|ɹˈɪns|C4|1.5 rinse|ɹˈɪns|C4|1 your|jɚ|D4|0.5 hands,|hˈændz|E4|1.5"),
            L("rinse", 3, "splish|splˈɪʃ|E4|1 and|ænd|D4|0.5 splash|splˈæʃ|E4|1 a-|ɐ|F4|0.5 round,|ɹˈaʊnd|G4|3"),
            L("splash", 6, "splish,|splˈɪʃ|C5|0.5 splash,|splˈæʃ|C5|0.5 splish,|splˈɪʃ|C5|0.5 splash,|splˈæʃ|G4|0.5 splish,|splˈɪʃ|G4|0.5 splash,|splˈæʃ|G4|0.5 splish,|splˈɪʃ|E4|0.5 splash,|splˈæʃ|E4|0.5 splish,|splˈɪʃ|E4|0.5 splash,|splˈæʃ|C4|0.5 splish,|splˈɪʃ|C4|0.5 splash,|splˈæʃ|C4|0.5"),
            L("splash", 3, "now|nˈaʊ|G4|1 they're|ðɛɹ|F4|0.5 nice|nˈaɪs|E4|1 and|ænd|D4|0.5 clean!|klˈiːn|C4|3"),
            L("dry", 3, "Dry,|dɹˈaɪ|C4|1.5 dry,|dɹˈaɪ|C4|1.5 dry|dɹˈaɪ|C4|1 your|jɚ|D4|0.5 hands,|hˈændz|E4|1.5"),
            L("dry", 3, "pat|pˈæt|E4|1 them|ðɛm|D4|0.5 soft|sˈɔːft|E4|1 and|ænd|F4|0.5 dry,|dɹˈaɪ|G4|3"),
            L("five", 6, "high|hˈaɪ|C5|0.5 five,|fˈaɪv|C5|0.5 high|hˈaɪ|C5|0.5 five,|fˈaɪv|G4|0.5 high|hˈaɪ|G4|0.5 five,|fˈaɪv|G4|0.5 high|hˈaɪ|E4|0.5 five,|fˈaɪv|E4|0.5 high|hˈaɪ|E4|0.5 five,|fˈaɪv|C4|0.5 high|hˈaɪ|C4|0.5 five,|fˈaɪv|C4|0.5"),
            L("five", 3, "now|nˈaʊ|G4|1 we're|wɪɹ|F4|0.5 clean,|klˈiːn|E4|1 hoo-|hʊ|D4|0.5 ray!|ɹˈeɪ|C4|4"),
        ],
    }
)


# Under the sea: our words on The Farmer in the Dell tune, a fish, a crab and a whale.
RHYMES.append(
    {
        "id": "ocean-song",
        "title": "Under the Sea Animals Song",
        "key": "F",
        "bpm": 124,
        "window": 1.5,
        "cast": "a smiling orange fish, a red crab with snapping claws and a big friendly blue whale under the sea, with seaweed and bubbles",
        "scenes": {
            "fish": "a smiling orange fish swimming through seaweed under the sea",
            "crab": "a red crab snapping its claws on the sandy sea floor",
            "whale": "a big friendly blue whale splashing and blowing bubbles",
            "sea": "the fish, the crab and the whale dancing together under the sea",
        },
        "lines": [
            L("fish", 6, "The|ðə|C4|0.5 fish|fˈɪʃ|F4|1 goes|ɡoʊz|F4|0.5 swim|swˈɪm|F4|1 swim|swˈɪm|F4|0.5 swim!|swˈɪm|F4|2.5"),
            L("fish", 6, "the|ðə|G4|0.5 fish|fˈɪʃ|A4|1 goes|ɡoʊz|A4|0.5 swim|swˈɪm|A4|1 swim|swˈɪm|A4|0.5 swim!|swˈɪm|A4|2.5"),
            L("sea", 3, "Hi-|hˈaɪ|C5|0.5 ho,|hˈoʊ|C5|1 the|ðə|D5|0.5 der-|dˈɛ|C5|1 ry-|ɹi|A4|0.5 o,|ˈoʊ|F4|2.5"),
            L("fish", 6, "the|ðə|G4|0.5 fish|fˈɪʃ|A4|1 goes|ɡoʊz|A4|0.5 swim|swˈɪm|G4|1 swim|swˈɪm|G4|0.5 swim!|swˈɪm|F4|3"),
            L("crab", 6, "The|ðə|C4|0.5 crab|kɹˈæb|F4|1 goes|ɡoʊz|F4|0.5 snap|snˈæp|F4|1 snap|snˈæp|F4|0.5 snap!|snˈæp|F4|2.5"),
            L("crab", 6, "the|ðə|G4|0.5 crab|kɹˈæb|A4|1 goes|ɡoʊz|A4|0.5 snap|snˈæp|A4|1 snap|snˈæp|A4|0.5 snap!|snˈæp|A4|2.5"),
            L("sea", 3, "Hi-|hˈaɪ|C5|0.5 ho,|hˈoʊ|C5|1 the|ðə|D5|0.5 der-|dˈɛ|C5|1 ry-|ɹi|A4|0.5 o,|ˈoʊ|F4|2.5"),
            L("crab", 6, "the|ðə|G4|0.5 crab|kɹˈæb|A4|1 goes|ɡoʊz|A4|0.5 snap|snˈæp|G4|1 snap|snˈæp|G4|0.5 snap!|snˈæp|F4|3"),
            L("whale", 6, "The|ðə|C4|0.5 whale|wˈeɪl|F4|1 goes|ɡoʊz|F4|0.5 splash|splˈæʃ|F4|1 splash|splˈæʃ|F4|0.5 splash!|splˈæʃ|F4|2.5"),
            L("whale", 6, "the|ðə|G4|0.5 whale|wˈeɪl|A4|1 goes|ɡoʊz|A4|0.5 splash|splˈæʃ|A4|1 splash|splˈæʃ|A4|0.5 splash!|splˈæʃ|A4|2.5"),
            L("sea", 3, "Hi-|hˈaɪ|C5|0.5 ho,|hˈoʊ|C5|1 the|ðə|D5|0.5 der-|dˈɛ|C5|1 ry-|ɹi|A4|0.5 o,|ˈoʊ|F4|2.5"),
            L("whale", 6, "the|ðə|G4|0.5 whale|wˈeɪl|A4|1 goes|ɡoʊz|A4|0.5 splash|splˈæʃ|G4|1 splash|splˈæʃ|G4|0.5 splash!|splˈæʃ|F4|4"),
        ],
    }
)


# Brush your teeth: our words on the Hot Cross Buns tune; a smiling tooth and his toothbrush friend.
RHYMES.append(
    {
        "id": "brush-teeth-song",
        "title": "Brush Your Teeth Song",
        "key": "C",
        "bpm": 118,
        "window": 2,
        "cast": "a big smiling tooth, a blue toothbrush with a happy face and a little boy brushing his teeth in a pink bathroom",
        "scenes": {
            "brush": "a big smiling tooth and a toothbrush friend in a pink bathroom",
            "updown": "the toothbrush brushing the tooth up and down and round and round, with foam bubbles",
            "morning": "the little boy brushing his teeth with a sun and a moon on the wall",
            "front": "the toothbrush brushing the front and the back of the smiling tooth",
            "smile": "the tooth sparkling clean and the little boy smiling big",
        },
        "lines": [
            L("brush", 3, "Brush|bɹˈʌʃ|E4|1 your|jɚ|D4|1 teeth!|tˈiːθ|C4|2 brush|bɹˈʌʃ|E4|1 your|jɚ|D4|1 teeth!|tˈiːθ|C4|2"),
            L("updown", 8, "Up|ˈʌp|C4|0.5 and|ænd|C4|0.5 down|dˈaʊn|C4|0.5 and|ænd|C4|0.5 round|ɹˈaʊnd|D4|0.5 and|ænd|D4|0.5 round,|ɹˈaʊnd|D4|0.5 now|naʊ|D4|0.5 brush|bɹˈʌʃ|E4|1 your|jɚ|D4|1 teeth!|tˈiːθ|C4|2"),
            L("morning", 6, "Ev-|ˈɛv|C4|0.5 ery|ɹi|C4|0.5 morn-|mˈɔːɹ|C4|0.5 ing,|nɪŋ|C4|0.5 ev-|ˈɛv|D4|0.5 ery|ɹi|D4|0.5 eve-|ˈiːv|D4|0.5 ning,|nɪŋ|D4|0.5 keep|kˈiːp|E4|1 them|ðəm|D4|1 clean!|klˈiːn|C4|2"),
            L("smile", 8, "Spit|spˈɪt|C4|0.5 it|ɪt|C4|0.5 out|ˈaʊt|C4|0.5 and|ænd|C4|0.5 rinse|ɹˈɪns|D4|0.5 it|ɪt|D4|0.5 out,|ˈaʊt|D4|0.5 so|soʊ|D4|0.5 shi-|ʃˈaɪ|E4|1 ny|ni|D4|1 teeth!|tˈiːθ|C4|2"),
            L("brush", 3, "Brush,|bɹˈʌʃ|E4|1 brush,|bɹˈʌʃ|D4|1 brush!|bɹˈʌʃ|C4|2 Brush,|bɹˈʌʃ|E4|1 brush,|bɹˈʌʃ|D4|1 brush!|bɹˈʌʃ|C4|2"),
            L("updown", 8, "Brush|bɹˈʌʃ|C4|0.5 the|ðə|C4|0.5 top|tˈɑːp|C4|0.5 and|ænd|C4|0.5 brush|bɹˈʌʃ|D4|0.5 the|ðə|D4|0.5 bot-|bˈɑː|D4|0.5 tom,|ɾəm|D4|0.5 brush,|bɹˈʌʃ|E4|1 brush,|bɹˈʌʃ|D4|1 brush!|bɹˈʌʃ|C4|2"),
            L("front", 8, "Brush|bɹˈʌʃ|C4|0.5 the|ðə|C4|0.5 front|fɹˈʌnt|C4|0.5 and|ænd|C4|0.5 brush|bɹˈʌʃ|D4|0.5 the|ðə|D4|0.5 back,|bˈæk|D4|0.5 now|naʊ|D4|0.5 brush,|bɹˈʌʃ|E4|1 brush,|bɹˈʌʃ|D4|1 brush!|bɹˈʌʃ|C4|2"),
            L("smile", 8, "Smile|smˈaɪl|C4|0.5 so|soʊ|C4|0.5 big|bˈɪɡ|C4|0.5 and|ænd|C4|0.5 show|ʃˈoʊ|D4|0.5 your|jɚ|D4|0.5 teeth,|tˈiːθ|D4|0.5 they|ðeɪ|D4|0.5 shine|ʃˈaɪn|E4|1 so|soʊ|D4|1 bright!|bɹˈaɪt|C4|4"),
        ],
    }
)


# At the zoo: our words on the Old MacDonald tune, a lion and a monkey.
ZOO = "We|wi|G4|1 went|wˈɛnt|G4|1 to|tə|G4|1 the|ðə|D4|1 zoo|zˈuː|E4|1 to-|tə|E4|1 day,|dˈeɪ|D4|2"
HIPHIP = "Hip,|hˈɪp|B4|1 hip,|hˈɪp|B4|1 hoo-|hʊ|A4|1 ray,|ɹˈeɪ|A4|1 hey!|hˈeɪ|G4|3"


def _zoo(name, syl, snd, sipa, art="a", aph="ɐ"):
    (s1, p1), (s2, p2) = syl
    return [
        L(name, 4, f"And|ænd|D4|1 at|æt|G4|1 the|ðə|G4|1 zoo|zˈuː|G4|1 we|wi|D4|1 saw|sˈɔː|E4|1 a|ɐ|E4|1 {s1}|{p1}|D4|1 {s2}|{p2}|D4|1"),
        L(name, 4, HIPHIP),
        L(f"{name}-sound", 5, f"With|wɪð|D4|0.5 {art}|{aph}|D4|0.5 {snd}|{sipa}|G4|1 {snd}|{sipa}|G4|1 here,|hˈɪɹ|G4|1 and|ænd|D4|0.5 "
          f"{art}|{aph}|D4|0.5 {snd}|{sipa}|G4|1 {snd}|{sipa}|G4|1 there,|ðˈɛɹ|G4|1"),
        L(f"{name}-sound", 6, f"here|hˈɪɹ|G4|0.5 {art}|{aph}|G4|0.5 {snd},|{sipa}|G4|1 there|ðˈɛɹ|G4|0.5 {art}|{aph}|G4|0.5 {snd},|{sipa}|G4|1 "
          f"ev-|ˈɛv|G4|0.5 ery-|ɹi|G4|0.5 where|wˈɛɹ|G4|0.5 {art}|{aph}|G4|0.5 {snd}|{sipa}|G4|0.5 {snd}!|{sipa}|G4|2.5"),
    ]


RHYMES.append(
    {
        "id": "zoo-song",
        "title": "We Went to the Zoo Today",
        "key": "G",
        "bpm": 128,
        "window": 2,
        "cast": "a boy and girl at a sunny zoo, a smiling lion with a big fluffy mane and a cheeky monkey swinging in a tree",
        "scenes": {
            "zoo": "a little boy and girl at the gate of a sunny zoo",
            "lion": "a smiling lion with a big fluffy mane sitting on a rock",
            "lion-sound": "the lion roaring happily while the children laugh",
            "monkey": "a cheeky brown monkey swinging from a tree branch",
            "monkey-sound": "the monkey jumping and waving its arms, ooh ooh",
        },
        "lines": [L("zoo", 4, ZOO), L("zoo", 4, HIPHIP)]
        + _zoo("lion", (("li-", "lˈaɪ"), ("on,", "ən")), "roar", "ɹˈɔːɹ")
        + _zoo("monkey", (("mon-", "mˈʌŋ"), ("key,", "ki")), "ooh", "ˈuː", art="an", aph="ən")
        + [L("zoo", 4, ZOO), L("zoo", 4, HIPHIP.replace("G4|3", "G4|4"))],
    }
)


# Goodnight: our words on the Rain Rain Go Away tune; a little girl and her teddy go to sleep under the moon.
RHYMES.append(
    {
        "id": "goodnight-song",
        "title": "Goodnight Moon Lullaby",
        "key": "C",
        "bpm": 116,
        "window": 2,
        "cast": "a little girl in pyjamas and her teddy bear going to sleep in a cosy bedroom, a smiling moon and twinkling stars in the window",
        "scenes": {
            "moon": "a smiling crescent moon in the bedroom window at night",
            "stars": "twinkling stars coming out in the night sky",
            "bed": "a little girl in pyjamas tucked into a cosy bed with her teddy bear",
            "yawn": "the little girl yawning and stretching sleepily",
            "teddy": "the little girl cuddling her teddy bear in bed",
            "hush": "the night lamp glowing softly as the girl closes her eyes",
            "dream": "stars twinkling over the sleeping girl",
            "sleep": "the girl and her teddy fast asleep with little z's floating up",
        },
        "lines": [
            L("moon", 3, "Moon,|mˈuːn|G4|1 moon,|mˈuːn|E4|1 shin-|ʃˈaɪ|G4|0.5 ing|nɪŋ|G4|0.5 bright,|bɹˈaɪt|E4|1"),
            L("stars", 4, "Twin-|twˈɪŋ|G4|0.5 kle|kəl|G4|0.5 stars|stˈɑːɹz|E4|0.5 come|kʌm|A4|0.5 out|ˈaʊt|G4|0.5 at|æt|G4|0.5 night,|nˈaɪt|E4|1"),
            L("bed", 4, "Lit-|lˈɪ|G4|0.5 tle|ɾəl|G4|0.5 ones|wˈʌnz|E4|0.5 are|ɑːɹ|A4|0.5 tucked|tˈʌkt|G4|0.5 in|ɪn|G4|0.5 tight,|tˈaɪt|E4|1"),
            L("moon", 3, "Moon,|mˈuːn|G4|1 moon,|mˈuːn|E4|1 shin-|ʃˈaɪ|G4|0.5 ing|nɪŋ|G4|0.5 bright.|bɹˈaɪt|E4|2"),
            L("yawn", 3, "Yawn,|jˈɔːn|G4|1 yawn,|jˈɔːn|E4|1 sleep-|slˈiː|G4|0.5 y|pi|G4|0.5 head,|hˈɛd|E4|1"),
            L("teddy", 4, "Time|tˈaɪm|G4|0.5 to|tə|G4|0.5 cud-|kˈʌ|E4|0.5 dle|dəl|A4|0.5 up|ˈʌp|G4|0.5 in|ɪn|G4|0.5 bed,|bˈɛd|E4|1"),
            L("teddy", 4, "Kiss|kˈɪs|G4|0.5 good-|ɡʊd|G4|0.5 night|nˈaɪt|E4|0.5 and|ænd|A4|0.5 rest|ɹˈɛst|G4|0.5 your|jɚ|G4|0.5 head,|hˈɛd|E4|1"),
            L("yawn", 3, "Yawn,|jˈɔːn|G4|1 yawn,|jˈɔːn|E4|1 sleep-|slˈiː|G4|0.5 y|pi|G4|0.5 head.|hˈɛd|E4|2"),
            L("hush", 3, "Hush,|hˈʌʃ|G4|1 hush,|hˈʌʃ|E4|1 close|klˈoʊz|G4|0.5 your|jɚ|G4|0.5 eyes,|ˈaɪz|E4|1"),
            L("dream", 4, "Dream|dɹˈiːm|G4|0.5 of|əv|G4|0.5 stars|stˈɑːɹz|E4|0.5 up|ˈʌp|A4|0.5 in|ɪn|G4|0.5 the|ðə|G4|0.5 skies,|skˈaɪz|E4|1"),
            L("dream", 4, "See|sˈiː|G4|0.5 you|juː|G4|0.5 when|wɛn|E4|0.5 the|ðə|A4|0.5 sun|sˈʌn|G4|0.5 will|wɪl|G4|0.5 rise,|ɹˈaɪz|E4|1"),
            L("sleep", 3, "Good|ɡʊd|G4|1 night,|nˈaɪt|E4|1 close|klˈoʊz|G4|0.5 your|jɚ|G4|0.5 eyes.|ˈaɪz|E4|4"),
        ],
    }
)


# Garden bugs: our words on the Itsy Bitsy Spider tune, a ladybug and a bumble bee on a big flower.
RHYMES.append(
    {
        "id": "garden-bugs-song",
        "title": "The Little Ladybug and the Bumble Bee",
        "key": "G",
        "bpm": 120,
        "window": 1.5,
        "cast": "a red ladybug with black spots and a fuzzy bumble bee on a giant smiling flower in a sunny garden",
        "scenes": {
            "ladybug": "a little red ladybug climbing up the green stem of a giant smiling flower",
            "wind": "a gust of wind blowing the ladybug off the flower, leaves swirling",
            "sun": "a smiling sun coming out and the flowers smiling back",
            "bee": "a fuzzy bumble bee buzzing round and round the giant flower",
            "rain": "rain falling from a grey cloud and washing the bee away",
        },
        "lines": [
            L("ladybug", 7, "The|ðə|D4|0.5 lit-|lˈɪ|G4|1 tle|ɾəl|G4|0.5 la-|lˈeɪ|G4|1 dy-|di|A4|0.5 bug|bʌɡ|B4|1.5 climbed|klˈaɪmd|B4|1 up|ˈʌp|B4|0.5 the|ðə|A4|1 green|ɡɹˈiːn|G4|0.5 flow-|flˈaʊ|A4|1 er|ɚ|B4|0.5 stem.|stˈɛm|G4|3"),
            L("wind", 4, "Down|dˈaʊn|B4|1.5 came|kˈeɪm|B4|1 the|ðə|C5|0.5 wind|wˈɪnd|D5|2.5 and|ænd|D5|0.5 blew|blˈuː|C5|1 the|ðə|B4|0.5 bug|bˈʌɡ|C5|1 a-|ɐ|D5|0.5 way!|wˈeɪ|B4|3"),
            L("sun", 4, "Out|ˈaʊt|G4|1.5 came|kˈeɪm|G4|1 the|ðə|A4|0.5 sun|sˈʌn|B4|2.5 and|ænd|B4|0.5 all|ˈɔːl|A4|1 the|ðə|G4|0.5 flow-|flˈaʊ|A4|1 ers|ɚz|B4|0.5 smiled,|smˈaɪld|G4|2"),
            L("ladybug", 8, "And|ænd|D4|0.5 the|ðə|D4|0.5 tin-|tˈɪ|G4|0.5 y|ni|G4|0.5 lit-|lˈɪ|G4|0.5 tle|ɾəl|G4|1 la-|lˈeɪ|A4|0.5 dy-|di|B4|1.5 bug|bʌɡ|B4|1 climbed|klˈaɪmd|B4|0.5 up|ˈʌp|A4|1 the|ðə|G4|0.5 stem|stˈɛm|A4|1 a-|ɐ|B4|0.5 gain.|ɡˈɛn|G4|3"),
            L("bee", 7, "The|ðə|D4|0.5 bus-|bˈɪ|G4|1 y|zi|G4|0.5 bum-|bˈʌm|G4|1 ble|bəl|A4|0.5 bee|bˈiː|B4|1.5 went|wɛnt|B4|1 buzz-|bˈʌ|B4|0.5 ing|zɪŋ|A4|1 round|ɹˈaʊnd|G4|0.5 the|ðə|A4|1 flow-|flˈaʊ|B4|0.5 er.|ɚ|G4|3"),
            L("rain", 4, "Down|dˈaʊn|B4|1.5 came|kˈeɪm|B4|1 the|ðə|C5|0.5 rain|ɹˈeɪn|D5|2.5 and|ænd|D5|0.5 washed|wˈɑːʃt|C5|1 the|ðə|B4|0.5 bee|bˈiː|C5|1 a-|ɐ|D5|0.5 way!|wˈeɪ|B4|3"),
            L("sun", 4, "Out|ˈaʊt|G4|1.5 came|kˈeɪm|G4|1 the|ðə|A4|0.5 sun|sˈʌn|B4|2.5 and|ænd|B4|0.5 all|ˈɔːl|A4|1 the|ðə|G4|0.5 flow-|flˈaʊ|A4|1 ers|ɚz|B4|0.5 smiled,|smˈaɪld|G4|2"),
            L("bee", 8, "And|ænd|D4|0.5 the|ðə|D4|0.5 bus-|bˈɪ|G4|0.5 y|zi|G4|0.5 lit-|lˈɪ|G4|0.5 tle|ɾəl|G4|1 bum-|bˈʌm|A4|0.5 ble|bəl|B4|1.5 bee|bˈiː|B4|1 went|wɛnt|B4|0.5 buzz-|bˈʌ|A4|1 ing|zɪŋ|G4|0.5 round|ɹˈaʊnd|A4|1 a-|ɐ|B4|0.5 gain!|ɡˈɛn|G4|4"),
        ],
    }
)


# Opposites: our words on the Twinkle Twinkle tune; each pair pops up as it is sung.
RHYMES.append(
    {
        "id": "opposites-song",
        "title": "The Opposites Song",
        "key": "C",
        "bpm": 120,
        "window": 2,
        "cast": "a little girl and boy showing opposites: big and small balls, happy and sad faces, a fast puppy and a slow snail, a traffic light, a hot sun and a cold ice cube",
        "scenes": {
            "big": "a big red ball and a small blue ball, the children jumping up and crouching down",
            "happy": "a happy smiling face and a silly frowning face",
            "fast": "a fast puppy running past a slow little snail",
            "stop": "a traffic light turning from red to green",
            "hot": "a hot smiling sun and a cold smiling ice cube",
            "all": "the children cheering opposites with everything around them",
        },
        "lines": [
            L("big", 4, "Big|bˈɪɡ|C4|1 and|ænd|C4|1 small|smˈɔːl|G4|1 and|ænd|G4|1 up|ˈʌp|A4|1 and|ænd|A4|1 down,|dˈaʊn|G4|2"),
            L("happy", 3, "hap-|hˈæ|F4|1 py|pi|F4|1 smile|smˈaɪl|E4|1 and|ænd|E4|1 sil-|sˈɪ|D4|1 ly|li|D4|1 frown,|fɹˈaʊn|C4|2"),
            L("fast", 4, "Fast|fˈæst|G4|1 and|ænd|G4|1 slow|slˈoʊ|F4|1 and|ænd|F4|1 high|hˈaɪ|E4|1 and|ænd|E4|1 low,|lˈoʊ|D4|2"),
            L("stop", 4, "stop|stˈɑːp|G4|1 and|ænd|G4|1 wait,|wˈeɪt|F4|1 now|nˈaʊ|F4|1 read-|ɹˈɛ|E4|1 y,|di|E4|1 go!|ɡˈoʊ|D4|2"),
            L("hot", 4, "Hot|hˈɑːt|C4|1 and|ænd|C4|1 cold|kˈoʊld|G4|1 and|ænd|G4|1 in|ˈɪn|A4|1 and|ænd|A4|1 out,|ˈaʊt|G4|2"),
            L("all", 3, "op-|ˈɑː|F4|1 po-|pə|F4|1 sites,|zɪts|E4|1 let's|lɛts|E4|1 sing|sˈɪŋ|D4|1 and|ænd|D4|1 shout!|ʃˈaʊt|C4|3"),
        ],
    }
)


def splits_word(text):
    """True when a trailing "-" marks a syllable split inside a word (not a spelled-out letter like "E-")."""
    return text.endswith("-") and not (len(text) == 2 and text[0].isupper())


def shown(text):
    return text[:-1] if splits_word(text) else text


def parse(rhyme):
    """Flatten a rhyme into notes: dict(line, idx, text, ph, pitch, beats, start_beat)."""
    out, beat = [], 0.0
    for li, line in enumerate(rhyme["lines"]):
        for k, tok in enumerate(line["notes"].split()):
            text, ph, pitch, beats = tok.split("|")
            out.append(
                {
                    "line": li,
                    "idx": k,
                    "text": text.replace("_", " "),
                    "ph": ph,
                    "pitch": pitch,
                    "beats": float(beats),
                    "start": beat,
                }
            )
            beat += float(beats)
    return out, beat


def by_id(rid):
    for r in RHYMES:
        if r["id"] == rid:
            return r
    raise KeyError(f"no rhyme called {rid!r}; choose from {', '.join(r['id'] for r in RHYMES)}")
