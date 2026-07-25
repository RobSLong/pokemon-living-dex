#!/usr/bin/env python3
"""
Download shiny Pokémon sprites for every entry in the Shiny Living Dex.

Source: PokeAPI/sprites (https://github.com/PokeAPI/sprites), a repo explicitly
hosted for bulk reuse. No API key needed.

Usage:
    python3 download_shiny_sprites.py [output_folder]

If output_folder is omitted, sprites are saved to ./shiny_sprites/

Requires only the Python standard library (urllib) -- no pip installs needed.
"""

import json
import os
import re
import sys
import time
import urllib.request
import urllib.error

# ---------------------------------------------------------------------------
# 1. The full list of (national_dex_number, pokemon_name, form) tuples pulled
#    from the "Shiny Living Dex" sheet. One sprite will be downloaded per
#    unique combination (gender variants of the same species+form share one
#    image, matching the requested ####_name_form naming).
# ---------------------------------------------------------------------------
COMBOS = [[1, "Bulbasaur", ""], [2, "Ivysaur", ""], [3, "Venusaur", ""], [4, "Charmander", ""], [5, "Charmeleon", ""], [6, "Charizard", ""], [7, "Squirtle", ""], [8, "Wartortle", ""], [9, "Blastoise", ""], [10, "Caterpie", ""], [11, "Metapod", ""], [12, "Butterfree", ""], [13, "Weedle", ""], [14, "Kakuna", ""], [15, "Beedrill", ""], [16, "Pidgey", ""], [17, "Pidgeotto", ""], [18, "Pidgeot", ""], [19, "Rattata", ""], [19, "Rattata", "Alolan"], [20, "Raticate", ""], [20, "Raticate", "Alolan"], [21, "Spearow", ""], [22, "Fearow", ""], [23, "Ekans", ""], [24, "Arbok", ""], [25, "Pikachu", ""], [25, "Pikachu", "Alola Cap"], [25, "Pikachu", "Hoenn Cap"], [25, "Pikachu", "Kalos Cap"], [25, "Pikachu", "Original Cap"], [25, "Pikachu", "Partner Cap"], [25, "Pikachu", "Sinnoh Cap"], [25, "Pikachu", "Unova Cap"], [25, "Pikachu", "World Cap"], [26, "Raichu", ""], [26, "Raichu", "Alolan"], [27, "Sandshrew", ""], [27, "Sandshrew", "Alolan"], [28, "Sandslash", ""], [28, "Sandslash", "Alolan"], [29, "Nidoran m", ""], [30, "Nidorina", ""], [31, "Nidoqueen", ""], [32, "Nidoran f", ""], [33, "Nidorino", ""], [34, "Nidoking", ""], [35, "Clefairy", ""], [36, "Clefable", ""], [37, "Vulpix", ""], [37, "Vulpix", "Alolan"], [38, "Ninetales", ""], [38, "Ninetales", "Alolan"], [39, "Jigglypuff", ""], [40, "Wigglytuff", ""], [41, "Zubat", ""], [42, "Golbat", ""], [43, "Oddish", ""], [44, "Gloom", ""], [45, "Vileplume", ""], [46, "Paras", ""], [47, "Parasect", ""], [48, "Venonat", ""], [49, "Venomoth", ""], [50, "Diglett", ""], [50, "Diglett", "Alolan"], [51, "Dugtrio", ""], [51, "Dugtrio", "Alolan"], [52, "Meowth", ""], [52, "Meowth", "Alolan"], [52, "Meowth", "Galarian"], [53, "Persian", ""], [53, "Persian", "Alolan"], [54, "Psyduck", ""], [55, "Golduck", ""], [56, "Mankey", ""], [57, "Primeape", ""], [58, "Growlithe", ""], [58, "Growlithe", "Hisuian"], [59, "Arcanine", ""], [59, "Arcanine", "Hisuian"], [60, "Poliwag", ""], [61, "Poliwhirl", ""], [62, "Poliwrath", ""], [63, "Abra", ""], [64, "Kadabra", ""], [65, "Alakazam", ""], [66, "Machop", ""], [67, "Machoke", ""], [68, "Machamp", ""], [69, "Bellsprout", ""], [70, "Weepinbell", ""], [71, "Victreebel", ""], [72, "Tentacool", ""], [73, "Tentacruel", ""], [74, "Geodude", ""], [74, "Geodude", "Alolan"], [75, "Graveler", ""], [75, "Graveler", "Alolan"], [76, "Golem", ""], [76, "Golem", "Alolan"], [77, "Ponyta", ""], [77, "Ponyta", "Galarian"], [78, "Rapidash", ""], [78, "Rapidash", "Galarian"], [79, "Slowpoke", ""], [79, "Slowpoke", "Galarian"], [80, "Slowbro", ""], [80, "Slowbro", "Galarian"], [81, "Magnemite", ""], [82, "Magneton", ""], [83, "Farfetch'd", ""], [83, "Farfetch'd", "Galarian"], [84, "Doduo", ""], [85, "Dodrio", ""], [86, "Seel", ""], [87, "Dewgong", ""], [88, "Grimer", ""], [88, "Grimer", "Alolan"], [89, "Muk", ""], [89, "Muk", "Alolan"], [90, "Shellder", ""], [91, "Cloyster", ""], [92, "Gastly", ""], [93, "Haunter", ""], [94, "Gengar", ""], [95, "Onix", ""], [96, "Drowzee", ""], [97, "Hypno", ""], [98, "Krabby", ""], [99, "Kingler", ""], [100, "Voltorb", ""], [100, "Voltorb", "Hisuian"], [101, "Electrode", ""], [101, "Electrode", "Hisuian"], [102, "Exeggcute", ""], [103, "Exeggutor", ""], [103, "Exeggutor", "Alolan"], [104, "Cubone", ""], [105, "Marowak", ""], [105, "Marowak", "Alolan"], [106, "Hitmonlee", ""], [107, "Hitmonchan", ""], [108, "Lickitung", ""], [109, "Koffing", ""], [110, "Weezing", ""], [110, "Weezing", "Galarian"], [111, "Rhyhorn", ""], [112, "Rhydon", ""], [113, "Chansey", ""], [114, "Tangela", ""], [115, "Kangaskhan", ""], [116, "Horsea", ""], [117, "Seadra", ""], [118, "Goldeen", ""], [119, "Seaking", ""], [120, "Staryu", ""], [121, "Starmie", ""], [122, "Mr. Mime", ""], [122, "Mr. Mime", "Galarian"], [123, "Scyther", ""], [124, "Jynx", ""], [125, "Electabuzz", ""], [126, "Magmar", ""], [127, "Pinsir", ""], [128, "Tauros", ""], [128, "Tauros", "Paldean Aqua Breed"], [128, "Tauros", "Paldean Blaze Breed"], [128, "Tauros", "Paldean Combat Breed"], [129, "Magikarp", ""], [130, "Gyarados", ""], [131, "Lapras", ""], [132, "Ditto", ""], [133, "Eevee", ""], [134, "Vaporeon", ""], [135, "Jolteon", ""], [136, "Flareon", ""], [137, "Porygon", ""], [138, "Omanyte", ""], [139, "Omastar", ""], [140, "Kabuto", ""], [141, "Kabutops", ""], [142, "Aerodactyl", ""], [143, "Snorlax", ""], [144, "Articuno", ""], [144, "Articuno", "Galarian"], [145, "Zapdos", ""], [145, "Zapdos", "Galarian"], [146, "Moltres", ""], [146, "Moltres", "Galarian"], [147, "Dratini", ""], [148, "Dragonair", ""], [149, "Dragonite", ""], [150, "Mewtwo", ""], [151, "Mew", ""], [152, "Chikorita", ""], [153, "Bayleef", ""], [154, "Meganium", ""], [155, "Cyndaquil", ""], [156, "Quilava", ""], [157, "Typhlosion", ""], [157, "Typhlosion", "Hisuian"], [158, "Totodile", ""], [159, "Croconaw", ""], [160, "Feraligatr", ""], [161, "Sentret", ""], [162, "Furret", ""], [163, "Hoothoot", ""], [164, "Noctowl", ""], [165, "Ledyba", ""], [166, "Ledian", ""], [167, "Spinarak", ""], [168, "Ariados", ""], [169, "Crobat", ""], [169, "Legends ZA", ""], [170, "Chinchou", ""], [171, "Lanturn", ""], [172, "Pichu", ""], [173, "Cleffa", ""], [174, "Igglybuff", ""], [175, "Togepi", ""], [176, "Togetic", ""], [177, "Natu", ""], [178, "Xatu", ""], [179, "Mareep", ""], [180, "Flaaffy", ""], [181, "Ampharos", ""], [182, "Bellossom", ""], [183, "Marill", ""], [184, "Azumarill", ""], [185, "Sudowoodo", ""], [186, "Politoed", ""], [187, "Hoppip", ""], [188, "Skiploom", ""], [189, "Jumpluff", ""], [190, "Aipom", ""], [191, "Sunkern", ""], [192, "Sunflora", ""], [193, "Yanma", ""], [194, "Wooper", ""], [194, "Wooper", "Paldean"], [195, "Quagsire", ""], [196, "Espeon", ""], [197, "Umbreon", ""], [198, "Murkrow", ""], [199, "Slowking", ""], [199, "Slowking", "Galarian"], [200, "Misdreavus", ""], [201, "Unown", "A"], [201, "Unown", "B"], [201, "Unown", "C"], [201, "Unown", "D"], [201, "Unown", "E"], [201, "Unown", "F"], [201, "Unown", "G"], [201, "Unown", "H"], [201, "Unown", "I"], [201, "Unown", "J"], [201, "Unown", "K"], [201, "Unown", "L"], [201, "Unown", "M"], [201, "Unown", "N"], [201, "Unown", "O"], [201, "Unown", "P"], [201, "Unown", "Q"], [201, "Unown", "R"], [201, "Unown", "S"], [201, "Unown", "T"], [201, "Unown", "U"], [201, "Unown", "V"], [201, "Unown", "W"], [201, "Unown", "X"], [201, "Unown", "Y"], [201, "Unown", "Z"], [201, "Unown", "!"], [201, "Unown", "?"], [202, "Wobbuffet", ""], [203, "Girafarig", ""], [204, "Pineco", ""], [205, "Forretress", ""], [206, "Dunsparce", ""], [207, "Gligar", ""], [208, "Steelix", ""], [209, "Snubbull", ""], [210, "Granbull", ""], [211, "Qwilfish", ""], [211, "Qwilfish", "Hisuian"], [212, "Scizor", ""], [213, "Shuckle", ""], [214, "Heracross", ""], [215, "Sneasel", ""], [215, "Sneasel", "Hisuian"], [216, "Teddiursa", ""], [217, "Ursaring", ""], [218, "Slugma", ""], [219, "Magcargo", ""], [220, "Swinub", ""], [221, "Piloswine", ""], [222, "Corsola", ""], [222, "Corsola", "Galarian"], [223, "Remoraid", ""], [224, "Octillery", ""], [225, "Delibird", ""], [226, "Mantine", ""], [227, "Skarmory", ""], [228, "Houndour", ""], [229, "Houndoom", ""], [230, "Kingdra", ""], [231, "Phanpy", ""], [232, "Donphan", ""], [233, "Porygon2", ""], [234, "Stantler", ""], [235, "Smeargle", ""], [236, "Tyrogue", ""], [237, "Hitmontop", ""], [238, "Smoochum", ""], [239, "Elekid", ""], [240, "Magby", ""], [241, "Miltank", ""], [242, "Blissey", ""], [243, "Raikou", ""], [244, "Entei", ""], [245, "Suicune", ""], [246, "Larvitar", ""], [247, "Pupitar", ""], [248, "Tyranitar", ""], [249, "Lugia", ""], [250, "Ho-Oh", ""], [251, "Celebi", ""], [252, "Treecko", ""], [253, "Grovyle", ""], [254, "Sceptile", ""], [255, "Torchic", ""], [256, "Combusken", ""], [257, "Blaziken", ""], [258, "Mudkip", ""], [259, "Marshtomp", ""], [260, "Swampert", ""], [261, "Poochyena", ""], [262, "Mightyena", ""], [263, "Zigzagoon", ""], [263, "Zigzagoon", "Galarian"], [264, "Linoone", ""], [264, "Linoone", "Galarian"], [265, "Wurmple", ""], [266, "Silcoon", ""], [267, "Beautifly", ""], [268, "Cascoon", ""], [269, "Dustox", ""], [270, "Lotad", ""], [271, "Lombre", ""], [272, "Ludicolo", ""], [273, "Seedot", ""], [274, "Nuzleaf", ""], [275, "Shiftry", ""], [276, "Taillow", ""], [277, "Swellow", ""], [278, "Wingull", ""], [279, "Pelipper", ""], [280, "Ralts", ""], [281, "Kirlia", ""], [282, "Gardevoir", ""], [283, "Surskit", ""], [284, "Masquerain", ""], [285, "Shroomish", ""], [286, "Breloom", ""], [287, "Slakoth", ""], [288, "Vigoroth", ""], [289, "Slaking", ""], [290, "Nincada", ""], [291, "Ninjask", ""], [292, "Shedinja", ""], [293, "Whismur", ""], [294, "Loudred", ""], [295, "Exploud", ""], [296, "Makuhita", ""], [297, "Hariyama", ""], [298, "Azurill", ""], [299, "Nosepass", ""], [300, "Skitty", ""], [301, "Delcatty", ""], [302, "Sableye", ""], [303, "Mawile", ""], [304, "Aron", ""], [305, "Lairon", ""], [306, "Aggron", ""], [307, "Meditite", ""], [308, "Medicham", ""], [309, "Electrike", ""], [310, "Manectric", ""], [311, "Plusle", ""], [312, "Minun", ""], [313, "Volbeat", ""], [314, "Illumise", ""], [315, "Roselia", ""], [316, "Gulpin", ""], [317, "Swalot", ""], [318, "Carvanha", ""], [319, "Sharpedo", ""], [320, "Wailmer", ""], [321, "Wailord", ""], [322, "Numel", ""], [323, "Camerupt", ""], [324, "Torkoal", ""], [325, "Spoink", ""], [326, "Grumpig", ""], [327, "Spinda", ""], [328, "Trapinch", ""], [329, "Vibrava", ""], [330, "Flygon", ""], [331, "Cacnea", ""], [332, "Cacturne", ""], [333, "Swablu", ""], [334, "Altaria", ""], [335, "Zangoose", ""], [336, "Seviper", ""], [337, "Lunatone", ""], [338, "Solrock", ""], [339, "Barboach", ""], [340, "Whiscash", ""], [341, "Corphish", ""], [342, "Crawdaunt", ""], [343, "Baltoy", ""], [344, "Claydol", ""], [345, "Lileep", ""], [346, "Cradily", ""], [347, "Anorith", ""], [348, "Armaldo", ""], [349, "Feebas", ""], [350, "Milotic", ""], [351, "Castform", ""], [352, "Kecleon", ""], [353, "Shuppet", ""], [354, "Banette", ""], [355, "Duskull", ""], [356, "Dusclops", ""], [357, "Tropius", ""], [358, "Chimecho", ""], [359, "Absol", ""], [360, "Wynaut", ""], [361, "Snorunt", ""], [362, "Glalie", ""], [363, "Spheal", ""], [364, "Sealeo", ""], [365, "Walrein", ""], [366, "Clamperl", ""], [367, "Huntail", ""], [368, "Gorebyss", ""], [369, "Relicanth", ""], [370, "Luvdisc", ""], [371, "Bagon", ""], [372, "Shelgon", ""], [373, "Salamence", ""], [374, "Beldum", ""], [375, "Metang", ""], [376, "Metagross", ""], [377, "Regirock", ""], [378, "Regice", ""], [379, "Registeel", ""], [380, "Latias", ""], [381, "Latios", ""], [382, "Kyogre", ""], [383, "Groudon", ""], [384, "Rayquaza", ""], [385, "Jirachi", ""], [386, "Deoxys", ""], [386, "Deoxys", "Attack"], [386, "Deoxys", "Defense"], [386, "Deoxys", "Speed"], [387, "Turtwig", ""], [388, "Grotle", ""], [389, "Torterra", ""], [390, "Chimchar", ""], [391, "Monferno", ""], [392, "Infernape", ""], [393, "Piplup", ""], [394, "Prinplup", ""], [395, "Empoleon", ""], [396, "Starly", ""], [397, "Staravia", ""], [398, "Staraptor", ""], [399, "Bidoof", ""], [400, "Bibarel", ""], [401, "Kricketot", ""], [402, "Kricketune", ""], [403, "Shinx", ""], [404, "Luxio", ""], [405, "Luxray", ""], [406, "Budew", ""], [407, "Roserade", ""], [408, "Cranidos", ""], [409, "Rampardos", ""], [410, "Shieldon", ""], [411, "Bastiodon", ""], [412, "Burmy", ""], [412, "Burmy", "Sandy"], [412, "Burmy", "Trash"], [413, "Wormadam", "Plant"], [413, "Wormadam", "Sandy"], [413, "Wormadam", "Trash"], [414, "Mothim", ""], [415, "Combee", ""], [416, "Vespiquen", ""], [417, "Pachirisu", ""], [418, "Buizel", ""], [419, "Floatzel", ""], [420, "Cherubi", ""], [421, "Cherrim", ""], [422, "Shellos", "East Sea"], [422, "Shellos", "West Sea"], [423, "Gastrodon", "East Sea"], [423, "Gastrodon", "West Sea"], [424, "Ambipom", ""], [425, "Drifloon", ""], [426, "Drifblim", ""], [427, "Buneary", ""], [428, "Lopunny", ""], [429, "Mismagius", ""], [430, "Honchkrow", ""], [431, "Glameow", ""], [432, "Purugly", ""], [433, "Chingling", ""], [434, "Stunky", ""], [435, "Skuntank", ""], [436, "Bronzor", ""], [437, "Bronzong", ""], [438, "Bonsly", ""], [439, "Mime Jr.", ""], [440, "Happiny", ""], [441, "Chatot", ""], [442, "Spiritomb", ""], [443, "Gible", ""], [444, "Gabite", ""], [445, "Garchomp", ""], [446, "Munchlax", ""], [447, "Riolu", ""], [448, "Lucario", ""], [449, "Hippopotas", ""], [450, "Hippowdon", ""], [451, "Skorupi", ""], [452, "Drapion", ""], [453, "Croagunk", ""], [454, "Toxicroak", ""], [455, "Carnivine", ""], [456, "Finneon", ""], [457, "Lumineon", ""], [458, "Mantyke", ""], [459, "Snover", ""], [460, "Abomasnow", ""], [461, "Weavile", ""], [462, "Magnezone", ""], [463, "Lickilicky", ""], [464, "Rhyperior", ""], [465, "Tangrowth", ""], [466, "Electivire", ""], [467, "Magmortar", ""], [468, "Togekiss", ""], [469, "Yanmega", ""], [470, "Leafeon", ""], [471, "Glaceon", ""], [472, "Gliscor", ""], [473, "Mamoswine", ""], [474, "Porygon-Z", ""], [475, "Gallade", ""], [476, "Probopass", ""], [477, "Dusknoir", ""], [478, "Froslass", ""], [479, "Rotom", ""], [479, "Rotom", "Fan"], [479, "Rotom", "Frost"], [479, "Rotom", "Heat"], [479, "Rotom", "Mow"], [479, "Rotom", "Wash"], [480, "Uxie", ""], [481, "Mesprit", ""], [482, "Azelf", ""], [483, "Dialga", ""], [484, "Palkia", ""], [485, "Heatran", ""], [486, "Regigigas", ""], [487, "Giratina", ""], [488, "Cresselia", ""], [489, "Phione", ""], [490, "Manaphy", ""], [491, "Darkrai", ""], [492, "Shaymin", ""], [492, "Shaymin", "Sky"], [493, "Arceus", ""], [494, "Victini", ""], [495, "Snivy", ""], [496, "Servine", ""], [497, "Serperior", ""], [498, "Tepig", ""], [499, "Pignite", ""], [500, "Emboar", ""], [501, "Oshawott", ""], [502, "Dewott", ""], [503, "Samurott", ""], [503, "Samurott", "Hisuian"], [504, "Patrat", ""], [505, "Watchog", ""], [506, "Lillipup", ""], [507, "Herdier", ""], [508, "Stoutland", ""], [509, "Purrloin", ""], [510, "Liepard", ""], [511, "Pansage", ""], [512, "Simisage", ""], [513, "Pansear", ""], [514, "Simisear", ""], [515, "Panpour", ""], [516, "Simipour", ""], [517, "Munna", ""], [518, "Musharna", ""], [519, "Pidove", ""], [520, "Tranquill", ""], [521, "Unfezant", ""], [522, "Blitzle", ""], [523, "Zebstrika", ""], [524, "Roggenrola", ""], [525, "Boldore", ""], [526, "Gigalith", ""], [527, "Woobat", ""], [528, "Swoobat", ""], [529, "Drilbur", ""], [530, "Excadrill", ""], [531, "Audino", ""], [532, "Timburr", ""], [533, "Gurdurr", ""], [534, "Conkeldurr", ""], [535, "Tympole", ""], [536, "Palpitoad", ""], [537, "Seismitoad", ""], [538, "Throh", ""], [539, "Sawk", ""], [540, "Sewaddle", ""], [541, "Swadloon", ""], [542, "Leavanny", ""], [543, "Venipede", ""], [544, "Whirlipede", ""], [545, "Scolipede", ""], [546, "Cottonee", ""], [547, "Whimsicott", ""], [548, "Petilil", ""], [549, "Lilligant", ""], [549, "Lilligant", "Hisuian"], [550, "Basculin", "Blue Stripe"], [550, "Basculin", "Red Stripe"], [550, "Basculin", "White Stripe"], [551, "Sandile", ""], [552, "Krokorok", ""], [553, "Krookodile", ""], [554, "Darumaka", ""], [554, "Darumaka", "Galarian"], [555, "Darmanitan", ""], [555, "Darmanitan", "Galarian"], [556, "Maractus", ""], [557, "Dwebble", ""], [558, "Crustle", ""], [559, "Scraggy", ""], [560, "Scrafty", ""], [561, "Sigilyph", ""], [562, "Yamask", ""], [562, "Yamask", "Galarian"], [563, "Cofagrigus", ""], [564, "Tirtouga", ""], [565, "Carracosta", ""], [566, "Archen", ""], [567, "Archeops", ""], [568, "Trubbish", ""], [569, "Garbodor", ""], [570, "Zorua", ""], [570, "Zorua", "Hisuian"], [571, "Zoroark", ""], [571, "Zoroark", "Hisuian"], [572, "Minccino", ""], [573, "Cinccino", ""], [574, "Gothita", ""], [575, "Gothorita", ""], [576, "Gothitelle", ""], [577, "Solosis", ""], [578, "Duosion", ""], [579, "Reuniclus", ""], [580, "Ducklett", ""], [581, "Swanna", ""], [582, "Vanillite", ""], [583, "Vanillish", ""], [584, "Vanilluxe", ""], [585, "Deerling", "Fall"], [585, "Deerling", "Spring"], [585, "Deerling", "Summer"], [585, "Deerling", "Winter"], [586, "Sawsbuck", "Fall"], [586, "Sawsbuck", "Spring"], [586, "Sawsbuck", "Summer"], [586, "Sawsbuck", "Winter"], [587, "Emolga", ""], [588, "Karrablast", ""], [589, "Escavalier", ""], [590, "Foongus", ""], [591, "Amoonguss", ""], [592, "Frillish", ""], [593, "Jellicent", ""], [594, "Alomomola", ""], [595, "Joltik", ""], [596, "Galvantula", ""], [597, "Ferroseed", ""], [598, "Ferrothorn", ""], [599, "Klink", ""], [600, "Klang", ""], [601, "Klinklang", ""], [602, "Tynamo", ""], [603, "Eelektrik", ""], [604, "Eelektross", ""], [605, "Elgyem", ""], [606, "Beheeyem", ""], [607, "Litwick", ""], [608, "Lampent", ""], [609, "Chandelure", ""], [610, "Axew", ""], [611, "Fraxure", ""], [612, "Haxorus", ""], [613, "Cubchoo", ""], [614, "Beartic", ""], [615, "Cryogonal", ""], [616, "Shelmet", ""], [617, "Accelgor", ""], [618, "Stunfisk", ""], [618, "Stunfisk", "Galarian"], [619, "Mienfoo", ""], [620, "Mienshao", ""], [621, "Druddigon", ""], [622, "Golett", ""], [623, "Golurk", ""], [624, "Pawniard", ""], [625, "Bisharp", ""], [626, "Bouffalant", ""], [627, "Rufflet", ""], [628, "Braviary", ""], [628, "Braviary", "Hisuian"], [629, "Vullaby", ""], [630, "Mandibuzz", ""], [631, "Heatmor", ""], [632, "Durant", ""], [633, "Deino", ""], [634, "Zweilous", ""], [635, "Hydreigon", ""], [636, "Larvesta", ""], [637, "Volcarona", ""], [638, "Cobalion", ""], [639, "Terrakion", ""], [640, "Virizion", ""], [641, "Tornadus", ""], [641, "Tornadus", "Therian"], [642, "Thundurus", ""], [642, "Thundurus", "Therian"], [643, "Reshiram", ""], [644, "Zekrom", ""], [645, "Landorus", ""], [645, "Landorus", "Therian"], [646, "Kyurem", ""], [647, "Keldeo", ""], [647, "Keldeo", "Resolute"], [648, "Meloetta", ""], [649, "Genesect", ""], [650, "Chespin", ""], [651, "Quilladin", ""], [652, "Chesnaught", ""], [653, "Fennekin", ""], [654, "Braixen", ""], [655, "Delphox", ""], [656, "Froakie", ""], [657, "Frogadier", ""], [658, "Greninja", ""], [659, "Bunnelby", ""], [660, "Diggersby", ""], [661, "Fletchling", ""], [662, "Fletchinder", ""], [663, "Talonflame", ""], [664, "Scatterbug", ""], [665, "Spewpa", ""], [666, "Vivillon", "Archipelago"], [666, "Vivillon", "Continental"], [666, "Vivillon", "Elegant"], [666, "Vivillon", "Fancy"], [666, "Vivillon", "Garden"], [666, "Vivillon", "High Plains"], [666, "Vivillon", "Icy Snow"], [666, "Vivillon", "Jungle"], [666, "Vivillon", "Marine"], [666, "Vivillon", "Meadow"], [666, "Vivillon", "Modern"], [666, "Vivillon", "Monsoon"], [666, "Vivillon", "Ocean"], [666, "Vivillon", "Poké Ball"], [666, "Vivillon", "Polar"], [666, "Vivillon", "River"], [666, "Vivillon", "Sandstorm"], [666, "Vivillon", "Savanna"], [666, "Vivillon", "Sun"], [666, "Vivillon", "Tundra"], [667, "Litleo", ""], [668, "Pyroar", ""], [669, "Flabébé", "Blue Flower"], [669, "Flabébé", "Orange Flower"], [669, "Flabébé", "Red Flower"], [669, "Flabébé", "White Flower"], [669, "Flabébé", "Yellow Flower"], [670, "Floette", "Blue Flower"], [670, "Floette", "Orange Flower"], [670, "Floette", "Red Flower"], [670, "Floette", "White Flower"], [670, "Floette", "Yellow Flower"], [671, "Florges", "Blue Flower"], [671, "Florges", "Orange Flower"], [671, "Florges", "Red Flower"], [671, "Florges", "White Flower"], [671, "Florges", "Yellow Flower"], [672, "Skiddo", ""], [673, "Gogoat", ""], [674, "Pancham", ""], [675, "Pangoro", ""], [676, "Furfrou", ""], [676, "Furfrou", "Dandy"], [676, "Furfrou", "Debutante"], [676, "Furfrou", "Diamond"], [676, "Furfrou", "Heart"], [676, "Furfrou", "Kabuki"], [676, "Furfrou", "La Reine"], [676, "Furfrou", "Matron"], [676, "Furfrou", "Pharaoh"], [676, "Furfrou", "Star"], [677, "Espurr", ""], [678, "Meowstic", ""], [679, "Honedge", ""], [680, "Doublade", ""], [681, "Aegislash", ""], [682, "Spritzee", ""], [683, "Aromatisse", ""], [684, "Swirlix", ""], [685, "Slurpuff", ""], [686, "Inkay", ""], [687, "Malamar", ""], [688, "Binacle", ""], [689, "Barbaracle", ""], [690, "Skrelp", ""], [691, "Dragalge", ""], [692, "Clauncher", ""], [693, "Clawitzer", ""], [694, "Helioptile", ""], [695, "Heliolisk", ""], [696, "Tyrunt", ""], [697, "Tyrantrum", ""], [698, "Amaura", ""], [699, "Aurorus", ""], [700, "Sylveon", ""], [701, "Hawlucha", ""], [702, "Dedenne", ""], [703, "Carbink", ""], [704, "Goomy", ""], [705, "Sliggoo", ""], [705, "Sliggoo", "Hisuian"], [706, "Goodra", ""], [706, "Goodra", "Hisuian"], [707, "Klefki", ""], [708, "Phantump", ""], [709, "Trevenant", ""], [710, "Pumpkaboo", ""], [710, "Pumpkaboo", "Large"], [710, "Pumpkaboo", "Small"], [710, "Pumpkaboo", "Super"], [711, "Gourgeist", "Average"], [711, "Gourgeist", "Large"], [711, "Gourgeist", "Small"], [711, "Gourgeist", "Super"], [712, "Bergmite", "Average"], [713, "Avalugg", ""], [713, "Avalugg", "Hisuian"], [714, "Noibat", ""], [715, "Noivern", ""], [716, "Xerneas", ""], [717, "Yveltal", ""], [718, "Zygarde", 0.1], [718, "Zygarde", 0.5], [719, "Diancie", ""], [720, "Hoopa", ""], [720, "Hoopa", "Unbound"], [721, "Volcanion", ""], [722, "Rowlet", ""], [723, "Dartrix", ""], [724, "Decidueye", ""], [724, "Decidueye", "Hisuian"], [725, "Litten", ""], [726, "Torracat", ""], [727, "Incineroar", ""], [728, "Popplio", ""], [729, "Brionne", ""], [730, "Primarina", ""], [731, "Pikipek", ""], [732, "Trumbeak", ""], [733, "Toucannon", ""], [734, "Yungoos", ""], [735, "Gumshoos", ""], [736, "Grubbin", ""], [737, "Charjabug", ""], [738, "Vikavolt", ""], [739, "Crabrawler", ""], [740, "Crabominable", ""], [741, "Oricorio", "Baile Style"], [741, "Oricorio", "Pa'u Style"], [741, "Oricorio", "Pom-Pom Style"], [741, "Oricorio", "Sensu Style"], [742, "Cutiefly", ""], [743, "Ribombee", ""], [744, "Rockruff", ""], [745, "Lycanroc", "Dusk"], [745, "Lycanroc", "Midday"], [745, "Lycanroc", "Midnight"], [746, "Wishiwashi", ""], [747, "Mareanie", ""], [748, "Toxapex", ""], [749, "Mudbray", ""], [750, "Mudsdale", ""], [751, "Dewpider", ""], [752, "Araquanid", ""], [753, "Fomantis", ""], [754, "Lurantis", ""], [755, "Morelull", ""], [756, "Shiinotic", ""], [757, "Salandit", ""], [758, "Salazzle", ""], [759, "Stufful", ""], [760, "Bewear", ""], [761, "Bounsweet", ""], [762, "Steenee", ""], [763, "Tsareena", ""], [764, "Comfey", ""], [765, "Oranguru", ""], [765, "Passimian", ""], [767, "Wimpod", ""], [768, "Golisopod", ""], [769, "Sandygast", ""], [770, "Palossand", ""], [771, "Pyukumuku", ""], [772, "Type: Null", ""], [773, "Silvally", ""], [774, "Minior", "Blue Core"], [774, "Minior", "Green Core"], [774, "Minior", "Indigo Core"], [774, "Minior", "Orange Core"], [774, "Minior", "Red Core"], [774, "Minior", "Violet Core"], [774, "Minior", "Yellow Core"], [775, "Komala", ""], [776, "Turtonator", ""], [777, "Togedemaru", ""], [778, "Mimikyu", ""], [779, "Bruxish", ""], [780, "Drampa", ""], [781, "Dhelmise", ""], [782, "Jangmo-o", ""], [783, "Hakamo-o", ""], [784, "Kommo-o", ""], [785, "Tapu Koko", ""], [786, "Tapu Lele", ""], [787, "Tapu Bulu", ""], [788, "Tapu Fini", ""], [789, "Cosmog", ""], [790, "Cosmoem", ""], [791, "Solgaleo", ""], [792, "Lunala", ""], [793, "Nihilego", ""], [794, "Buzzwole", ""], [795, "Pheromosa", ""], [796, "Xurkitree", ""], [797, "Celesteela", ""], [798, "Kartana", ""], [799, "Guzzlord", ""], [800, "Necrozma", ""], [801, "Magearna", ""], [801, "Magearna", "Original Pokeball"], [802, "Marshadow", ""], [803, "Poipole", ""], [804, "Naganadel", ""], [805, "Stakataka", ""], [806, "Blacephalon", ""], [807, "Zeraora", ""], [808, "Meltan", ""], [809, "Melmetal", ""], [810, "Grookey", ""], [811, "Thwackey", ""], [812, "Rillaboom", ""], [813, "Scorbunny", ""], [814, "Raboot", ""], [815, "Cinderace", ""], [816, "Sobble", ""], [817, "Drizzile", ""], [818, "Inteleon", ""], [819, "Skwovet", ""], [820, "Greedent", ""], [821, "Rookidee", ""], [822, "Corvisquire", ""], [823, "Corviknight", ""], [824, "Blipbug", ""], [825, "Dottler", ""], [826, "Orbeetle", ""], [827, "Nickit", ""], [828, "Thievul", ""], [829, "Gossifleur", ""], [830, "Eldegoss", ""], [831, "Wooloo", ""], [832, "Dubwool", ""], [833, "Chewtle", ""], [834, "Drednaw", ""], [835, "Yamper", ""], [836, "Boltund", ""], [837, "Rolycoly", ""], [838, "Carkol", ""], [839, "Coalossal", ""], [840, "Applin", ""], [841, "Flapple", ""], [842, "Appletun", ""], [843, "Silicobra", ""], [844, "Sandaconda", ""], [845, "Cramorant", ""], [846, "Arrokuda", ""], [847, "Barraskewda", ""], [848, "Toxel", ""], [849, "Toxtricity", "Amped"], [849, "Toxtricity", "Low Key"], [850, "Sizzlipede", ""], [851, "Centiskorch", ""], [852, "Clobbopus", ""], [853, "Grapploct", ""], [854, "Sinistea", "Antique Form"], [854, "Sinistea", "Phony Form"], [855, "Polteageist", "Antique Form"], [855, "Polteageist", "Phony Form"], [856, "Hatenna", ""], [857, "Hattrem", ""], [858, "Hatterene", ""], [859, "Impidimp", ""], [860, "Morgrem", ""], [861, "Grimmsnarl", ""], [862, "Obstagoon", ""], [863, "Perrserker", ""], [864, "Cursola", ""], [865, "Sirfetch'd", ""], [866, "Mr. Rime", ""], [867, "Runerigus", ""], [868, "Milcery", ""], [869, "Alcremie", "Caramel Swirl, Berry"], [869, "Alcremie", "Caramel Swirl, Clover"], [869, "Alcremie", "Caramel Swirl, Flower"], [869, "Alcremie", "Caramel Swirl, Love"], [869, "Alcremie", "Caramel Swirl, Ribbon"], [869, "Alcremie", "Caramel Swirl, Star"], [869, "Alcremie", "Caramel Swirl, Strawberry"], [869, "Alcremie", "Lemon Cream, Berry"], [869, "Alcremie", "Lemon Cream, Clover"], [869, "Alcremie", "Lemon Cream, Flower"], [869, "Alcremie", "Lemon Cream, Love"], [869, "Alcremie", "Lemon Cream, Ribbon"], [869, "Alcremie", "Lemon Cream, Star"], [869, "Alcremie", "Lemon Cream, Strawberry"], [869, "Alcremie", "Matcha Cream, Berry"], [869, "Alcremie", "Matcha Cream, Clover"], [869, "Alcremie", "Matcha Cream, Flower"], [869, "Alcremie", "Matcha Cream, Love"], [869, "Alcremie", "Matcha Cream, Ribbon"], [869, "Alcremie", "Matcha Cream, Star"], [869, "Alcremie", "Matcha Cream, Strawberry"], [869, "Alcremie", "Mint Cream, Berry"], [869, "Alcremie", "Mint Cream, Clover"], [869, "Alcremie", "Mint Cream, Flower"], [869, "Alcremie", "Mint Cream, Love"], [869, "Alcremie", "Mint Cream, Ribbon"], [869, "Alcremie", "Mint Cream, Star"], [869, "Alcremie", "Mint Cream, Strawberry"], [869, "Alcremie", "Rainbow Swirl, Berry"], [869, "Alcremie", "Rainbow Swirl, Clover"], [869, "Alcremie", "Rainbow Swirl, Flower"], [869, "Alcremie", "Rainbow Swirl, Love"], [869, "Alcremie", "Rainbow Swirl, Ribbon"], [869, "Alcremie", "Rainbow Swirl, Star"], [869, "Alcremie", "Rainbow Swirl, Strawberry"], [869, "Alcremie", "Ruby Cream, Berry"], [869, "Alcremie", "Ruby Cream, Clover"], [869, "Alcremie", "Ruby Cream, Flower"], [869, "Alcremie", "Ruby Cream, Love"], [869, "Alcremie", "Ruby Cream, Ribbon"], [869, "Alcremie", "Ruby Cream, Star"], [869, "Alcremie", "Ruby Cream, Strawberry"], [869, "Alcremie", "Ruby Swirl, Berry"], [869, "Alcremie", "Ruby Swirl, Clover"], [869, "Alcremie", "Ruby Swirl, Flower"], [869, "Alcremie", "Ruby Swirl, Love"], [869, "Alcremie", "Ruby Swirl, Ribbon"], [869, "Alcremie", "Ruby Swirl, Star"], [869, "Alcremie", "Ruby Swirl, Strawberry"], [869, "Alcremie", "Salted Cream, Berry"], [869, "Alcremie", "Salted Cream, Clover"], [869, "Alcremie", "Salted Cream, Flower"], [869, "Alcremie", "Salted Cream, Love"], [869, "Alcremie", "Salted Cream, Ribbon"], [869, "Alcremie", "Salted Cream, Star"], [869, "Alcremie", "Salted Cream, Strawberry"], [869, "Alcremie", "Vanilla Cream, Berry"], [869, "Alcremie", "Vanilla Cream, Clover"], [869, "Alcremie", "Vanilla Cream, Flower"], [869, "Alcremie", "Vanilla Cream, Love"], [869, "Alcremie", "Vanilla Cream, Ribbon"], [869, "Alcremie", "Vanilla Cream, Star"], [869, "Alcremie", "Vanilla Cream, Strawberry"], [870, "Falinks", ""], [871, "Pincurchin", ""], [872, "Snom", ""], [873, "Frosmoth", ""], [874, "Stonjourner", ""], [875, "Eiscue", ""], [876, "Indeedee", ""], [877, "Morpeko", ""], [878, "Cufant", ""], [879, "Copperajah", ""], [880, "Dracozolt", ""], [881, "Arctozolt", ""], [882, "Dracovish", ""], [883, "Arctovish", ""], [884, "Duraludon", ""], [885, "Dreepy", ""], [886, "Drakloak", ""], [887, "Dragapult", ""], [888, "Zacian", ""], [889, "Zamazenta", ""], [890, "Eternatus", ""], [891, "Kubfu", ""], [892, "Urshifu", "Rapid Strike"], [892, "Urshifu", "Single Strike"], [893, "Zarude", "Dada"], [893, "Zarude", "Normal"], [894, "Regieleki", ""], [895, "Regidrago", ""], [896, "Glastrier", ""], [897, "Spectrier", ""], [898, "Calyrex", ""], [899, "Wyrdeer", ""], [900, "Kleavor", ""], [901, "Ursaluna", ""], [901, "Ursaluna", "Bloodmoon"], [902, "Basculegion", ""], [903, "Sneasler", ""], [904, "Overqwil", ""], [905, "Enamorus", ""], [905, "Enamorus", "Therian"], [906, "Sprigatito", ""], [907, "Floragato", ""], [908, "Meowscarada", ""], [909, "Fuecoco", ""], [910, "Crocalor", ""], [911, "Skeledirge", ""], [912, "Quaxly", ""], [913, "Quaxwell", ""], [914, "Quaquaval", ""], [915, "Lechonk", ""], [916, "Oinkologne", ""], [917, "Tarountula", ""], [918, "Spidops", ""], [919, "Nymble", ""], [920, "Lokix", ""], [921, "Pawmi", ""], [922, "Pawmo", ""], [923, "Pawmot", ""], [924, "Tandemaus", ""], [925, "Maushold", ""], [925, "Maushold", "Family of 4"], [926, "Fidough", ""], [927, "Dachsbun", ""], [928, "Smoliv", ""], [929, "Dolliv", ""], [930, "Arboliva", ""], [931, "Squawkabilly", "Blue"], [931, "Squawkabilly", "Green"], [931, "Squawkabilly", "White"], [931, "Squawkabilly", "Yellow"], [932, "Nacli", ""], [933, "Naclstack", ""], [934, "Garganacl", ""], [935, "Charcadet", ""], [936, "Armarouge", ""], [937, "Ceruledge", ""], [938, "Tadbulb", ""], [939, "Bellibolt", ""], [940, "Wattrel", ""], [941, "Kilowattrel", ""], [942, "Maschiff", ""], [943, "Mabosstiff", ""], [944, "Shroodle", ""], [945, "Grafaiai", ""], [946, "Bramblin", ""], [947, "Brambleghast", ""], [948, "Toedscool", ""], [949, "Toedscruel", ""], [950, "Klawf", ""], [951, "Capsakid", ""], [952, "Scovillain", ""], [953, "Rellor", ""], [954, "Rabsca", ""], [955, "Flittle", ""], [956, "Espathra", ""], [957, "Tinkatink", ""], [958, "Tinkatuff", ""], [959, "Tinkaton", ""], [960, "Wiglett", ""], [961, "Wugtrio", ""], [962, "Bombirdier", ""], [963, "Finizen", ""], [964, "Palafin", ""], [965, "Varoom", ""], [966, "Revavroom", ""], [967, "Cyclizar", ""], [968, "Orthworm", ""], [969, "Glimmet", ""], [970, "Glimmora", ""], [971, "Greavard", ""], [972, "Houndstone", ""], [973, "Flamigo", ""], [974, "Cetoddle", ""], [975, "Cetitan", ""], [976, "Veluza", ""], [977, "Dondozo", ""], [978, "Tatsugiri", "Curly"], [978, "Tatsugiri", "Droopy"], [978, "Tatsugiri", "Stretchy"], [979, "Annihilape", ""], [980, "Clodsire", ""], [981, "Farigiraf", ""], [982, "Dudunsparce", "2 Segment"], [982, "Dudunsparce", "3 Segment"], [983, "Kingambit", ""], [984, "Great Tusk", ""], [985, "Scream Tail", ""], [986, "Brute Bonnet", ""], [987, "Flutter Mane", ""], [988, "Slither Wing", ""], [989, "Sandy Shocks", ""], [990, "Iron Treads", ""], [991, "Iron Bundle", ""], [992, "Iron Hands", ""], [993, "Iron Jugulis", ""], [994, "Iron Moth", ""], [995, "Iron Thorns", ""], [996, "Frigibax", ""], [997, "Arctibax", ""], [998, "Baxcalibur", ""], [999, "Gimmighoul", "Chest Form"], [999, "Gimmighoul", "Roaming Form"], [1000, "Gholdengo", ""], [1001, "Wo-Chien", ""], [1002, "Chien-Pao", ""], [1003, "Ting-Lu", ""], [1004, "Chi-Yu", ""], [1005, "Roaring Moon", ""], [1006, "Iron Valiant", ""], [1007, "Koraidon", ""], [1008, "Miraidon", ""], [1009, "Walking Wake", ""], [1010, "Iron Leaves", ""], [1011, "Dipplin", ""], [1012, "Poltchageist", "Artisan"], [1012, "Poltchageist", "Counterfeit"], [1013, "Sinistcha", "Masterpiece"], [1013, "Sinistcha", "Unremarkable"], [1014, "Okidogi", ""], [1015, "Munkidori", ""], [1016, "Fezandipiti", ""], [1017, "Ogerpon", ""], [1018, "Archaludon", ""], [1019, "Hydrapple", ""], [1020, "Gouging Fire", ""], [1021, "Raging Bolt", ""], [1022, "Iron Boulder", ""], [1023, "Iron Crown", ""], [1024, "Terapagos", ""], [1025, "Pecharunt", ""]]

FEMALE_COMBOS = [[3, "Venusaur", ""], [12, "Butterfree", ""], [19, "Rattata", ""], [20, "Raticate", ""], [25, "Pikachu", ""], [26, "Raichu", ""], [41, "Zubat", ""], [42, "Golbat", ""], [44, "Gloom", ""], [45, "Vileplume", ""], [64, "Kadabra", ""], [65, "Alakazam", ""], [84, "Doduo", ""], [85, "Dodrio", ""], [97, "Hypno", ""], [111, "Rhyhorn", ""], [112, "Rhydon", ""], [118, "Goldeen", ""], [119, "Seaking", ""], [123, "Scyther", ""], [129, "Magikarp", ""], [130, "Gyarados", ""], [133, "Eevee", ""], [154, "Meganium", ""], [165, "Ledyba", ""], [166, "Ledian", ""], [178, "Xatu", ""], [185, "Sudowoodo", ""], [186, "Politoed", ""], [190, "Aipom", ""], [194, "Wooper", ""], [195, "Quagsire", ""], [198, "Murkrow", ""], [202, "Wobbuffet", ""], [203, "Girafarig", ""], [207, "Gligar", ""], [208, "Steelix", ""], [212, "Scizor", ""], [214, "Heracross", ""], [215, "Sneasel", ""], [215, "Sneasel", "Hisuian"], [217, "Ursaring", ""], [221, "Piloswine", ""], [224, "Octillery", ""], [229, "Houndoom", ""], [232, "Donphan", ""], [255, "Torchic", ""], [256, "Combusken", ""], [257, "Blaziken", ""], [267, "Beautifly", ""], [269, "Dustox", ""], [272, "Ludicolo", ""], [274, "Nuzleaf", ""], [275, "Shiftry", ""], [307, "Meditite", ""], [308, "Medicham", ""], [316, "Gulpin", ""], [317, "Swalot", ""], [322, "Numel", ""], [323, "Camerupt", ""], [332, "Cacturne", ""], [350, "Milotic", ""], [396, "Starly", ""], [397, "Staravia", ""], [398, "Staraptor", ""], [399, "Bidoof", ""], [400, "Bibarel", ""], [401, "Kricketot", ""], [402, "Kricketune", ""], [403, "Shinx", ""], [404, "Luxio", ""], [405, "Luxray", ""], [407, "Roserade", ""], [415, "Combee", ""], [417, "Pachirisu", ""], [418, "Buizel", ""], [419, "Floatzel", ""], [424, "Ambipom", ""], [443, "Gible", ""], [444, "Gabite", ""], [445, "Garchomp", ""], [449, "Hippopotas", ""], [450, "Hippowdon", ""], [453, "Croagunk", ""], [454, "Toxicroak", ""], [456, "Finneon", ""], [457, "Lumineon", ""], [459, "Snover", ""], [460, "Abomasnow", ""], [461, "Weavile", ""], [464, "Rhyperior", ""], [465, "Tangrowth", ""], [473, "Mamoswine", ""], [521, "Unfezant", ""], [592, "Frillish", ""], [593, "Jellicent", ""], [668, "Pyroar", ""], [678, "Meowstic", ""], [876, "Indeedee", ""], [902, "Basculegion", ""], [916, "Oinkologne", ""]]

SPECIAL_NAME_SLUGS = {
    "nidoran (f)": "nidoran-f", "nidoran(f)": "nidoran-f", "nidoran♀": "nidoran-f",
    "nidoran (m)": "nidoran-m", "nidoran(m)": "nidoran-m", "nidoran♂": "nidoran-m",
    "mr. mime": "mr-mime", "mime jr.": "mime-jr", "mr. rime": "mr-rime",
    "farfetch'd": "farfetchd", "sirfetch'd": "sirfetchd",
    "type: null": "type-null", "ho-oh": "ho-oh", "porygon-z": "porygon-z",
    "jangmo-o": "jangmo-o", "hakamo-o": "hakamo-o", "kommo-o": "kommo-o",
    "tapu koko": "tapu-koko", "tapu lele": "tapu-lele",
    "tapu bulu": "tapu-bulu", "tapu fini": "tapu-fini",
    "flabébé": "flabebe",
}

FORM_SUFFIX_OVERRIDES = {
    "alolan": "alola", "galarian": "galar", "hisuian": "hisui", "paldean": "paldea",
    "mega": "mega", "mega x": "mega-x", "mega y": "mega-y",
    "gmax": "gmax", "gigantamax": "gmax",
    "origin": "origin", "origin forme": "origin",
    "sky": "sky", "sky forme": "sky",
    "primal": "primal",
    "therian": "therian", "incarnate": "incarnate",
    "dusk": "dusk-mane", "dawn": "dawn-wings",
    "midday": "midday", "midnight": "midnight",
    "attack": "attack-forme", "defense": "defense-forme", "speed": "speed-forme",
    "heat": "heat", "wash": "wash", "frost": "frost", "fan": "fan", "mow": "mow",
    "plant": "plant", "sandy": "sandy", "trash": "trash",
    "east sea": "", "west sea": "west-sea",
    "amped": "amped", "low key": "low-key",
    "single strike": "single-strike", "rapid strike": "rapid-strike",
    "red stripe": "red-striped", "blue stripe": "blue-striped", "white stripe": "white-striped",
    "baile style": "baile", "pom-pom style": "pom-pom", "pa'u style": "pau", "sensu style": "sensu",
    "red core": "red", "orange core": "orange", "yellow core": "yellow", "green core": "green",
    "blue core": "blue", "indigo core": "indigo", "violet core": "violet",
    "green": "green-plumage", "blue": "blue-plumage", "yellow": "yellow-plumage", "white": "white-plumage",
    "2 segment": "two-segment", "3 segment": "three-segment",
    "roaming form": "roaming",
}

SPECIES_FORM_OVERRIDES = {
    ("maushold", ""): "maushold-family-of-three",
    ("maushold", "family of 4"): "maushold-family-of-four",
}

FORCE_REDOWNLOAD = {
    (128, "tauros", "paldean aqua breed"), (128, "tauros", "paldean blaze breed"), (128, "tauros", "paldean combat breed"),
    (550, "basculin", "red stripe"), (550, "basculin", "blue stripe"), (550, "basculin", "white stripe"),
    (741, "oricorio", "baile style"), (741, "oricorio", "pom-pom style"), (741, "oricorio", "pa'u style"), (741, "oricorio", "sensu style"),
    (774, "minior", "red core"), (774, "minior", "orange core"), (774, "minior", "yellow core"), (774, "minior", "green core"),
    (774, "minior", "blue core"), (774, "minior", "indigo core"), (774, "minior", "violet core"),
    (931, "squawkabilly", "green"), (931, "squawkabilly", "blue"), (931, "squawkabilly", "yellow"), (931, "squawkabilly", "white"),
    (982, "dudunsparce", "2 segment"), (982, "dudunsparce", "3 segment"),
    (999, "gimmighoul", "roaming form"),
    (925, "maushold", ""), (925, "maushold", "family of 4"),
}


def slugify(text):
    text = text.strip().lower()
    text = text.replace("♀", "-f").replace("♂", "-m")
    text = text.replace("'", "").replace(".", "")
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-")


def name_slug(name):
    name = str(name)
    key = name.strip().lower()
    if key in SPECIAL_NAME_SLUGS:
        return SPECIAL_NAME_SLUGS[key]
    return slugify(name)


def clean_form_label(form):
    if form is None:
        return ""
    if isinstance(form, str):
        form = form.strip()
        if not form:
            return ""
        try:
            as_float = float(form)
        except ValueError:
            return form
    else:
        as_float = form
    if as_float in (0.1, 0.5, 1.0):
        return f"{int(as_float * 100)}pct"
    return str(form).strip()


def form_candidates(form):
    form = clean_form_label(form)
    if not form:
        return [None]
    key = form.lower()
    candidates = []
    if key in FORM_SUFFIX_OVERRIDES and FORM_SUFFIX_OVERRIDES[key]:
        candidates.append(FORM_SUFFIX_OVERRIDES[key])
    naive = slugify(form)
    if naive and naive not in candidates:
        candidates.append(naive)
    if naive:
        words = naive.split("-")
        substituted = False
        new_words = []
        for w in words:
            repl = FORM_SUFFIX_OVERRIDES.get(w)
            if repl and repl != w:
                new_words.append(repl)
                substituted = True
            else:
                new_words.append(w)
        if substituted:
            candidate = "-".join(new_words)
            if candidate not in candidates:
                candidates.append(candidate)
    if key.endswith("pct"):
        bare = key[:-3]
        if bare and bare not in candidates:
            candidates.append(bare)
    return candidates


def filename_piece(text):
    text = str(text).strip().lower()
    text = text.replace("♀", "_f").replace("♂", "_m")
    text = text.replace("'", "")
    # Unown's "!" and "?" forms would otherwise both collapse to an empty
    # string once non-alnum chars are stripped (colliding with each other),
    # so spell them out first.
    text = text.replace("!", "exclamation").replace("?", "question")
    text = re.sub(r"[^a-z0-9]+", "_", text)
    return text.strip("_")


def fetch_pokeapi_index():
    print("Fetching PokeAPI species/form index...")
    url = "https://pokeapi.co/api/v2/pokemon?limit=2000"
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; living-dex-sprite-downloader/1.0)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    index = {}
    for entry in data["results"]:
        m = re.search(r"/pokemon/(\d+)/", entry["url"])
        if m:
            index[entry["name"]] = int(m.group(1))
    print(f"  -> {len(index)} species/forms known to PokeAPI")
    return index


def unown_sprite_id(dex, letter):
    """Unown's 28 letter forms (A-Z, !, ?) are not separate PokeAPI
    "varieties" (only base "unown" is), so they can't be resolved through the
    normal /pokemon index lookup at all -- they're modeled as pokemon-forms
    with their own special sprite filename scheme instead:
      A (the default form)       -> {dex}.png
      B-Z                        -> {dex}-{letter}.png
      !                          -> {dex}-exclamation.png
      ?                          -> {dex}-question.png
    Returns the string to use as the "id" in the sprite URL templates (which
    format(id=...) into the URL), or None if letter isn't a recognized Unown
    form label.
    """
    letter = (letter or "").strip().lower()
    if letter in ("", "a"):
        return str(dex)
    if letter == "!":
        return f"{dex}-exclamation"
    if letter == "?":
        return f"{dex}-question"
    if len(letter) == 1 and letter.isalpha():
        return f"{dex}-{letter}"
    return None


def resolve(dex, name, form, index):
    base = name_slug(name)
    tried = []

    clean_form = clean_form_label(form)

    if base == "unown" and clean_form:
        sprite_id = unown_sprite_id(dex, clean_form)
        if sprite_id:
            return sprite_id, f"unown-{clean_form.lower()}", "unown_letter"

    override_key = (str(name).strip().lower(), clean_form.lower())
    override_slug = SPECIES_FORM_OVERRIDES.get(override_key)
    if override_slug:
        tried.append(override_slug)
        if override_slug in index:
            return index[override_slug], override_slug, "species_form_override"

    if form:
        for suffix in form_candidates(form):
            if not suffix:
                continue
            candidate = f"{base}-{suffix}"
            tried.append(candidate)
            if candidate in index:
                return index[candidate], candidate, "form_match"

    if base in index:
        return index[base], base, ("base_fallback" if form else "base_match")

    tried.append(f"(dex #{dex})")
    if dex in index.values():
        return dex, str(dex), "dex_number_fallback"

    return None, None, "unmatched"


SPRITE_URL_TEMPLATES = [
    "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/shiny/{id}.png",
    "https://cdn.jsdelivr.net/gh/PokeAPI/sprites/sprites/pokemon/shiny/{id}.png",
]

FEMALE_SPRITE_URL_TEMPLATES = [
    "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/shiny/female/{id}.png",
    "https://cdn.jsdelivr.net/gh/PokeAPI/sprites/sprites/pokemon/shiny/female/{id}.png",
]


def download_sprite(poke_id, dest_path, templates=None, quiet=False):
    templates = templates or SPRITE_URL_TEMPLATES
    last_err = None
    for template in templates:
        url = template.format(id=poke_id)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; living-dex-sprite-downloader/1.0)"})
            with urllib.request.urlopen(req, timeout=20) as resp:
                content = resp.read()
            if len(content) < 100:
                raise ValueError("response too small, likely not a real image")
            with open(dest_path, "wb") as f:
                f.write(content)
            return True
        except Exception as e:
            last_err = e
            continue
    if not quiet:
        print(f"    ! failed to download id {poke_id}: {last_err}")
    return False


def download_female_sprites(index, out_dir):
    saved = 0
    skipped_existing = 0
    no_female_art = []
    unmatched = []

    print(f"\nChecking {len(FEMALE_COMBOS)} female-variant entries...\n")

    for i, (dex, name, form) in enumerate(FEMALE_COMBOS, start=1):
        poke_id, matched_slug, status = resolve(dex, name, form, index)

        clean_form = clean_form_label(form)
        fname_parts = [f"{dex:04d}", filename_piece(name)]
        if clean_form:
            fname_parts.append(filename_piece(clean_form))
        fname_parts.append("female")
        filename = "_".join(fname_parts) + ".png"
        dest_path = os.path.join(out_dir, filename)

        if status == "unmatched":
            unmatched.append((dex, name, form))
            print(f"[{i}/{len(FEMALE_COMBOS)}] UNMATCHED: #{dex} {name} ({form or 'no form'}) -- no slug found, skipped")
            continue

        if os.path.exists(dest_path):
            skipped_existing += 1
            continue

        ok = download_sprite(poke_id, dest_path, templates=FEMALE_SPRITE_URL_TEMPLATES, quiet=True)
        if ok:
            saved += 1
            print(f"[{i}/{len(FEMALE_COMBOS)}] saved {filename}")
        else:
            no_female_art.append((dex, name, form))
            print(f"[{i}/{len(FEMALE_COMBOS)}] no distinct female sprite upstream for #{dex} {name} ({form or 'no form'}) -- will keep using default sprite")
        time.sleep(0.05)

    print("\n" + "=" * 60)
    print(f"Female sprites: {saved} new saved, {skipped_existing} already existed, "
          f"{len(no_female_art)} had no distinct female art, {len(unmatched)} unmatched.")
    if unmatched:
        for dex, name, form in unmatched:
            print(f"  UNMATCHED #{dex:04d} {name} ({form or 'no form'})")


def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "shiny_sprites"
    os.makedirs(out_dir, exist_ok=True)

    index = fetch_pokeapi_index()

    total = len(COMBOS)
    saved = 0
    skipped_existing = 0
    fallback_used = []
    unmatched = []

    print(f"\nProcessing {total} unique dex/name/form combinations...\n")

    for i, (dex, name, form) in enumerate(COMBOS, start=1):
        poke_id, matched_slug, status = resolve(dex, name, form, index)

        clean_form = clean_form_label(form)
        fname_parts = [f"{dex:04d}", filename_piece(name)]
        if clean_form:
            fname_parts.append(filename_piece(clean_form))
        filename = "_".join(fname_parts) + ".png"
        dest_path = os.path.join(out_dir, filename)

        if status == "unmatched":
            unmatched.append((dex, name, form))
            print(f"[{i}/{total}] UNMATCHED: #{dex} {name} ({form or 'no form'}) -- no slug found, skipped")
            continue

        if status == "base_fallback":
            fallback_used.append((dex, name, form, matched_slug))

        force_key = (dex, str(name).strip().lower(), clean_form.lower())
        if force_key in FORCE_REDOWNLOAD and os.path.exists(dest_path):
            try:
                os.remove(dest_path)
                print(f"[{i}/{total}] removing previously-wrong sprite for #{dex} {name} ({clean_form}) -- will re-download")
            except OSError:
                pass

        if os.path.exists(dest_path):
            skipped_existing += 1
            continue

        ok = download_sprite(poke_id, dest_path)
        if ok:
            saved += 1
            tag = "" if status == "form_match" else f"  [{status}: used '{matched_slug}']"
            print(f"[{i}/{total}] saved {filename}{tag}")
        time.sleep(0.05)

    print("\n" + "=" * 60)
    print(f"Done. {saved} new sprites saved, {skipped_existing} already existed, "
          f"{len(unmatched)} unmatched, out of {total} total.")
    print(f"Saved to: {os.path.abspath(out_dir)}")

    if fallback_used:
        print(f"\n{len(fallback_used)} entries had a form but no form-specific sprite was found "
              f"(used the base species sprite instead):")
        for dex, name, form, slug in fallback_used[:40]:
            print(f"  #{dex:04d} {name} ({form}) -> used '{slug}'")
        if len(fallback_used) > 40:
            print(f"  ... and {len(fallback_used) - 40} more")

    if unmatched:
        print(f"\n{len(unmatched)} entries could not be matched to any PokeAPI sprite at all:")
        for dex, name, form in unmatched:
            print(f"  #{dex:04d} {name} ({form or 'no form'})")

    download_female_sprites(index, out_dir)


if __name__ == "__main__":
    main()
