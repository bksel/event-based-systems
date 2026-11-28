# Lesson 4: The net and the simulator

**Goal:** know why the project has two models of the same machine, and how they are kept in
agreement. About 20 minutes. Needs lessons 0–3.

## Two models, two jobs

| | Petri net (Tina) | Simulator (Python) |
|---|---|---|
| Time | none: events happen in an order, without durations | yes: heating takes 45 s, brewing 25 s, … |
| Runs | **all** possible runs at once | **one** run at a time |
| Choices | every choice left open: heat first *and* grind first | a **policy** makes each choice |
| Good for | **proving** properties: S1–S6 and L1 hold in every run | **measuring**: preparation time, the GUI, experiments |

A question about all runs ("can the pump ever run dry?") goes to the net. A question about time
("how much faster is it to grind while heating?") goes to the simulator.

## The net is the reference

What the net satisfies holds in **every** run of the net. So if every run of the simulator is
also a run of the net, the simulator inherits those properties. When the two disagree, the
simulator changes ([ADR 0013](../decisions/0013-reduce-the-model-scope.md),
[ADR 0014](../decisions/0014-align-the-simulator-with-the-reduced-net.md)).

The net leaves every choice open, so it contains the runs of **every** policy at once. Any
policy that only picks safe, enabled events is covered by the verification already done.
Policies do not have to be verified one by one.

## Traces are the bridge

The simulator records each run as a **trace**: the list of its events. Replaying the trace in
the net, event by event, checks that the run is also a run of the net. If it replays, that run
satisfies S1–S6, by proof. Many random runs that all replay give good evidence for the runs not
tried.

This only works because the net and the simulator use the **same event names**: replay compares
names ([ADR 0014](../decisions/0014-align-the-simulator-with-the-reduced-net.md), D1). And it
only goes one way: every simulator run must be a net run, not the other way round.

Two traps when replaying:

- **Bounds must match.** The net has 4 bean portions and 5 bin slots. A simulator run with a
  bin of 10 can make more drinks before `bin_full` than the net allows. Traces for replay are
  produced with the net's bounds.
- **The net allows more.** With real durations some orders of events never happen in the
  simulator (a 10 s grind always ends before a 45 s heating). The net still allows them. That is
  fine: only *simulator ⊆ net* is needed.

## Exercise: find a disagreement

The simulator's run in lesson 1 starts with:

```text
0.0s  plant       power_on
0.0s  controller  heat_to_brew
```

Replay these two events in the net:

```sh
play model/model.ndr
```

Fire `OE__power_on`, then try `CE__heat_to_brew`. `play` answers:

```text
eval error: transition CE__heat_to_brew not firable from current state
```

## Questions

**1.** Why can `CE__heat_to_brew` not fire after `OE__power_on`? Look at its inputs in `nd`.

<details><summary>Answer</summary>

It needs a token in `recipe__heating_to_brew`, and only an order puts one there. In the net the
boiler heats only for an order. The simulator heats up at power-on.

</details>

**2.** So which model is wrong, and which decision says so?

<details><summary>Answer</summary>

The simulator: the net is the reference. ADR 0014, D2: `power_on` leaves the boiler cold, and
the boiler heats only for an order. Aligning the simulator is task A4.

</details>

**3.** Why can Tina not tell us which policy is faster?

<details><summary>Answer</summary>

The net has no time: it knows the order of events, not how long they take. Durations exist only
in the simulator (`sim/espresso/params.py`).

</details>

## Read more

- [Scope alignment plan](../project/scope-alignment-plan.md): every difference between the net
  and the simulator today
- [ADR 0014](../decisions/0014-align-the-simulator-with-the-reduced-net.md): the decisions that
  close them
