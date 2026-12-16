// Jacques - stats and state. Movement values start from Kiryu's (AnuraPixel), nudged toward a lighter, longer-legged fencer.
hurtbox_spr = sprite_get("hurtbox");            // rounded box sized to Jacques (tools/build_hurtboxes.py)
crouchbox_spr = sprite_get("hurtbox_crouch");
air_hurtbox_spr = -1;          // -1: use hurtbox_spr
hitstun_hurtbox_spr = -1;

char_height = 58;
knockback_adj = 1.0;                // a touch lighter than Kiryu (0.95)

idle_anim_speed = 0.14;
crouch_anim_speed = 0.1;
walk_anim_speed = 0.17;
dash_anim_speed = 0.26;
pratfall_anim_speed = 0.25;

// ground
walk_speed = 3.1;
walk_accel = 0.3;
walk_turn_time = 6;
initial_dash_time = 10;
initial_dash_speed = 7.4;
dash_speed = 6.2;
dash_turn_time = 10;
dash_turn_accel = 1.2;
dash_stop_time = 6;
dash_stop_percent = 0.35;
ground_friction = 0.45;
moonwalk_accel = 1.3;

// air
jump_start_time = 5;
jump_speed = 11;
short_hop_speed = 5.6;
djump_speed = 10;
leave_ground_max = 6.5;
max_jump_hsp = 6.5;
air_max_speed = 4.6;
jump_change = 3;
air_accel = 0.3;
prat_fall_accel = 0.9;
air_friction = 0.04;
max_djumps = 1;
double_jump_time = 32;
walljump_hsp = 6.5;
walljump_vsp = 9.5;
walljump_time = 32;
max_fall = 9.8;
fast_fall = 14;
gravity_speed = 0.56;
hitstun_grav = 0.5;

// landing
land_time = 4;
prat_land_time = 14;
wave_land_time = 9;
wave_land_adj = 1.4;
wave_friction = 0.12;

// crouch (3 frames: down, held, up)
crouch_startup_frames = 1;
crouch_active_frames = 1;
crouch_recovery_frames = 1;

// parry (7 frames)
dodge_startup_frames = 2;
dodge_active_frames = 2;
dodge_recovery_frames = 3;

// tech (4 frames) and tech roll
tech_active_frames = 3;
tech_recovery_frames = 1;
techroll_startup_frames = 2;
techroll_active_frames = 2;
techroll_recovery_frames = 2;
techroll_speed = 10;

// air dodge (7 frames: into bats, swarm, re-form)
air_dodge_startup_frames = 1;
air_dodge_active_frames = 3;
air_dodge_recovery_frames = 3;
air_dodge_speed = 7.8;

// rolls (9 forward, 8 back: bats)
roll_forward_startup_frames = 2;
roll_forward_active_frames = 4;
roll_forward_recovery_frames = 3;
roll_back_startup_frames = 2;
roll_back_active_frames = 4;
roll_back_recovery_frames = 2;
roll_forward_max = 10;
roll_backward_max = 10;

land_sound = asset_get("sfx_land_med");
landing_lag_sound = asset_get("sfx_land");
waveland_sound = asset_get("sfx_waveland_zet");
jump_sound = asset_get("sfx_jumpground");
djump_sound = asset_get("sfx_jumpair");
air_dodge_sound = asset_get("sfx_quick_dodge");

bubble_x = 0;
bubble_y = 8;

// jab flurry
jab_loops = 0;
jab_max_loops = 6;
jab_queued = false;    // true once a fresh attack press asks for the flurry
jab_cancel = -1;       // tilt the jab cancels into on hit (attack + direction), -1 for none
jab_cancel_back = false;

// Bloodlust (docs/KIT.md): fills as he lands hits, tippers twice as fast (hit_player.gml). Full, it runs for
// bloodlust_time frames, draining as it goes (update.gml): he moves faster, his normals hit harder and their tippers
// reach further (the blood edge: hitbox_init.gml), his outline pulses red and blood drips off him.
bloodlust = 0;              // the meter, 0-100
bloodlust_on = false;       // full and running
bloodlust_time = 480;       // 8 seconds
bloodlust_timer = 0;
bloodlust_idle = 0;         // frames since he last landed a hit: after 3 seconds the meter starts to drain
bloodlust_flash = 0;        // the HUD vial flashes when it fills
bloodlust_outlined = false;
bl_base = [walk_speed, initial_dash_speed, dash_speed, air_max_speed, air_accel, max_jump_hsp];
bl_boost = 1.12;            // movement while it runs
bl_splash = hit_fx_create(sprite_get("blood_splash"), 24);
bl_drip = hit_fx_create(sprite_get("bloodlust_drip"), 24);

// specials
nspec_big = false;      // NSpecial: charged long enough for the big bolt
ward_invince = false;   // DSpecial: the ward set his invincibility (so it clears it, and only it)
