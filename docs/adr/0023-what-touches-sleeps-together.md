# 0023 — What hangs together and touches sleeps and wakes together

**Status**: Accepted
**Date**: 2026-12-29

## Context

Most cloth in a game lies or hangs still most of the time, and it costs as much as a flag in a storm. The plan wants it to cost nothing. Rigid bodies have been put to sleep in games for decades. With cloth there are more questions: when does a thing count as still that trembles by a hair, what happens at the border between what sleeps and what is awake, and what may a program expect that does something to a sleeper.

## Decision

**It is asked for**: `tawami_sleep(&w, far)`. What stands still isn't quite right any more, by up to `far`, and that is for the program to say. Without the call nothing sleeps.

**Still is what has stayed within `far` metres of one place for a second.** Not what is slow: a pendulum is slow at the end of each swing, and what trembles is fast and goes nowhere. A second is as long as a pendulum of a metre needs from one side to the other.

**There is no border.** What is joined by springs, bends, twists, threads or faces is an isle, and isles that touch each other fall asleep in the same frame or not at all. When something awake comes to touch a sleeper, that wakes. So nobody ever has to know what a sleeper does to one who is awake, and a pile wakes from where it is touched, isle by isle, within some small steps. Points that are held join nothing: two flags on one pole sleep apart.

**What is done to a point wakes its isle, and what is done to the world wakes all**: gravity, wind, a new body, anything that is added. (Since 0.5.0 a point that is added and hangs on nobody wakes nobody, as with a grain of sand.) Wind that stays the same wakes nobody. A point that is held and moved wakes what hangs on it.

**A sleeper counts as held** while it sleeps, so nearly no loop has to know about it. What its contacts know is put aside and comes back when it wakes: a pile that wakes doesn't sag.

## Consequences

- **Positive** — A world of 1,024 points that lie on a floor takes 12.3 ms for a frame awake (2.9 since [ADR 0026](0026-four-at-a-time-in-machine-code.md)), and 0.003 asleep. A sleeper beside a cloth that swings costs nothing that could be measured, touching each other included: 19.3 against 19.0 ms without it, in the middle of noise.
- **Positive** — One that is awake moves with the same bits, whether somebody else sleeps or not, as long as they don't meet.
- **Positive** — `tawami_unrest`, `tawami_pressure` and `tawami_energy` say the same of a sleeper as before it fell asleep.
- **Negative** — A cloth that hangs over something and trembles by more than `far` doesn't sleep. With 20 small steps some wrinkled cloths go on by centimetres ([note 007](../architecture/007-wrinkles-need-short-steps-to-rest.md)). More small steps help, `tawami_rest`, or a larger `far`.
- **Negative** — What is touched all the time stays awake as a whole. A large net that is plucked at one end is worked through at both.
- **Negative** — The first small step in which something awake touches a sleeper finds it as hard as a wall.
- **Neutral** — A gust every frame keeps everything awake. That is what wind does.

## Alternatives considered

- **Sleeping by parts of a cloth.** It would save more, but at the border the one side pulls, and the other doesn't know. That is a new mistake, for which there is no formula.
- **A limit for the speed**, as rigid bodies have it. Contacts that tremble have speeds of centimetres per second, and don't move by a hundredth of a millimetre.
- **Always on.** A cloth that creeps would stop, and nobody would know why.
- **Boxes around sleepers, asked before each frame**, whether something awake could get there. It would save the last bit of the search, and need a guess of how far things get in a frame.
