# Backend scope

Follow the root instructions and docs/engineering/ENGINE-LAYOUT.md.
Use Python for orchestration, typed interfaces, and engine entry points. Use
Rust only for explicitly scoped native components behind a tested interface.
Do not add an implementation or dependencies until the associated phase is
authorized. Do not silently create a second implementation of an engine.
