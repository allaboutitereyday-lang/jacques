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
    'nspecial': ('AT_NSPECIAL', 'NSpecial (combo slash, after Marth; route idea from TheMH06\'s Workshop Roy): four swings. '
                 'Press special (or attack) again during a swing or its ending to chain the next; the stick picks it: up, '
                 'forward (none) or down. Hit 1 is a rising cut; hit 2 high cut / cut down / low stab; hit 3 over the top / '
                 'chest sweep / floor sweep; hit 4 launcher / lunge tipper / stab flurry. Under Bloodlust the lunge flings the '
                 'blood bolt off the point. Each window is startup / active / ending (windows 3k+1 / 3k+2 / 3k+3 for hits 1-3); '
                 'the routing lives in attack_update.gml.', [
        ((6, 1, 0, 'sfx_swipe_weak1', 4), speed(1, 'H', 2, 3)),                # 1 hit 1: wind, blade low (frame 1)
        ((3, 1, 1), []),                                      # 2 rising cut (2): hit
        ((14, 1, 2, None, 0, True), []),                                     # 3 ending (3): chain from here
        ((5, 1, 3, 'sfx_swipe_weak2', 3), speed(4, 'H', 2, 3)),                # 4 2 up: wind (4)
        ((3, 1, 4), []),                                      # 5 high cut (5): hit
        ((14, 1, 5, None, 0, True), []),                                     # 6 ending (6)
        ((5, 1, 6, 'sfx_swipe_weak2', 3), speed(7, 'H', 2, 3)),                # 7 2 fwd: blade raised (7)
        ((3, 1, 7), []),                                      # 8 cut down (8): hit
        ((14, 1, 8, None, 0, True), []),                                     # 9 ending (9)
        ((5, 1, 9, 'sfx_swipe_weak1', 3), speed(10, 'H', 2, 3)),                # 10 2 down: chamber (10)
        ((3, 1, 10), []),                                     # 11 low stab (11): hit
        ((14, 1, 11, None, 0, True), []),                                    # 12 ending (12)
        ((5, 1, 12, 'sfx_swipe_medium1', 3), speed(13, 'H', 2, 3)),             # 13 3 up: blade forward (13)
        ((3, 1, 13), []),                                     # 14 over the top (14): hit
        ((16, 1, 14, None, 0, True), []),                                    # 15 ending (15)
        ((5, 1, 15, 'sfx_swipe_medium1', 3), speed(16, 'H', 2, 3)),             # 16 3 fwd: cocked (16)
        ((3, 1, 16), []),                                     # 17 chest sweep (17): hit
        ((16, 1, 17, None, 0, True), []),                                    # 18 ending (18)
        ((5, 1, 18, 'sfx_swipe_medium1', 3), speed(19, 'H', 2, 3)),             # 19 3 down: crouched, cocked (19)
        ((3, 1, 19), []),                                     # 20 floor sweep (20): hit
        ((16, 1, 20, None, 0, True), []),                                    # 21 ending (21)
        ((7, 1, 21, 'sfx_swipe_heavy1', 5), speed(22, 'H', 2, 3)),              # 22 4 up: crouch, blade low (22)
        ((6, 2, 22), []),                                     # 23 launcher (23-24): hit
        ((20, 2, 24, None, 0, True), []),                                    # 24 recover (25-26); attack_update ends the move
        ((8, 1, 26, 'sfx_swipe_heavy2', 6), []),              # 25 4 fwd: drawn back (27)
        ((4, 1, 27), speed(26, 'H', 2, 6)),                   # 26 lunge (28): hit, the tipper; Bloodlust: the bolt
        ((22, 3, 28, None, 0, True), []),                                    # 27 hold, recover (29-31); attack_update ends the move
        ((6, 1, 31, 'sfx_swipe_medium2', 4), speed(28, 'H', 2, 2)),             # 28 4 down: chamber (32)
        ((16, 4, 32), []),                                    # 29 stab flurry (33-36): four hits
        ((18, 2, 36, None, 0, True), []),                                    # 30 recover (37-38)
    ], [
        ('blade', 2, 3, 64, -54, 64, 88, 2, 2, 3, 65, 3.5, 0.05, 5, 0.1, 1, 'sfx_blow_weak1'),
        ('tipper', 2, 3, 86, -80, 28, 28, 0, 3, 4, 65, 4, 0.05, 6, 0.1, 1, 'sfx_blow_medium1'),
        ('blade', 5, 3, 58, -82, 80, 104, 2, 2, 3, 65, 3.5, 0.05, 5, 0.1, 2, 'sfx_blow_weak1'),
        ('tipper', 5, 3, 38, -122, 28, 28, 0, 3, 4, 65, 4, 0.05, 6, 0.1, 2, 'sfx_blow_medium1'),
        ('blade', 8, 3, 64, -62, 64, 104, 2, 2, 3, 65, 3.5, 0.05, 5, 0.1, 2, 'sfx_blow_weak1'),
        ('tipper', 8, 3, 88, -16, 28, 28, 0, 3, 4, 65, 4, 0.05, 6, 0.1, 2, 'sfx_blow_medium1'),
        ('blade', 11, 3, 64, -20, 56, 18, 2, 2, 3, 65, 3.5, 0.05, 5, 0.1, 2, 'sfx_blow_weak1'),
        ('tipper', 11, 3, 92, -12, 28, 24, 0, 3, 4, 65, 4, 0.05, 6, 0.1, 2, 'sfx_blow_medium1'),
        ('blade', 14, 3, 24, -100, 120, 72, 2, 2, 3, 65, 3.5, 0.05, 5, 0.1, 3, 'sfx_blow_weak2'),
        ('tipper', 14, 3, -16, -122, 30, 30, 0, 3, 4, 65, 4, 0.05, 6, 0.1, 3, 'sfx_blow_medium1'),
        ('blade', 17, 3, 60, -48, 84, 24, 2, 2, 3, 65, 3.5, 0.05, 5, 0.1, 3, 'sfx_blow_weak2'),
        ('tipper', 17, 3, 96, -50, 26, 26, 0, 3, 4, 65, 4, 0.05, 6, 0.1, 3, 'sfx_blow_medium1'),
        ('blade', 20, 3, 60, -24, 88, 44, 2, 2, 3, 65, 3.5, 0.05, 5, 0.1, 3, 'sfx_blow_weak2'),
        ('tipper', 20, 3, 94, -10, 26, 24, 0, 3, 4, 65, 4, 0.05, 6, 0.1, 3, 'sfx_blow_medium1'),
        ('blade: rising from low in front', 23, 2, 84, -40, 56, 60, 2, 2, 5, 88, 7.5, 0.75, 7, 0.6, 4, 'sfx_blow_medium2'),
        ('blade', 23, 4, 44, -88, 96, 104, 2, 2, 5, 88, 7.5, 0.75, 7, 0.6, 4, 'sfx_blow_medium2'),
        ('tipper', 23, 4, 8, -128, 32, 32, 0, 3, 6, 90, 8, 0.9, 9, 0.8, 4, 'sfx_blow_heavy1'),
        ('blade', 26, 3, 66, -46, 64, 34, 2, 2, 4, 40, 6.5, 0.6, 6, 0.5, 4, 'sfx_blow_medium1'),
        ('tipper', 26, 3, 98, -42, 30, 30, 0, 3, 7, 40, 7.5, 0.95, 10, 1.0, 4, 'sfx_blow_heavy2'),
        ('stab', 29, 3, 64, -20, 80, 48, 2, 2, 1, 70, 3, 0, 3, 0, 5, 'sfx_blow_weak1'),
        ('stab', 29, 3, 66, -26, 80, 48, 2, 2, 1, 70, 3, 0, 3, 0, 6, 'sfx_blow_weak1', 4),
        ('stab', 29, 3, 64, -18, 80, 48, 2, 2, 1, 70, 3, 0, 3, 0, 7, 'sfx_blow_weak1', 8),
        ('last stab: blade', 29, 3, 62, -20, 72, 44, 2, 2, 3, 40, 6.5, 0.6, 6, 0.5, 8, 'sfx_blow_medium1', 12),
        ('last stab: tipper', 29, 3, 94, -16, 28, 28, 0, 3, 4, 40, 7, 0.75, 8, 0.7, 8, 'sfx_blow_heavy1', 12),
        ('blood bolt (Bloodlust)', 0, 36, 0, 0, 36, 26, 0, 2, 6, 40, 7, 0.6, 8, 0.6, 9, 'sfx_blow_heavy1'),
    ], {25: ('nspecial_proj_big', 9, 36)}, []),

    'fspecial': ('AT_FSPECIAL', 'FSpecial (blood whip): the blood on the blade lashes out as a long whip and coils back. '
                 'The end of the whip is the tipper.', [
        ((9, 4, 0), []),                                      # 1 blade up, cocked, blood gathering, leans back (frames 1-4)
        ((3, 1, 4, 'sfx_swipe_heavy1', 0), []),               # 2 the swing (5)
        ((10, 4, 5), []),                                     # 3 the whip unfurls, cracks at full reach (6-9): hits
        ((20, 5, 9, None, 0, True), []),                      # 4 snaps back, coils, recover (10-14); whifflag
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

# NSpecial hits 1-3 and the flurry stabs: longer hitstun and less DI / SDI, so the chain is a true combo at low-mid percent
# (tools/sim_nspecial.py checks every route). Hitbox numbers, 1-based.
COMBO = dict(HG_HITSTUN_MULTIPLIER=1.45, HG_DRIFT_MULTIPLIER=0.35, HG_SDI_MULTIPLIER=0.5)
HB_EXTRA = {'nspecial': {**{n: COMBO for n in range(1, 15)}, **{n: dict(COMBO, HG_HITSTUN_MULTIPLIER=1.5) for n in (20, 21, 22)}}}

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
        out += [f'set_hitbox_value(atk, {n}, {k}, {v});' for k, v in HB_EXTRA.get(name, {}).get(n, {}).items()]
        if n in projs: out += [proj('atk', n, *projs[n]), f'set_hitbox_value(atk, {n}, HG_PROJECTILE_DESTROY_EFFECT, splash);']
        out.append('')
    open(os.path.join(ROOT, 'scripts', 'attacks', f'{name}.gml'), 'w', newline='\n').write('\n'.join(out))
    print(name, len(wins), 'windows,', len(hbs), 'hitboxes,', sum(w[0][1] for w in wins), 'anim frames')
