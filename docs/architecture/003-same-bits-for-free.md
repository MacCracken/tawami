# 003 — Five operations are the same everywhere

IEEE 754 fixes the result of +, −, ×, ÷ and √ to the last bit. The solver's inner loop needs nothing else, so it gives the same bits on x86_64, aarch64 and Windows
without the correctly rounded functions that katachi and pravash need. Tried on 2026-12-28 with a whole cloth in contact: one checksum for all three.

It holds as long as
- nobody joins a multiplication and an addition into one operation (fused multiply-add), which rounds once in place of twice;
- the order of the operations stays, also for the sake of threads ([ADR 0006](../adr/0006-strips-for-threads.md));
- angles, logarithms and powers stay out of the loop, or use ganita's `_cr` functions.
