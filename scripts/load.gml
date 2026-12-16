// Jacques - sprite offsets. Every strip is drawn on one canvas with the origin at (32,51): x is the body's centre line,
// row 51 the ground under the boots. Attack canvases are wider (jab: 112) but keep the same origin.
sprite_change_offset("idle", 32, 51);
sprite_change_offset("crouch", 32, 51);
sprite_change_offset("walk", 32, 51);
sprite_change_offset("walkturn", 32, 51);
sprite_change_offset("dash", 32, 51);
sprite_change_offset("dashstart", 32, 51);
sprite_change_offset("dashstop", 32, 51);
sprite_change_offset("dashturn", 32, 51);
sprite_change_offset("jumpstart", 32, 51);
sprite_change_offset("jump", 32, 51);
sprite_change_offset("doublejump", 32, 51);
sprite_change_offset("walljump", 32, 51);
sprite_change_offset("pratfall", 32, 51);
sprite_change_offset("land", 32, 51);
sprite_change_offset("landinglag", 32, 51);
sprite_change_offset("parry", 32, 51);
sprite_change_offset("roll_forward", 32, 51);
sprite_change_offset("roll_backward", 32, 51);
sprite_change_offset("airdodge", 32, 51);
sprite_change_offset("waveland", 32, 51);
sprite_change_offset("tech", 32, 51);
sprite_change_offset("hurt", 32, 51);
sprite_change_offset("hurt_tumble", 32, 51);
sprite_change_offset("jab", 32, 51);
sprite_change_offset("jab_hurt", 64, 102);
sprite_change_offset("ftilt", 32, 75);
sprite_change_offset("ftilt_hurt", 64, 150);
sprite_change_offset("utilt", 32, 75);
sprite_change_offset("utilt_hurt", 64, 150);
sprite_change_offset("dtilt", 32, 75);
sprite_change_offset("dtilt_hurt", 64, 150);
// aerials: 136x96 canvas with 24 px more room behind him, so the origin sits at (56,75)
sprite_change_offset("nair", 56, 75);
sprite_change_offset("nair_hurt", 112, 150);
sprite_change_offset("fair", 56, 75);
sprite_change_offset("fair_hurt", 112, 150);
sprite_change_offset("bair", 56, 75);
sprite_change_offset("bair_hurt", 112, 150);
sprite_change_offset("uair", 56, 75);
sprite_change_offset("uair_hurt", 112, 150);
sprite_change_offset("dair", 56, 75);
sprite_change_offset("dair_hurt", 112, 150);
// specials, dash attack and strongs: 160x120 canvas, origin (56,99): room behind for dstrong and above for ustrong
sprite_change_offset("taunt", 56, 99);
sprite_change_offset("taunt_hurt", 112, 198);
sprite_change_offset("nspecial", 56, 99);
sprite_change_offset("nspecial_hurt", 112, 198);
sprite_change_offset("fspecial", 56, 99);
sprite_change_offset("fspecial_hurt", 112, 198);
sprite_change_offset("uspecial", 56, 99);
sprite_change_offset("uspecial_hurt", 112, 198);
sprite_change_offset("dspecial", 56, 99);
sprite_change_offset("dspecial_hurt", 112, 198);
sprite_change_offset("nspecial_proj", 42, 11);       // blood bolt: origin at its head
sprite_change_offset("nspecial_proj_big", 54, 14);
sprite_change_offset("blood_splash", 24, 24);        // blood-splash hit effect, centred
sprite_change_offset("dattack", 56, 99);
sprite_change_offset("dattack_hurt", 112, 198);
sprite_change_offset("fstrong", 56, 99);
sprite_change_offset("fstrong_hurt", 112, 198);
sprite_change_offset("ustrong", 56, 99);
sprite_change_offset("ustrong_hurt", 112, 198);
sprite_change_offset("dstrong", 56, 99);
sprite_change_offset("dstrong_hurt", 112, 198);
sprite_change_offset("plat", 32, 51);
// hurtboxes are not shrunk by small_sprites: they are drawn at 2x, so their offsets are 2x the sprite origin
sprite_change_offset("hurtbox", 23, 77);
sprite_change_offset("hurtbox_crouch", 24, 61);
sprite_change_offset("bloodlust_hud", 0, 0);         // Bloodlust vial, drawn by draw_hud.gml
sprite_change_offset("bloodlust_drip", 4, 2);        // blood dripping off him while Bloodlust runs
