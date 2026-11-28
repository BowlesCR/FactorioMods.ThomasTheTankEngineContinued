-- control.lua

-- Every rolling stock entity type in Factorio 2.1. Matching on type (not name)
-- also catches modded locomotives and wagons with arbitrary names.
local train_types = {
  ["locomotive"] = true,
  ["cargo-wagon"] = true,
  ["fluid-wagon"] = true,
  ["artillery-wagon"] = true,
  ["infinity-cargo-wagon"] = true,
}

script.on_event(defines.events.on_pre_player_died, function(event)
  local killer = event.cause
  if not (killer and killer.valid and train_types[killer.type]) then return end

  local sound_name = settings.global["thomas-continued-sound"].value
  -- `helpers` is new in 2.0; Factorio 1.1 has is_valid_sound_path on `game`.
  if (helpers or game).is_valid_sound_path(sound_name) then
    game.play_sound{path = sound_name}
  end
end)
