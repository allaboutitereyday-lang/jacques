-- Build a layered Jacques attack .aseprite from per-layer frame PNGs (written by tools/build_*.py).
-- aseprite -b --script-param dir=<frames_dir> --script-param prefix=ftilt --script-param count=12
--   --script-param ms=42,42,... --script-param out=aseprite/ftilt.aseprite --script-param pal=aseprite/jab.aseprite
--   --script-param w=112 --script-param h=80 --script tools/assemble_aseprite.lua
local p = app.params
local W, H, n = tonumber(p.w), tonumber(p.h), tonumber(p.count)
local ms = {}
for v in string.gmatch(p.ms, '[^,]+') do ms[#ms + 1] = tonumber(v) end
local LAYERS = { 'cape', 'leg-far', 'arm-far', 'torso', 'ponytail', 'leg-near', 'head', 'sword', 'arm-near' }

local src = Sprite { fromFile = p.pal }
local pal = Palette(src.palettes[1])
src:close()

local spr = Sprite(W, H, ColorMode.RGB)
spr:setPalette(pal)
spr.layers[1].name = 'guides'
local hb = spr:newLayer(); hb.name = 'hurtbox'; hb.isVisible = false
local L = {}
for _, name in ipairs(LAYERS) do local l = spr:newLayer(); l.name = name; L[name] = l end
for i = 2, n do spr:newEmptyFrame() end
for i = 1, n do
  spr.frames[i].duration = (ms[i] or 60) / 1000
  for _, name in ipairs(LAYERS) do
    local f = p.dir .. '/' .. p.prefix .. i .. '_' .. name .. '.png'
    local fh = io.open(f, 'r')
    if fh then
      fh:close()
      local img = Image { fromFile = f }
      if not img:isEmpty() then spr:newCel(L[name], i, img, Point(0, 0)) end
    end
  end
end
-- origin cross on the guides layer (default (32, H-5); pass ox/oy for other canvases)
local g = Image(W, H, ColorMode.RGB)
local ox, oy = tonumber(p.ox) or 32, tonumber(p.oy) or (H - 5)
for d = -2, 2 do
  g:drawPixel(ox + d, oy, Color { r = 0, g = 255, b = 255, a = 255 })
  g:drawPixel(ox, oy + d, Color { r = 0, g = 255, b = 255, a = 255 })
end
spr.layers[1].isVisible = false
for i = 1, n do spr:newCel(spr.layers[1], i, g, Point(0, 0)) end
local t = spr:newTag(1, n); t.name = p.prefix
spr:saveAs(p.out)
spr:close()
print('saved ' .. p.out)
