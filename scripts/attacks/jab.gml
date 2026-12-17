// Jacques - Jab: one lunging thrust, then (hold or press attack again) a looping stab flurry, then a finishing thrust.
// Tippers: the point of the blade (hit 1 and the finisher) hits harder than the rest of the blade.
var atk = AT_JAB;

set_attack_value(atk, AG_CATEGORY, 2);
set_attack_value(atk, AG_SPRITE, sprite_get("jab"));
set_attack_value(atk, AG_HURTBOX_SPRITE, sprite_get("jab_hurt"));
set_attack_value(atk, AG_NUM_WINDOWS, 7);

set_window_value(atk, 1, AG_WINDOW_LENGTH, 3);   // startup 4 (rushdown pass, 2026-12-16)
set_window_value(atk, 1, AG_WINDOW_ANIM_FRAMES, 1);
set_window_value(atk, 1, AG_WINDOW_ANIM_FRAME_START, 0);
set_window_value(atk, 1, AG_WINDOW_HAS_SFX, 1);
set_window_value(atk, 1, AG_WINDOW_SFX, asset_get("sfx_swipe_weak2"));
set_window_value(atk, 1, AG_WINDOW_SFX_FRAME, 1);

set_window_value(atk, 2, AG_WINDOW_LENGTH, 3);
set_window_value(atk, 2, AG_WINDOW_ANIM_FRAMES, 1);
set_window_value(atk, 2, AG_WINDOW_ANIM_FRAME_START, 1);

set_window_value(atk, 3, AG_WINDOW_LENGTH, 8);
set_window_value(atk, 3, AG_WINDOW_ANIM_FRAMES, 1);
set_window_value(atk, 3, AG_WINDOW_ANIM_FRAME_START, 2);

set_window_value(atk, 4, AG_WINDOW_LENGTH, 12);
set_window_value(atk, 4, AG_WINDOW_ANIM_FRAMES, 4);
set_window_value(atk, 4, AG_WINDOW_ANIM_FRAME_START, 3);
set_window_value(atk, 4, AG_WINDOW_HAS_SFX, 1);
set_window_value(atk, 4, AG_WINDOW_SFX, asset_get("sfx_swipe_weak1"));
set_window_value(atk, 4, AG_WINDOW_SFX_FRAME, 0);

set_window_value(atk, 5, AG_WINDOW_LENGTH, 4);
set_window_value(atk, 5, AG_WINDOW_ANIM_FRAMES, 1);
set_window_value(atk, 5, AG_WINDOW_ANIM_FRAME_START, 7);
set_window_value(atk, 5, AG_WINDOW_HAS_SFX, 1);
set_window_value(atk, 5, AG_WINDOW_SFX, asset_get("sfx_swipe_medium1"));
set_window_value(atk, 5, AG_WINDOW_SFX_FRAME, 0);

set_window_value(atk, 6, AG_WINDOW_LENGTH, 8);
set_window_value(atk, 6, AG_WINDOW_ANIM_FRAMES, 1);
set_window_value(atk, 6, AG_WINDOW_ANIM_FRAME_START, 8);

set_window_value(atk, 7, AG_WINDOW_LENGTH, 12);
set_window_value(atk, 7, AG_WINDOW_HAS_WHIFFLAG, 1);
set_window_value(atk, 7, AG_WINDOW_ANIM_FRAMES, 2);
set_window_value(atk, 7, AG_WINDOW_ANIM_FRAME_START, 9);

set_num_hitboxes(atk, 10);

// 1: hit 1: blade
set_hitbox_value(atk, 1, HG_HITBOX_TYPE, 1);
set_hitbox_value(atk, 1, HG_WINDOW, 2);
set_hitbox_value(atk, 1, HG_WINDOW_CREATION_FRAME, 0);
set_hitbox_value(atk, 1, HG_LIFETIME, 3);
set_hitbox_value(atk, 1, HG_HITBOX_X, 62);
set_hitbox_value(atk, 1, HG_HITBOX_Y, -46);
set_hitbox_value(atk, 1, HG_WIDTH, 56);
set_hitbox_value(atk, 1, HG_HEIGHT, 18);
set_hitbox_value(atk, 1, HG_SHAPE, 2);
set_hitbox_value(atk, 1, HG_PRIORITY, 2);
set_hitbox_value(atk, 1, HG_DAMAGE, 3);
set_hitbox_value(atk, 1, HG_ANGLE, 45);
set_hitbox_value(atk, 1, HG_BASE_KNOCKBACK, 4);
set_hitbox_value(atk, 1, HG_KNOCKBACK_SCALING, 0);
set_hitbox_value(atk, 1, HG_BASE_HITPAUSE, 5);
set_hitbox_value(atk, 1, HG_HITPAUSE_SCALING, 0);
set_hitbox_value(atk, 1, HG_HITBOX_GROUP, 1);
set_hitbox_value(atk, 1, HG_HIT_SFX, asset_get("sfx_blow_weak1"));

// 2: hit 1: tipper
set_hitbox_value(atk, 2, HG_HITBOX_TYPE, 1);
set_hitbox_value(atk, 2, HG_WINDOW, 2);
set_hitbox_value(atk, 2, HG_WINDOW_CREATION_FRAME, 0);
set_hitbox_value(atk, 2, HG_LIFETIME, 3);
set_hitbox_value(atk, 2, HG_HITBOX_X, 94);
set_hitbox_value(atk, 2, HG_HITBOX_Y, -46);
set_hitbox_value(atk, 2, HG_WIDTH, 22);
set_hitbox_value(atk, 2, HG_HEIGHT, 22);
set_hitbox_value(atk, 2, HG_SHAPE, 0);
set_hitbox_value(atk, 2, HG_PRIORITY, 3);
set_hitbox_value(atk, 2, HG_DAMAGE, 4);
set_hitbox_value(atk, 2, HG_ANGLE, 45);
set_hitbox_value(atk, 2, HG_BASE_KNOCKBACK, 5);
set_hitbox_value(atk, 2, HG_KNOCKBACK_SCALING, 0.1);
set_hitbox_value(atk, 2, HG_BASE_HITPAUSE, 7);
set_hitbox_value(atk, 2, HG_HITPAUSE_SCALING, 0);
set_hitbox_value(atk, 2, HG_HITBOX_GROUP, 1);
set_hitbox_value(atk, 2, 80, 1);   // tipper (Bloodlust)
set_hitbox_value(atk, 2, HG_HIT_SFX, asset_get("sfx_blow_medium1"));

// 3: flurry: high
set_hitbox_value(atk, 3, HG_HITBOX_TYPE, 1);
set_hitbox_value(atk, 3, HG_WINDOW, 4);
set_hitbox_value(atk, 3, HG_WINDOW_CREATION_FRAME, 1);
set_hitbox_value(atk, 3, HG_LIFETIME, 2);
set_hitbox_value(atk, 3, HG_HITBOX_X, 86);
set_hitbox_value(atk, 3, HG_HITBOX_Y, -58);
set_hitbox_value(atk, 3, HG_WIDTH, 60);
set_hitbox_value(atk, 3, HG_HEIGHT, 28);
set_hitbox_value(atk, 3, HG_SHAPE, 2);
set_hitbox_value(atk, 3, HG_PRIORITY, 1);
set_hitbox_value(atk, 3, HG_DAMAGE, 1);
set_hitbox_value(atk, 3, HG_ANGLE, 45);
set_hitbox_value(atk, 3, HG_BASE_KNOCKBACK, 3);
set_hitbox_value(atk, 3, HG_KNOCKBACK_SCALING, 0);
set_hitbox_value(atk, 3, HG_BASE_HITPAUSE, 3);
set_hitbox_value(atk, 3, HG_HITPAUSE_SCALING, 0);
set_hitbox_value(atk, 3, HG_HITBOX_GROUP, 2);
set_hitbox_value(atk, 3, HG_HIT_SFX, asset_get("sfx_blow_weak2"));

// 4: flurry: mid
set_hitbox_value(atk, 4, HG_HITBOX_TYPE, 1);
set_hitbox_value(atk, 4, HG_WINDOW, 4);
set_hitbox_value(atk, 4, HG_WINDOW_CREATION_FRAME, 4);
set_hitbox_value(atk, 4, HG_LIFETIME, 2);
set_hitbox_value(atk, 4, HG_HITBOX_X, 86);
set_hitbox_value(atk, 4, HG_HITBOX_Y, -46);
set_hitbox_value(atk, 4, HG_WIDTH, 60);
set_hitbox_value(atk, 4, HG_HEIGHT, 28);
set_hitbox_value(atk, 4, HG_SHAPE, 2);
set_hitbox_value(atk, 4, HG_PRIORITY, 1);
set_hitbox_value(atk, 4, HG_DAMAGE, 1);
set_hitbox_value(atk, 4, HG_ANGLE, 45);
set_hitbox_value(atk, 4, HG_BASE_KNOCKBACK, 3);
set_hitbox_value(atk, 4, HG_KNOCKBACK_SCALING, 0);
set_hitbox_value(atk, 4, HG_BASE_HITPAUSE, 3);
set_hitbox_value(atk, 4, HG_HITPAUSE_SCALING, 0);
set_hitbox_value(atk, 4, HG_HITBOX_GROUP, 3);
set_hitbox_value(atk, 4, HG_HIT_SFX, asset_get("sfx_blow_weak2"));

// 5: flurry: low
set_hitbox_value(atk, 5, HG_HITBOX_TYPE, 1);
set_hitbox_value(atk, 5, HG_WINDOW, 4);
set_hitbox_value(atk, 5, HG_WINDOW_CREATION_FRAME, 7);
set_hitbox_value(atk, 5, HG_LIFETIME, 2);
set_hitbox_value(atk, 5, HG_HITBOX_X, 86);
set_hitbox_value(atk, 5, HG_HITBOX_Y, -34);
set_hitbox_value(atk, 5, HG_WIDTH, 60);
set_hitbox_value(atk, 5, HG_HEIGHT, 28);
set_hitbox_value(atk, 5, HG_SHAPE, 2);
set_hitbox_value(atk, 5, HG_PRIORITY, 1);
set_hitbox_value(atk, 5, HG_DAMAGE, 1);
set_hitbox_value(atk, 5, HG_ANGLE, 45);
set_hitbox_value(atk, 5, HG_BASE_KNOCKBACK, 3);
set_hitbox_value(atk, 5, HG_KNOCKBACK_SCALING, 0);
set_hitbox_value(atk, 5, HG_BASE_HITPAUSE, 3);
set_hitbox_value(atk, 5, HG_HITPAUSE_SCALING, 0);
set_hitbox_value(atk, 5, HG_HITBOX_GROUP, 4);
set_hitbox_value(atk, 5, HG_HIT_SFX, asset_get("sfx_blow_weak2"));

// 6: flurry: mid
set_hitbox_value(atk, 6, HG_HITBOX_TYPE, 1);
set_hitbox_value(atk, 6, HG_WINDOW, 4);
set_hitbox_value(atk, 6, HG_WINDOW_CREATION_FRAME, 10);
set_hitbox_value(atk, 6, HG_LIFETIME, 2);
set_hitbox_value(atk, 6, HG_HITBOX_X, 86);
set_hitbox_value(atk, 6, HG_HITBOX_Y, -46);
set_hitbox_value(atk, 6, HG_WIDTH, 60);
set_hitbox_value(atk, 6, HG_HEIGHT, 28);
set_hitbox_value(atk, 6, HG_SHAPE, 2);
set_hitbox_value(atk, 6, HG_PRIORITY, 1);
set_hitbox_value(atk, 6, HG_DAMAGE, 1);
set_hitbox_value(atk, 6, HG_ANGLE, 45);
set_hitbox_value(atk, 6, HG_BASE_KNOCKBACK, 3);
set_hitbox_value(atk, 6, HG_KNOCKBACK_SCALING, 0);
set_hitbox_value(atk, 6, HG_BASE_HITPAUSE, 3);
set_hitbox_value(atk, 6, HG_HITPAUSE_SCALING, 0);
set_hitbox_value(atk, 6, HG_HITBOX_GROUP, 5);
set_hitbox_value(atk, 6, HG_HIT_SFX, asset_get("sfx_blow_weak2"));

// 7: finisher: blade
set_hitbox_value(atk, 7, HG_HITBOX_TYPE, 1);
set_hitbox_value(atk, 7, HG_WINDOW, 5);
set_hitbox_value(atk, 7, HG_WINDOW_CREATION_FRAME, 0);
set_hitbox_value(atk, 7, HG_LIFETIME, 3);
set_hitbox_value(atk, 7, HG_HITBOX_X, 66);
set_hitbox_value(atk, 7, HG_HITBOX_Y, -46);
set_hitbox_value(atk, 7, HG_WIDTH, 58);
set_hitbox_value(atk, 7, HG_HEIGHT, 18);
set_hitbox_value(atk, 7, HG_SHAPE, 2);
set_hitbox_value(atk, 7, HG_PRIORITY, 2);
set_hitbox_value(atk, 7, HG_DAMAGE, 3);
set_hitbox_value(atk, 7, HG_ANGLE, 40);
set_hitbox_value(atk, 7, HG_BASE_KNOCKBACK, 7);
set_hitbox_value(atk, 7, HG_KNOCKBACK_SCALING, 0.5);
set_hitbox_value(atk, 7, HG_BASE_HITPAUSE, 8);
set_hitbox_value(atk, 7, HG_HITPAUSE_SCALING, 0.5);
set_hitbox_value(atk, 7, HG_HITBOX_GROUP, 6);
set_hitbox_value(atk, 7, HG_HIT_SFX, asset_get("sfx_blow_medium2"));

// 8: finisher: tipper
set_hitbox_value(atk, 8, HG_HITBOX_TYPE, 1);
set_hitbox_value(atk, 8, HG_WINDOW, 5);
set_hitbox_value(atk, 8, HG_WINDOW_CREATION_FRAME, 0);
set_hitbox_value(atk, 8, HG_LIFETIME, 3);
set_hitbox_value(atk, 8, HG_HITBOX_X, 98);
set_hitbox_value(atk, 8, HG_HITBOX_Y, -46);
set_hitbox_value(atk, 8, HG_WIDTH, 24);
set_hitbox_value(atk, 8, HG_HEIGHT, 24);
set_hitbox_value(atk, 8, HG_SHAPE, 0);
set_hitbox_value(atk, 8, HG_PRIORITY, 3);
set_hitbox_value(atk, 8, HG_DAMAGE, 5);
set_hitbox_value(atk, 8, HG_ANGLE, 40);
set_hitbox_value(atk, 8, HG_BASE_KNOCKBACK, 7.5);
set_hitbox_value(atk, 8, HG_KNOCKBACK_SCALING, 0.75);
set_hitbox_value(atk, 8, HG_BASE_HITPAUSE, 10);
set_hitbox_value(atk, 8, HG_HITPAUSE_SCALING, 0.7);
set_hitbox_value(atk, 8, HG_HITBOX_GROUP, 6);
set_hitbox_value(atk, 8, 80, 1);   // tipper (Bloodlust)
set_hitbox_value(atk, 8, HG_HIT_SFX, asset_get("sfx_blow_heavy1"));

// 9: blood edge past the hit 1: tipper
set_hitbox_value(atk, 9, HG_HITBOX_TYPE, 1);
set_hitbox_value(atk, 9, HG_WINDOW, 2);
set_hitbox_value(atk, 9, HG_WINDOW_CREATION_FRAME, 0);
set_hitbox_value(atk, 9, HG_LIFETIME, 3);
set_hitbox_value(atk, 9, HG_HITBOX_X, 118);
set_hitbox_value(atk, 9, HG_HITBOX_Y, -46);
set_hitbox_value(atk, 9, HG_WIDTH, 22);
set_hitbox_value(atk, 9, HG_HEIGHT, 22);
set_hitbox_value(atk, 9, HG_SHAPE, 0);
set_hitbox_value(atk, 9, HG_PRIORITY, 3);
set_hitbox_value(atk, 9, HG_DAMAGE, 4);
set_hitbox_value(atk, 9, HG_ANGLE, 45);
set_hitbox_value(atk, 9, HG_BASE_KNOCKBACK, 5);
set_hitbox_value(atk, 9, HG_KNOCKBACK_SCALING, 0.1);
set_hitbox_value(atk, 9, HG_BASE_HITPAUSE, 7);
set_hitbox_value(atk, 9, HG_HITPAUSE_SCALING, 0);
set_hitbox_value(atk, 9, HG_HITBOX_GROUP, 1);
set_hitbox_value(atk, 9, 80, 1);
set_hitbox_value(atk, 9, 81, 1);   // blood edge: only while Bloodlust is full (hitbox_init.gml)
set_hitbox_value(atk, 9, HG_HIT_SFX, asset_get("sfx_blow_medium1"));

// 10: blood edge past the finisher: tipper
set_hitbox_value(atk, 10, HG_HITBOX_TYPE, 1);
set_hitbox_value(atk, 10, HG_WINDOW, 5);
set_hitbox_value(atk, 10, HG_WINDOW_CREATION_FRAME, 0);
set_hitbox_value(atk, 10, HG_LIFETIME, 3);
set_hitbox_value(atk, 10, HG_HITBOX_X, 122);
set_hitbox_value(atk, 10, HG_HITBOX_Y, -46);
set_hitbox_value(atk, 10, HG_WIDTH, 24);
set_hitbox_value(atk, 10, HG_HEIGHT, 24);
set_hitbox_value(atk, 10, HG_SHAPE, 0);
set_hitbox_value(atk, 10, HG_PRIORITY, 3);
set_hitbox_value(atk, 10, HG_DAMAGE, 5);
set_hitbox_value(atk, 10, HG_ANGLE, 40);
set_hitbox_value(atk, 10, HG_BASE_KNOCKBACK, 7.5);
set_hitbox_value(atk, 10, HG_KNOCKBACK_SCALING, 0.75);
set_hitbox_value(atk, 10, HG_BASE_HITPAUSE, 10);
set_hitbox_value(atk, 10, HG_HITPAUSE_SCALING, 0.7);
set_hitbox_value(atk, 10, HG_HITBOX_GROUP, 6);
set_hitbox_value(atk, 10, 80, 1);
set_hitbox_value(atk, 10, 81, 1);   // blood edge: only while Bloodlust is full (hitbox_init.gml)
set_hitbox_value(atk, 10, HG_HIT_SFX, asset_get("sfx_blow_heavy1"));
