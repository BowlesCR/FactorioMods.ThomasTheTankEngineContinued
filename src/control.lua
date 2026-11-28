-- control.lua

local function is_valid_killer(killer)
  local valid_patterns = {
    ".*locomotive",
    ".*wagon"
  }

  for _, pattern in pairs(valid_patterns) do
    if string.match(killer.name, pattern) then
      return true
    end
  end

  return false
end

script.on_event(
  defines.events.on_pre_player_died, function(event)
    local killer = event.cause
    if not killer then return end

    if is_valid_killer(killer) then
      local sound_name = settings.global["thomas-continued-sound"].value
      game.play_sound{path = sound_name}
    end
  end
)
