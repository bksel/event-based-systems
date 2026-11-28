# Lesson 6: The simulator

**Goal:** understand how the simulator adds time to events, what the controller does in each
step, and where a policy fits in. About 30 minutes. Needs lessons 0–5.

## Time without a ticking clock

The simulator is a **discrete-event** simulator. The clock does not tick second by second: it
**jumps** from one event to the next. Everything that will happen is kept in a queue of
`(time, event)` pairs, sorted by time. That is why the run in lesson 1 jumps from 0.0 s to
45.0 s: nothing happened in between.

## One step

From [sim/espresso/engine.py](../../sim/espresso/engine.py), simplified:

```text
step():
  take the earliest (time, event) from the queue
  if it is the completion of an operation that was stopped: skip it
  clock := time
  if the event is not in EF(s): record it as ignored, done
  _fire(event)
  _react()

_fire(event):
  state := next_state(state, event), then check the safety invariants
  add the event to the trace, tell the observers (the GUI)
  if the event starts an operation (start_grind, ...):
      schedule its completion (grind_done, ...) at now + its duration

_react():
  repeat: ask the controller for an event; if none, stop; otherwise _fire it
```

Three things to see in it:

- **Uncontrollable events come from two sources.** The user and faults are **injected** from
  outside (`Simulator.inject`). Completions are **scheduled** by the simulator when an operation
  starts: "the controller starts, the plant finishes" from lesson 1.
- **The controller acts in zero time.** `_react` fires controller events at the same clock time
  until the controller waits. That is why `power_on` and `heat_to_brew` both show 0.0 s.
- **An event that is not possible is ignored, not queued.** It goes to `sim.ignored`, never into
  the trace, so every trace is a valid run (lesson 4).

## The controller and the policy

[controller.py](../../sim/espresso/controller.py) builds the menu from lesson 3 (enabled,
controllable, safe) and asks the **policy** to pick one event, or `None` to wait.

The policy in [policy.py](../../sim/espresso/policy.py) is a fixed priority list:

```python
DEFAULT_PRIORITY = (
    EJECT_GROUNDS,
    HEAT_TO_BREW,
    HEAT_TO_STEAM,
    START_GRIND,
    START_BREW,
    ADD_HOT_WATER,
    START_STEAM,
)
```

`FixedOrderPolicy.choose(s, candidates)` returns the first event of this list that is on the
menu. It receives the state `s` but does not use it.

## Exercise: change a duration

Start Python in the repository folder with `uv run python`, then paste:

```python
from espresso import Simulator, FixedOrderPolicy, ScriptedPlant, Event
from espresso.params import DEFAULT_DURATIONS

durations = dict(DEFAULT_DURATIONS)
durations[Event.START_GRIND] = 60.0
sim = Simulator(FixedOrderPolicy(), durations=durations)
plant = ScriptedPlant([(0, Event.POWER_ON), (60, Event.ORDER_ESPRESSO), (65, Event.CUP_PLACED)])
plant.install(sim)
sim.run()
for e in sim.trace:
    print(f"{e.time:6.1f}s  {e.source:<10}  {e.event}")
```

Press Enter once more after pasting, so that Python runs the last loop. Grinding now takes 60 s
instead of 10 s:

```text
   0.0s  plant       power_on
   0.0s  controller  heat_to_brew
  45.0s  plant       temp_reached
  60.0s  plant       order_espresso
  60.0s  controller  start_grind
  65.0s  plant       cup_placed
 120.0s  plant       grind_done
 120.0s  controller  start_brew
 145.0s  plant       brew_done
 145.0s  controller  eject_grounds
```

`exit()` leaves Python.

## Questions

**1.** In the exercise, which part of `step` created the `grind_done` event at 120 s?

<details><summary>Answer</summary>

`_fire`. When it fired `start_grind` at 60 s, it scheduled the completion `grind_done` at
60 + 60 = 120 s. Nobody injected it.

</details>

**2.** An order arrives at time *t*, the boiler is cold, and both `heat_to_brew` and
`start_grind` are on the menu. What does `FixedOrderPolicy` fire, and when? Is it our
*baseline* (grind after heating) or our *optimised* policy (grind during heating)?

<details><summary>Answer</summary>

`heat_to_brew` at *t*, then `_react` asks again and `start_grind` is still on the menu, so it
fires at *t* too. Both run in parallel: this is the **optimised** policy. Brewing starts when the
slower one, heating, ends.

</details>

**3.** How would the baseline policy differ? One rule is enough.

<details><summary>Answer</summary>

While heating is still running, it does not pick `start_grind`: it returns `None` and waits.
When `temp_reached` arrives, the engine asks again and grinding starts. This policy would be the
first one to use the state `s`.

</details>

**4.** Can a policy make the machine unsafe?

<details><summary>Answer</summary>

No. It only picks from the menu, which contains only safe events. Policies change the timing,
never safety, and the net's verification covers all of them (lesson 4).

</details>

## Read more

- [ADR 0012](../decisions/0012-simulator-architecture.md): why the simulator is built this way
- [sim/README.md](../../sim/README.md): the files of the simulator
