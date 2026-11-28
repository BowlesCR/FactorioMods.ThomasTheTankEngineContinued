-- settings.lua

data:extend({
  {
    type = "string-setting",
    name = "thomas-continued-sound",
    setting_type = "runtime-global",
    default_value = "thomas-continued-thomas",
    allow_blank = false,
    allowed_values = {
      "thomas-continued-thomas",
      "thomas-continued-bass-boosted",
    },
    order = "a"
  }
})
