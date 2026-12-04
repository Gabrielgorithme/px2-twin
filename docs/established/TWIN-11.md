# TWIN-11: established (audit round 1 passed, 2026-12-04)

- Targeted tests of TWIN-11 (tests/test_line_endings.py tests/test_api.py px2_twin/web/3d): 471 s wall with one shared app server, 52 passed, measured with the CPU ~50 % busy (docs/handoffs/TWIN-11.md, Targeted run time)

## Superseded: do not use any more

- One uvicorn per browser test file in px2_twin/web/3d (784 s targeted run; viewer self-test 243 s against its 240 s limit): replaced by the session fixture twin_server in px2_twin/web/3d/conftest.py
