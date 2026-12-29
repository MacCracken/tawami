# 0019 — The threads wait for tasks, not for each other

**Status**: Accepted
**Date**: 2026-12-29

## Context

A frame is hundreds of short jobs, one after the other: 120 for a cloth in the air, 750 for one on a table, 1,700 to 2,300 where cloth touches cloth. Many take a few microseconds. The first trial ([plan](../development/plan.md), P1) had a barrier after each: every thread arrives, then all go on.
On a quiet machine that is fine. On one with other work a thread loses its core now and then, and all others wait until it is back. Measured with a load of 31 on 16 hardware threads: 0.16 µs for an empty job with two threads, 1.2 with four, **34 with eight**.

## Decision

**A job is a function and a number of tasks that have nothing to do with each other. It is over when its tasks are done**, whoever did them.

- **Each thread has a share**, always the same part of the tasks, as the points it needs are still in its core then. Who has done its own share takes from the others'. A thread that never turned up costs nothing, and in the end the caller does all of it alone.
- **A share is one word**: the number of the job, and the next task. A thread that comes too late sees another number and leaves it alone. The caller writes a single line of 64 bytes for a new job, and nothing for each thread.
- **How a job is cut never depends on the number of threads**, only on how much there is to do. What tasks note, they note each for itself, and it is put together in their order. So the bits are the same (ADR 0004).
- **Within a frame the threads wait awake, between frames they sleep.** To wake one up takes as long as a hundred jobs.
- **One thread is the start**, and `tawami_threads` asks for more. They belong to the world and end with it.

## Consequences

- **Positive** — An empty job takes 0.35 µs with two threads and 0.6 with eight.
- **Positive** — A target without threads, or a system that refuses them, needs no code of its own.
- **Negative** — A thread that loses its core in the middle of a task still holds up the others. More threads than there are free cores make it slower: with a load of 20 a cloth on a table took 29 ms with one thread and 97 with eight.
- **Negative** — The first bundle now needs `thread` from the standard library, also in a program that never asks for a second one.
- **Neutral** — While a frame is made, the threads keep their cores busy, also where there is nothing for them to do.

## Alternatives considered

- **A barrier**, as in the trial: see above.
- **The channels of the standard library for each job**, as pravash has them for its longer ones. Each hand-over is a call into the kernel, some microseconds.
- **One counter from which all take the next task.** Simple, but all threads fight for the same word, and a task lands on another core each time.
- **As many threads as there are cores, by itself.** A library can't know what else a game does.
