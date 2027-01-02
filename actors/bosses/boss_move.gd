class_name BossMove
extends Resource
## One thing a boss does before it pauses.

## SWEEP strikes around the front, ERUPT bursts under the hero again and again, RING bursts in a
## circle around the boss, VOLLEY throws a fan of shots at the hero, CAGE bursts in a circle around
## the hero, which is how walls close about them. WAVE sends rings of bursts outward, with a way left
## through them. BEAM is a ray that turns about the boss. NOON burns all that it sees: only stone
## between it and the hero is shelter.
enum Kind { SWEEP, ERUPT, RING, VOLLEY, CAGE, WAVE, BEAM, NOON }

@export var kind: Kind
## The strike of a SWEEP. For a VOLLEY it gives the timing and the warned fan, and does no harm.
@export var attack: AttackData
## The burst of an ERUPT or a RING.
@export var hazard: HazardData
## What a VOLLEY throws.
@export var shot: SkillData
## The angle of the fan of a VOLLEY, of the gap left in a WAVE, or through which a BEAM turns.
@export var spread_degrees: float = 60.0
## The shots of a VOLLEY stop in the air `halt` metres out, hang for this long and then fly at the hero.
@export var hang: float = 0.0
@export var halt: float = 2.0
## Bursts of an ERUPT, a RING or a CAGE, shots of a VOLLEY, rings of a WAVE.
@export var count: int = 1
## Seconds from one burst of an ERUPT to the next.
@export var gap: float = 0.6
## Radius of a RING or a CAGE, and the step from one ring of a WAVE to the next, in metres.
@export var radius: float = 4.0
## Rest after it, in seconds.
@export var pause: float = 1.2
