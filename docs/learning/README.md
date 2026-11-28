# Learning the project

Short lessons for team members who want to understand how the coffee machine model works. Each
lesson has an explanation, an exercise in `play` (from Tina) and a few questions with hidden
answers. Read them in order, one at a time. Ask BK when something is unclear: that helps improve
the lessons too.

| Lesson | Topic | Status |
|---|---|---|
| [0](00-petri-net-basics.md) | Petri net basics: places, tokens, transitions, arcs, the firing rule | ready |
| [1](01-plant-and-controller.md) | Plant and controller: who starts and who finishes | ready |
| [2](02-reading-a-state.md) | Reading a state from a marking | ready |
| [3](03-ef-next-state-safe.md) | `EF`, `next_state` and `safe` | ready |
| [4](04-net-and-simulator.md) | The net as the reference model, the simulator as a subset | ready |
| [5](05-verification.md) | Verification: the reachability graph, safety and recoverability | ready |
| [6](06-simulator.md) | The simulator: event-driven time, the controller and policies | ready |

The lessons quote names and outputs from the current net. When the net changes, update them in
the same pull request.
