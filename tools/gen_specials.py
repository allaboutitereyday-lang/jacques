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
        ((9, 3, 0), []),                                      # 1 blade up, back over the shoulder, cocked (frames 1-3)
        ((40, 2, 3), []),                                     # 2 charge: the bead swells, blood swirls round it (4-5, looped; released early by attack_update)
        ((7, 2, 5, 'sfx_swipe_medium1', 4), []),              # 3 leans back, then the swing (6-7)
        ((4, 1, 7), []),                                      # 4 the bolt tears off the point (8): attack_update spawns it
        ((20, 5, 8), []),                                     # 5 follow-through, recover (9-13)
    ], [
        ('bolt', 0, 36, 0, 0, 26, 16, 0, 2, 5, 40, 5.5, 0.4, 5, 0.4, 1, 'sfx_blow_medium1'),
        ('bolt, charged', 0, 36, 0, 0, 36, 26, 0, 2, 9, 40, 7, 0.6, 8, 0.6, 1, 'sfx_blow_heavy1'),
    ], {1: ('nspecial_proj', 9, 36), 2: ('nspecial_proj_big', 8, 36)}, []),

    'fspecial': ('AT_FSPECIAL', 'FSpecial (blood whip): the blood on the blade lashes out as a long whip and coils back. '
                 'The end of the whip is the tipper.', [
        ((12, 4, 0), []),                                     # 1 blade up, cocked, blood gathering, leans back (frames 1-4)
        ((3, 1, 4, 'sfx_swipe_heavy1', 0), []),               # 2 the swing (5)
        ((10, 4, 5), []),                                     # 3 the whip unfurls, cracks at full reach (6-9): hits
        ((20, 5, 9), []),                                     # 4 snaps back, coils, recover (10-14)
    ], [
        ('blade', 3, 10, 70, -46, 52, 16, 2, 1, 5, 50, 5.5, 0.4, 5, 0.4, 1, 'sfx_blow_weak1'),
        ('whip unfurling', 3, 2, 112, -46, 36, 18, 2, 2, 6, 45, 6, 0.5, 6, 0.5, 1, 'sfx_blow_medium2'),
        ('whip, half out', 3, 3, 128, -46, 64, 20, 2, 2, 6, 45, 6, 0.5, 6, 0.5, 1, 'sfx_blow_medium2', 2),
        ('whip, full reach', 3, 5, 140, -46, 88, 22, 2, 2, 6, 45, 6, 0.5, 6, 0.5, 1, 'sfx_blow_medium2', 5),
        ('whip end: the crack (tipper)', 3, 5, 184, -50, 30, 30, 0, 3, 10, 40, 7.5, 0.8, 9, 0.8, 1, 'sfx_blow_heavy1', 5),
    ], {}, []),

    'uspecial': ('AT_USPECIAL', 'USpecial (crimson corkscrew): a rising thrust straight up, a ribbon of blood spiralling round him; '
                 'it hits several times on the way up and the point bursts at the top. Pratfall after.', [
        ((6, 2, 0), []),                                      # 1 crouches, blood gathers (frames 1-2)
        ((3, 1, 2, 'sfx_swipe_heavy2', 0), speed(2, 'V', 2, -5)),   # 2 launches (3)
        ((16, 4, 3), speed(3, 'V', 1, -8)),                   # 3 the corkscrew (4-7): rises, hits four times
        ((9, 3, 7), speed(4, 'V', 2, -3)),                    # 4 the point bursts, rains back down (8-10): finisher
        ((14, 2, 10), ['set_window_value(atk, 5, AG_WINDOW_TYPE, 7);']),  # 5 spent: pratfall (11-12)
    ], [
        ('launch', 2, 3, 8, -78, 60, 110, 2, 2, 3, 85, 6, 0, 4, 0, 1, 'sfx_blow_weak1'),
        ('corkscrew 1', 3, 3, 4, -74, 64, 124, 0, 2, 2, 90, 5.5, 0, 3, 0, 2, 'sfx_blow_weak2'),
        ('corkscrew 2', 3, 3, 4, -74, 64, 124, 0, 2, 2, 90, 5.5, 0, 3, 0, 3, 'sfx_blow_weak2', 4),
        ('corkscrew 3', 3, 3, 4, -74, 64, 124, 0, 2, 2, 90, 5.5, 0, 3, 0, 4, 'sfx_blow_weak2', 8),
        ('corkscrew 4', 3, 3, 4, -74, 64, 124, 0, 2, 2, 90, 5.5, 0, 3, 0, 5, 'sfx_blow_weak2', 12),
        ('burst at the point (tipper)', 4, 4, 12, -176, 52, 56, 0, 3, 7, 80, 8, 0.85, 9, 0.8, 6, 'sfx_blow_heavy1'),
        ('blade', 4, 4, 12, -120, 26, 64, 2, 2, 5, 80, 7, 0.7, 7, 0.6, 6, 'sfx_blow_medium1'),
    ], {}, ['set_attack_value(atk, AG_OFF_LEDGE, 1);']),

    'dspecial': ('AT_DSPECIAL', 'DSpecial (blood ward): paints a ring of blood in the air with the point, like a brush flourish, and holds it on the point. A blow landing on him while '
                 'the ring is up (window 2) is caught (attack_update.gml) and the ring bursts out into thorns.', [
        ((4, 1, 0), []),                                      # 1 the point touches down at the top of the ring (frame 1)
        ((24, 8, 1), []),                                     # 2 the ward: he paints the ring round with the point, slowly, then holds it
                                                              #   on the point (2-9). Counter: active all through the painting
        ((14, 2, 9), []),                                     # 3 nothing came: it runs down and falls apart (10-11); attack_update ends the move here
        ((6, 1, 11, 'sfx_parry_success', 0), []),             # 4 caught: the flash (12)
        ((9, 3, 12, 'sfx_swipe_heavy1', 0), []),              # 5 the ring bursts into thorns, a shockwave going out (13-15): hits
        ((15, 3, 15), []),                                    # 6 the thorns break into drops, recover (16-18)
    ], [
        ('thorns burst', 5, 5, 80, -42, 72, 124, 0, 3, 11, 45, 8, 0.9, 10, 0.9, 1, 'sfx_blow_heavy2'),
    ], {}, []),
}

for name, (atk, doc, wins, hbs, projs, extra) in MOVES.items():
    out = [f'// Jacques - {doc}', '// Generated by tools/gen_specials.py; edit the table there.', f'var atk = {atk};', '',
           'set_attack_value(atk, AG_CATEGORY, 2);', f'set_attack_value(atk, AG_SPRITE, sprite_get("{name}"));',
           f'set_attack_value(atk, AG_HURTBOX_SPRITE, sprite_get("{name}_hurt"));', f'set_attack_value(atk, AG_NUM_WINDOWS, {len(wins)});'] + extra + [
           'var splash = hit_fx_create(sprite_get("blood_splash"), 24);   // blood-splash hit effect (as Kiryu does his)', '']
    for n, (w, more) in enumerate(wins, 1):
        out += [window('atk', n, *w)] + more + ['']
    out += [f'set_num_hitboxes(atk, {len(hbs)});', '']
    for n, h in enumerate(hbs, 1):
        out.append(hitbox('atk', n, *h)); out.append(f'set_hitbox_value(atk, {n}, HG_VISUAL_EFFECT, splash);')
        if n in projs: out += [proj('atk', n, *projs[n]), f'set_hitbox_value(atk, {n}, HG_PROJECTILE_DESTROY_EFFECT, splash);']
        out.append('')
    open(os.path.join(ROOT, 'scripts', 'attacks', f'{name}.gml'), 'w', newline='\n').write('\n'.join(out))
    print(name, len(wins), 'windows,', len(hbs), 'hitboxes,', sum(w[0][1] for w in wins), 'anim frames')
