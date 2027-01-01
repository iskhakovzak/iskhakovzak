"""The name as keys: which key of the wall belongs to which letter."""
LETTERS = {
    "W": ["##......##"] * 4 + ["##..##..##"] * 5 + ["##########", ".###..###."],
    "S": [".######.", "########", "##....##", "##......", "###.....", ".######.", ".....###", "......##", "##....##", "########", ".######."],
    "_": ["........"] * 9 + ["########"] * 2,
    "Z": ["########", "########", "......##", ".....###", "....###.", "...###..", "..###...", ".###....", "###.....", "########", "########"],
    "R": ["#######.", "########", "##....##", "##....##", "##....##", "########", "#######.", "##..###.", "##...###", "##....##", "##....##"],
}


def cells(gap=2):
    """{(column, row): letter} and the width of the name; row 0 is the top of the letters."""
    out, x = {}, 0
    for letter in "WS_ZR":
        rows = LETTERS[letter]
        for r, row in enumerate(rows):
            for c, mark in enumerate(row):
                if mark == "#":
                    out[x + c, r] = letter
        x += len(rows[0]) + gap
    return out, x - gap
