# Cloth in kiran

Flags, curtains, tarps, washing lines and capes in a world of [kiran](https://github.com/MacCracken/kiran), which meet the bodies of its physics in 3D ([ADR 0042](../adr/0042-a-world-for-each-cloth.md)).

![A flag in the wind, a ball in a sheet, a line between two poles and a tarp on a crate, drawn by kiran](../images/in-kiran.png)

**It is on its way into kiran.** Until a release has it, a game copies the files from [`engine/src/`](../../engine/src/) and includes them behind the bundles that each names in its first lines. They are tried against kiran 2.0.1 in every run of the gate.

```cyrius
kiran_physics_start(world, 0, &err)?;
kiran_cloths_with_bodies(world, &err)?;                  # cloths move with each kiran_physics_step from now on
kiran_cloths_over_ground(world, 0.03, &err)?;            # pavan's wind over grass
kiran_cloths_wind(world, 8.0, 0.0, 0.0);                 # m/s, 10 m above the ground

var flag: KiranCloth;
kiran_cloth_init(&flag, 1.5, 1.0);                       # metres
kiran_cloth_fabric(&flag, TAWAMI_POLYESTER_84);
flag.hold = KIRAN_HOLD_LEFT;
kiran_set(world, entity, &flag, &err)?;
```

| File | Does | Behind |
|---|---|---|
| `cloth.cyr` | `KiranCloth`, `KiranRope`, wind; `kiran_cloths_step` for a world without bodies | `kiran.cyr`, `tawami.cyr` |
| `cloth_bodies.cyr` | they meet bodies, and push them back: `kiran_cloths_with_bodies` | `kiran-physics-3d.cyr` |
| `cloth_wind.cyr` | wind that is slower near the ground, and the density of the air | `pavan.cyr` |
| `cloth_looks.cyr` | on the screen: `kiran_cloths_draw` between `kiran_stage_begin` and `renderer_end` | `kiran-models.cyr` |
| `cloth_figures.cyr` | clothes on a figure of ayatsuri's: `kiran_cloths_on_figures`, and `kiran_cloths_dress` once in a frame | `ayatsuri.cyr`, `kiran-movement.cyr` |
| `cloth_sounds.cyr` | they are heard: `kiran_cloths_make_sounds` | `kiran-audio.cyr`, `garjan.cyr` |

## Where it hangs

A cloth hangs in the plane of x and y of its entity, and its middle is there. A flag of 1.5 m at a pole at x = 0 is at x = 0.75. Turn the entity to lay it flat. `hold` adds up what goes along with the entity: whole sides, such as `KIRAN_HOLD_LEFT`, and corners, such as `KIRAN_HOLD_TOP_LEFT`. With nothing held it falls. A flag on a ship is an entity that hangs on that of the ship, whether this has a body or not.

A rope goes from its entity to another one, `to`, and sags if it is longer than the way.

## What it meets

Every body that is near, by the shape and the friction of its collider. Sensors are left out, and so are those that aren't on one of its `layers`, and whatever it hangs on. Two cloths don't touch each other. `touches_itself` keeps one from going through itself, and takes about twice the time.

What gives way is pushed back: a ball of 430 g that flies into a sheet of 310 g with 6 m/s is stopped within half a metre.

## Clothes

Set `on` to the figure. Let the cloth begin beside the figure and not in it. What is held is sewn to the nearest bones, and the cloth lies on all of them. ayatsuri's capsules are the figure: [what they are](https://github.com/MacCracken/ayatsuri/blob/main/docs/guides/clothes-and-hits.md). Where two limbs touch there is no room between them, and a cloth that gets there sinks into one of them until they part.

## What to know

- **How many small steps** a cloth takes is worked out from its fabric when it is made, from 10 to 40. `steps` sets another number.
- **Its numbers count when it is made**, in the first step. To change one later, set the component anew, or ask `kiran_cloth_world` for tawami's world and change it there. That is also the way to tears, heavier fabrics, or a corner that is let go.
- **A cloth has at most 40,000 meshes**, and a rope 10,000 links. What asks for more is refused. 1,000 meshes are usual.
- **An entity that jumps** by more than two metres in a step gets its cloth anew, and at rest.
- **What is drawn** is where the cloth was after the last step. Draw things with bodies where their `KiranBodyPlace` has them, or a cloth on them seems to float or to sink in by some millimetres.
- A cape on a figure is led by one step for each time that it is dressed. With more steps than frames it is led in the first of them.
