# Software test record — 10 December 2026

Ran `python -m unittest discover -s tests -v`: 9 passed (4 vision, 5 motion). Test images synthetic; motion uses a mock, no serial board. `python -m compileall -q .` and `node --check static/app.js` passed. No actual camera, motion, Flask server runtime or Arduino compilation in this environment. Firmware requires physical commissioning. No measured physical accuracy, latency or throughput reported.
