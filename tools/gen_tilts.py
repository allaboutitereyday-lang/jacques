"""Writes scripts/attacks/ftilt.gml, utilt.gml and dtilt.gml. Hitbox positions come from build_tilts.py's printed tips
(game pixels from the origin, x forward, y up negative). Every hitbox of a move shares one group, so only one connects;
the tipper (point of the blade) has the higher priority. Numbers are first guesses: tune after playtesting."""
import os, math
ROOT = os.path.join(os.path.dirname(__file__), '..')
TIPPER = 80        # custom hitbox value: 1 on a tipper (Bloodlust fills faster from them: hit_player.gml)
BLOOD_EDGE = 81    # custom hitbox value: 1 on a blood-edge hitbox, which only exists while Bloodlust is full (hitbox_init.gml)
SHOULDER = (10, -50)   # game px from the origin: the blade's root, to find which way each tipper points


def window(atk, n, length, frames, start, sfx=None, sfx_frame=0, whiff=False):
    s = [f'set_window_value({atk}, {n}, AG_WINDOW_LENGTH, {length});',
         f'set_window_value({atk}, {n}, AG_WINDOW_ANIM_FRAMES, {frames});',
         f'set_window_value({atk}, {n}, AG_WINDOW_ANIM_FRAME_START, {start});']
    if sfx:
        s += [f'set_window_value({atk}, {n}, AG_WINDOW_HAS_SFX, 1);', f'set_window_value({atk}, {n}, AG_WINDOW_SFX, asset_get("{sfx}"));',
              f'set_window_value({atk}, {n}, AG_WINDOW_SFX_FRAME, {sfx_frame});']
    if whiff: s.append(f'set_window_value({atk}, {n}, AG_WINDOW_HAS_WHIFFLAG, 1);')
    return '\n'.join(s)


def hitbox(atk, n, note, win, life, x, y, w, h, shape, prio, dmg, ang, bkb, kbs, hp, hps, group, sfx, frame=0):
    v = [('HG_HITBOX_TYPE', 1), ('HG_WINDOW', win), ('HG_WINDOW_CREATION_FRAME', frame), ('HG_LIFETIME', life),
         ('HG_HITBOX_X', x), ('HG_HITBOX_Y', y), ('HG_WIDTH', w), ('HG_HEIGHT', h), ('HG_SHAPE', shape), ('HG_PRIORITY', prio),
         ('HG_DAMAGE', dmg), ('HG_ANGLE', ang), ('HG_BASE_KNOCKBACK', bkb), ('HG_KNOCKBACK_SCALING', kbs),
         ('HG_BASE_HITPAUSE', hp), ('HG_HITPAUSE_SCALING', hps), ('HG_HITBOX_GROUP', group)]
    if 'tipper' in note: v.append((TIPPER, 1))
    if note.startswith('blood edge'): v.append((BLOOD_EDGE, 1))
    return f'// {n}: {note}\n' + '\n'.join(f'set_hitbox_value({atk}, {n}, {k}, {val});' for k, val in v) + \
        f'\nset_hitbox_value({atk}, {n}, HG_HIT_SFX, asset_get("{sfx}"));'


def with_edges(hbs, reach=24):
    """Bloodlust's blood edge: past each tipper, a copy pushed further along the blade (away from the shoulder), since
    the blood coating the blade reaches past the point. Same group, window and numbers, so it only adds reach; it only
    exists while Bloodlust is full (hitbox_init.gml destroys it otherwise)."""
    out = list(hbs)
    for h in hbs:
        if 'tipper' not in h[0]: continue
        x, y = h[3], h[4]; dx, dy = x - SHOULDER[0], y - SHOULDER[1]; L = math.hypot(dx, dy) or 1
        out.append(('blood edge past the ' + h[0], h[1], h[2], x + round(dx / L * reach), y + round(dy / L * reach), *h[5:]))
    return out


MOVES = {
    'ftilt': ('AT_FTILT', 'Ftilt (coupé): blade raised high, a crescent cut down in front (hit 1), then it stops level as a thrust (hit 2, tipper on the point).', [
        (6, 4, 0, 'sfx_swipe_medium1', 4),      # 1 lift to the high guard, cut begins (frames 1-4)
        (2, 1, 4),                              # 2 the cut (frame 5): hit 1
        (4, 2, 5),                              # 3 cut follow-through, chamber (6-7)
        (3, 1, 7, 'sfx_swipe_medium2', 0),      # 4 the point (frame 8): hit 2
        (3, 1, 8),                              # 5 hold (9)
        (10, 3, 9, None, 0, True),              # 6 recover to en garde (10-12); whifflag
    ], [
        # hit 1 has fixed, small knockback so the point (hit 2) follows up
        ('hit 1: crescent cut in front', 2, 2, 62, -70, 72, 112, 1, 2, 3, 40, 3.5, 0, 5, 0, 1, 'sfx_blow_weak1'),
        ('hit 2: blade', 4, 3, 58, -42, 44, 16, 2, 2, 5, 40, 6, 0.4, 7, 0.4, 2, 'sfx_blow_medium1'),
        ('hit 2: tipper', 4, 3, 90, -42, 24, 24, 0, 3, 8, 40, 7, 0.7, 9, 0.8, 2, 'sfx_blow_heavy1'),
    ]),
    'utilt': ('AT_UTILT', 'Utilt (arc flourish): the point sweeps from low in front, over the head, to behind. Tipper at the top of the arc.', [
        (5, 2, 0, 'sfx_swipe_medium1', 2),      # 1 dip, point low (1-2)
        (3, 1, 2),                              # 2 rising from low in front (3): catches grounded foes
        (2, 1, 3),                              # 3 rising, high in front (4)
        (3, 1, 4),                              # 4 apex (5): tipper
        (2, 1, 5),                              # 5 over the head (6)
        (12, 5, 6, None, 0, True),              # 6 behind, carry, en garde (7-11); whifflag
    ], [
        # one hit per use (shared group); low knockback growth so it strings into itself and aerials
        ('low front, rising', 2, 3, 60, -46, 64, 84, 1, 2, 5, 85, 6.5, 0.35, 6, 0.3, 1, 'sfx_blow_medium1'),
        ('high front', 3, 2, 60, -72, 60, 100, 1, 2, 5, 85, 6.5, 0.35, 6, 0.3, 1, 'sfx_blow_medium1'),
        ('apex: blade', 4, 3, 14, -98, 22, 50, 1, 2, 6, 90, 6.5, 0.4, 7, 0.3, 1, 'sfx_blow_medium1'),
        ('apex: tipper', 4, 3, 18, -128, 30, 30, 0, 3, 8, 90, 7.5, 0.65, 9, 0.7, 1, 'sfx_blow_heavy1'),
        ('behind the head', 5, 2, -16, -102, 46, 50, 1, 2, 5, 100, 6.5, 0.35, 6, 0.3, 1, 'sfx_blow_medium1'),
    ]),
    'dtilt': ('AT_DTILT', 'Dtilt (low lunge): drops into a crouch and lunges the point along the floor at shin height. Tipper on the point.', [
        (4, 2, 0, 'sfx_swipe_weak1', 2),        # 1 drop, coil (1-2)
        (2, 1, 2),                              # 2 thrust (3): hit
        (3, 1, 3),                              # 3 hold (4)
        (8, 2, 4, None, 0, True),               # 4 retract to crouch (5-6); whifflag
    ], [
        # the blade pops them up to follow with utilt or an aerial; the tipper sends them away low
        ('blade', 2, 3, 62, -22, 44, 14, 2, 2, 4, 70, 5, 0.25, 5, 0.2, 1, 'sfx_blow_weak1'),
        ('tipper', 2, 3, 88, -18, 22, 22, 0, 3, 6, 35, 6, 0.45, 7, 0.5, 1, 'sfx_blow_medium1'),
    ]),
}

if __name__ == '__main__':
    for name, (atk, doc, wins, hbs) in MOVES.items():
        hbs = with_edges(hbs)
        out = [f'// Jacques - {doc}', '// Generated by tools/gen_tilts.py; edit the table there.', f'var atk = {atk};', '',
               'set_attack_value(atk, AG_CATEGORY, 0);', f'set_attack_value(atk, AG_SPRITE, sprite_get("{name}"));',
               f'set_attack_value(atk, AG_HURTBOX_SPRITE, sprite_get("{name}_hurt"));', f'set_attack_value(atk, AG_NUM_WINDOWS, {len(wins)});', '']
        for n, w in enumerate(wins, 1):
            out += [window('atk', n, *w), '']
        out += [f'set_num_hitboxes(atk, {len(hbs)});', '']
        for n, h in enumerate(hbs, 1):
            out += [hitbox('atk', n, *h), '']
        open(os.path.join(ROOT, 'scripts', 'attacks', f'{name}.gml'), 'w', newline='\n').write('\n'.join(out))
        print(name, len(wins), 'windows,', len(hbs), 'hitboxes')
