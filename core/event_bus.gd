extends Node
## Game-wide events. Emitters never depend on who listens.

@warning_ignore_start("unused_signal")
signal attack_struck(attacker: Combatant, attack: AttackData, aim: Vector2)
signal hit_landed(target: Combatant, hit: HitInfo)
signal combatant_died(combatant: Combatant)
signal skill_cast(caster: Combatant, skill: SkillData)
signal projectile_burst(ground_position: Vector2, radius: float)
signal area_burst(ground_position: Vector2, radius: float, color: Color)
signal item_gained(item: ItemData, count: int)
signal potion_used(combatant: Combatant)
signal hero_changed
signal leveled_up(level: int)
signal npc_talked(id: StringName)
signal place_reached(id: StringName)
signal dialogue_requested(npc: NpcData)
signal reading_requested(find: FindData)
signal travel_requested(from: StringName)
signal ending_requested
## The epilogue has come on screen, or has left it.
signal epilogue_shown(shown: bool)
signal notice(text: String)
signal before_save
signal boss_engaged(boss: Enemy)
signal leap_requested(to: Vector2)
