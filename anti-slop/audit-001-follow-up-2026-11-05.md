# Follow-up: System Architecture Diagram

Approved findings: 1, 2, 3, 4, and 5.

Design read: academic system-architecture figure for paper readers, in a restrained technical-diagram language, dial ENERGY 1 / RHYTHM 1 / MOTION 1.

Implemented decisions:

- Plain white background and a single blue accent: makes stages legible in print without presentation-style decoration.
- Five fixed stage panels with rectangular nodes: preserves the original architecture groups while keeping the reading order stable.
- Node-level arrows and labelled intermediate representations: shows the extraction, parsing, validation, mapping, checking, and reporting dependencies explicitly.
- Short node text with detail only where it differentiates a component: keeps the flow readable when the figure is reduced for a paper.
- Light blue fill reserved for LLM agents and dashed fallback output: encodes the only two distinctions that need visual emphasis.

