class_name BossMove
extends Resource
## One thing a boss does before it pauses.

## SWEEP strikes around the front, ERUPT bursts under the hero again and again, RING bursts in a
## circle around the boss.
enum Kind { SWEEP, ERUPT, RING }

@export var kind: Kind
## The strike of a SWEEP.
@export var attack: AttackData
## The burst of an ERUPT or a RING.
@export var hazard: HazardData
## Bursts of an ERUPT or a RING.
@export var count: int = 1
## Seconds from one burst of an ERUPT to the next.
@export var gap: float = 0.6
## Radius of a RING, in metres.
@export var radius: float = 4.0
## Rest after it, in seconds.
@export var pause: float = 1.2
