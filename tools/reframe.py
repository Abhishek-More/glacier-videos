"""Shots whose subject would sit behind the caption: (zoom, pixels moved up). Used by cool_render.py and each finish.py."""
SHOTS = {
    'dab': {}, 'skip': {}, 'down': {},
    'rock': {'gap': (.88, 120), 'push': (1, 110), 'arms': (.88, 130)},
    'cut': {'loose': (.75, 0), 'steep': (.78, 0), 'fly': (.8, 190), 'away': (.85, 160), 'swing': (.78, 170), 'round': (.78, 170), 'drag': (1, 170), 'toes': (1, 170), 'reach': (.85, 110), 'end': (.85, 110)},
    'heel': {'heel': (1, 150), 'rest': (1, 180), 'tug': (1, 150), 'find': (1, 150), 'catch': (1, 200), 'set': (1, 150), 'keep': (1, 150)},
    'catch': {'until': (1, 70), 'touch': (1, 150), 'fault': (1, 150), 'land': (.85, 150)},
    'momentum': {'foot': (1, 230), 'cross': (1, 230), 'rewind': (1, 150)},
    'middle': {},
    'blow': {'look': (.8, 160), 'letland': (.8, 180), 'moves': (.82, 330), 'drop': (.85, 150), 'hit': (1, 120)},
    'server': {'track': (.9, 250), 'return': (.85, 170), 'play': (.88, 140)},
    'paddle': {'pick': (.74, 190), 'grab': (.78, 160), 'drop': (.8, 180), 'away': (1, 150), 'one': (.85, 120), 'swing': (.85, 120)},
    'slow': {'nine': (.78, 150), 'tech': (.85, 180), 'back': (.9, 170)},
    'late': {'hook': (.76, 175), 'profile': (.78, 140), 'ways': (.75, 165), 'mine': (1, 200), 'self': (.74, 165), 'need': (1, 120), 'disagree': (.74, 165)},
    'hat': {'hook': (1, 200), 'stare': (.75, 160), 'shoes': (1, 200), 'capdown': (1, 240), 'right': (.84, 190)},
}
POINTS = {'hips', 'feet', 'target', 'goal', 'hand', 'right', 'heel', 'hook', 'toe', 'hip', 'knee', 'wall', 'ball', 'route', 'land', 'drift',
          'heads', 'trail', 'arrows', 'breath', 'face', 'mark', 'head', 'paddle', 'you', 'foe', 'cap', 'arrow'}


def shift(rows, name):
    """Move the tracked overlay points with the picture."""
    for r in rows:
        zoom, up = SHOTS.get(name, {}).get(r.get('shot', r.get('view')), (1, 0))
        if (zoom, up) == (1, 0):
            continue

        def move(v):
            if isinstance(v[0], list):
                return [move(q) if isinstance(q, list) else q for q in v]
            return [round(540 + (v[0] - 540) * zoom), round(960 + (v[1] - 960) * zoom - up), *v[2:]]
        for k in POINTS & r.keys():
            if isinstance(r[k], list) and r[k]:
                r[k] = move(r[k])
        if 'face' in r:
            r['face'][2] = round(r['face'][2] * zoom)
        if 'size' in r:
            r['size'] = round(r['size'] * zoom)
    return rows
