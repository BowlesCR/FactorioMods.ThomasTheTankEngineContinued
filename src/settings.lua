-- settings.lua

local sound_files = {
  "thomas",
  "thomas bass boosted",
}

data:extend({
{
  type = "string-setting",
  name = "thomas-sound-path",
  setting_type = "runtime-global",
  default_value = "thomas",
  allow_blank = false,
  allowed_values = sound_files,
  order = "a"
}
})
