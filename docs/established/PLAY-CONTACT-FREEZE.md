# PLAY-CONTACT-FREEZE: established (audit round 1 passed, 2026-12-22)

- Play's first carriage-string contact: the page's own work in a frame is 25-84 ms across 9 worker/FE cases, measured 12-22 headless on the GPU (was 6300-10231 ms in one frame with the worker late or failing); docs/handoffs/PLAY-CONTACT-FREEZE.md

## Superseded: do not use any more

- 33a2bbb2: 'contact step 42 ms, max 68 ms over the pull' held only when the worker had already answered
