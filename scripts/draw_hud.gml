// Jacques - HUD. The Bloodlust vial above his damage box, drawn at 2x: the empty glass, then the blood cut to the
// meter (frame 1), glowing (frame 2) while it is full and running or for a moment after it fills.
var hx = temp_x + 2, hy = temp_y - 24;
var spr = sprite_get("bloodlust_hud");
draw_sprite_ext(spr, 0, hx, hy, 2, 2, 0, c_white, 1);
var w = 6 + round(44 * bloodlust / 100);           // the stopper (x 0-5) and as much liquid as the meter holds
var f = (bloodlust_on || bloodlust_flash > 0) ? 2 : 1;
if (bloodlust > 0) draw_sprite_part_ext(spr, f, 0, 0, w, 11, hx, hy, 2, 2, c_white, 1);
if (bloodlust_on) draw_sprite_part_ext(spr, 2, 0, 0, w, 11, hx, hy, 2, 2, c_white, 0.35 + 0.35 * sin(get_gameplay_time() / 5));
