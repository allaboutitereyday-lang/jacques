"""Writes scripts/attacks/nspecial.gml, fspecial, uspecial and dspecial. Ground and air share one sprite (AG_CATEGORY 2,
as Kiryu does). Positions are game pixels from the origin, from build_specials.py's printed tips and the blood FX extents.
The charge, the projectile and the counter live in attack_update.gml. Numbers are first guesses: tune after playtesting."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from gen_tilts import window, hitbox, ROOT


def proj(atk, n, sprite, speed, life):
    """Projectile fields for hitbox n (HG_HITBOX_TYPE 2); spawned by create_hitbox in attack_update.gml (HG_WINDOW 0)."""
    return '\n'.join([f'set_hitbox_value({atk}, {n}, HG_HITBOX_TYPE, 2);', f'set_hitbox_value({atk}, {n}, HG_WINDOW, 0);',
                      f'set_hitbox_value({atk}, {n}, HG_LIFETIME, {life});',
                      f'set_hitbox_value({atk}, {n}, HG_PROJECTILE_SPRITE, sprite_get("{sprite}"));',
                      f'set_hitbox_value({atk}, {n}, HG_PROJECTILE_MASK, -1);',
                      f'set_hitbox_value({atk}, {n}, HG_PROJECTILE_ANIM_SPEED, 0.3);',
                      f'set_hitbox_value({atk}, {n}, HG_PROJECTILE_HSPEED, {speed});',
                      f'set_hitbox_value({atk}, {n}, HG_PROJECTILE_VSPEED, 0);',
                      f'set_hitbox_value({atk}, {n}, HG_PROJECTILE_GRAVITY, 0);',
                      f'set_hitbox_value({atk}, {n}, HG_PROJECTILE_WALL_BEHAVIOR, 1);',
                      f'set_hitbox_value({atk}, {n}, HG_PROJECTILE_GROUND_BEHAVIOR, 1);',
                      f'set_hitbox_value({atk}, {n}, HG_PROJECTILE_ENEMY_BEHAVIOR, 0);',
                      f'set_hitbox_value({atk}, {n}, HG_PROJECTILE_PARRY_STUN, 1);',
                      f'set_hitbox_value({atk}, {n}, HG_PROJECTILE_IS_TRANSCENDENT, 0);'])


def speed(n, kind, t, v):
    return [f'set_window_value(atk, {n}, AG_WINDOW_{kind}SPEED_TYPE, {t});', f'set_window_value(atk, {n}, AG_WINDOW_{kind}SPEED, {v});']


MOVES = {
    'nspecial': ('AT_NSPECIAL', 'NSpecial (blood bolt): blade cocked over the shoulder while a bead of blood swells on the point, then '
                 'whipped forward and the bead flies as a bolt. Hold special to charge (window 2); 24+ frames throws the big bolt.', [
        ((8, 2, 0), []),                                      # 1 blade up, over the shoulder (frames 1-2)
        ((40, 2, 2), []),                                     # 2 charge: the bead swells (3-4, looped; released early by attack_update)
        ((4, 1, 4, 'sfx_swipe_medium1', 0), []),              # 3 whips forward (5)
        ((4, 1, 5), []),                                      # 4 the bolt leaves the point (6): attack_update spawns it
        ((16, 4, 6), []),                                     # 5 recover (7-10)
    ], [
        ('bolt', 0, 36, 0, 0, 22, 14, 0, 2, 5, 40, 5.5, 0.4, 5, 0.4, 1, 'sfx_blow_medium1'),
        ('bolt, charged', 0, 36, 0, 0, 30, 22, 0, 2, 9, 40, 7, 0.6, 8, 0.6, 1, 'sfx_blow_heavy1'),
    ], {1: ('nspecial_proj', 9, 36), 2: ('nspecial_proj_big', 8, 36)}, []),

    'fspecial': ('AT_FSPECIAL', 'FSpecial (blood whip): the blood on the blade lashes out as a long whip and coils back. '
                 'The end of the whip is the tipper.', [
        ((10, 3, 0), []),                                     # 1 blade up, cocked, blood gathering (frames 1-3)
        ((3, 1, 3, 'sfx_swipe_heavy1', 0), []),               # 2 brings it down (4)
        ((8, 3, 4), []),                                      # 3 the whip lashes out to full reach (5-7): hits
        ((18, 4, 7), []),                                     # 4 coils back, recover (8-11)
    ], [
        ('blade', 3, 8, 70, -46, 52, 16, 2, 1, 5, 50, 5.5, 0.4, 5, 0.4, 1, 'sfx_blow_weak1'),
        ('whip, half out', 3, 3, 122, -46, 56, 20, 2, 2, 6, 45, 6, 0.5, 6, 0.5, 1, 'sfx_blow_medium2'),
        ('whip, full reach', 3, 5, 140, -46, 88, 22, 2, 2, 6, 45, 6, 0.5, 6, 0.5, 1, 'sfx_blow_medium2', 3),
        ('whip end (tipper)', 3, 5, 184, -50, 30, 30, 0, 3, 10, 40, 7.5, 0.8, 9, 0.8, 1, 'sfx_blow_heavy1', 3),
    ], {}, []),

    'uspecial': ('AT_USPECIAL', 'USpecial (crimson corkscrew): a rising thrust straight up, a ribbon of blood spiralling round him; '
                 'it hits several times on the way up and the point bursts at the top. Pratfall after.', [
        ((6, 2, 0), []),                                      # 1 crouches, blood gathers (frames 1-2)
        ((3, 1, 2, 'sfx_swipe_heavy2', 0), speed(2, 'V', 2, -5)),   # 2 launches (3)
        ((16, 4, 3), speed(3, 'V', 1, -8)),                   # 3 the corkscrew (4-7): rises, hits four times
        ((6, 2, 7), speed(4, 'V', 2, -3)),                    # 4 the point bursts (8-9): finisher
        ((14, 1, 9), ['set_window_value(atk, 5, AG_WINDOW_TYPE, 7);']),   # 5 spent: pratfall (10)
    ], [
        ('launch', 2, 3, 8, -78, 60, 110, 2, 2, 3, 85, 6, 0, 4, 0, 1, 'sfx_blow_weak1'),
        ('corkscrew 1', 3, 3, 4, -74, 64, 124, 0, 2, 2, 90, 5.5, 0, 3, 0, 2, 'sfx_blow_weak2'),
        ('corkscrew 2', 3, 3, 4, -74, 64, 124, 0, 2, 2, 90, 5.5, 0, 3, 0, 3, 'sfx_blow_weak2', 4),
        ('corkscrew 3', 3, 3, 4, -74, 64, 124, 0, 2, 2, 90, 5.5, 0, 3, 0, 4, 'sfx_blow_weak2', 8),
        ('corkscrew 4', 3, 3, 4, -74, 64, 124, 0, 2, 2, 90, 5.5, 0, 3, 0, 5, 'sfx_blow_weak2', 12),
        ('burst at the point (tipper)', 4, 4, 12, -176, 52, 56, 0, 3, 7, 80, 8, 0.85, 9, 0.8, 6, 'sfx_blow_heavy1'),
        ('blade', 4, 4, 12, -120, 26, 64, 2, 2, 5, 80, 7, 0.7, 7, 0.6, 6, 'sfx_blow_medium1'),
    ], {}, ['set_attack_value(atk, AG_OFF_LEDGE, 1);']),

    'dspecial': ('AT_DSPECIAL', 'DSpecial (blood ward): draws a ring of blood in the air in front of him. A blow landing on him while '
                 'the ring is up (window 2) is caught (attack_update.gml) and the ring bursts out into thorns.', [
        ((6, 2, 0), []),                                      # 1 the point draws the ring (frames 1-2)
        ((16, 2, 2), []),                                     # 2 the ward: counter window (3-4, looped)
        ((14, 2, 4), []),                                     # 3 nothing came: it runs down (5-6); attack_update ends the move here
        ((6, 1, 6, 'sfx_parry_success', 0), []),              # 4 caught (7)
        ((8, 2, 7, 'sfx_swipe_heavy1', 0), []),               # 5 the ring bursts into thorns (8-9): hits
        ((14, 2, 9), []),                                     # 6 recover (10-11)
    ], [
        ('thorns burst', 5, 4, 60, -50, 88, 120, 0, 3, 11, 45, 8, 0.9, 10, 0.9, 1, 'sfx_blow_heavy2'),
    ], {}, []),
}

for name, (atk, doc, wins, hbs, projs, extra) in MOVES.items():
    out = [f'// Jacques - {doc}', '// Generated by tools/gen_specials.py; edit the table there.', f'var atk = {atk};', '',
           'set_attack_value(atk, AG_CATEGORY, 2);', f'set_attack_value(atk, AG_SPRITE, sprite_get("{name}"));',
           f'set_attack_value(atk, AG_HURTBOX_SPRITE, sprite_get("{name}_hurt"));', f'set_attack_value(atk, AG_NUM_WINDOWS, {len(wins)});'] + extra + ['']
    for n, (w, more) in enumerate(wins, 1):
        out += [window('atk', n, *w)] + more + ['']
    out += [f'set_num_hitboxes(atk, {len(hbs)});', '']
    for n, h in enumerate(hbs, 1):
        out.append(hitbox('atk', n, *h))
        if n in projs: out.append(proj('atk', n, *projs[n]))
        out.append('')
    open(os.path.join(ROOT, 'scripts', 'attacks', f'{name}.gml'), 'w', newline='\n').write('\n'.join(out))
    print(name, len(wins), 'windows,', len(hbs), 'hitboxes,', sum(w[0][1] for w in wins), 'anim frames')
