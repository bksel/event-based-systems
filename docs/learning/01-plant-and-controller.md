# Lesson 1: Plant and controller

**Goal:** know who causes each event in the machine, and what the controller can and cannot do.
About 20 minutes. Needs [lesson 0](00-petri-net-basics.md).

## Two kinds of events

Our system has two parts:

- the **plant**: the coffee machine itself, its user and its sensors;
- the **controller** (also called the **supervisor**): the logic that decides what the machine
  does next.

Every event belongs to one of them:

| Kind | Who decides | Examples | Prefix in the net |
|---|---|---|---|
| **controllable** (`E_con`) | the controller | `start_grind`, `start_brew`, `heat_to_brew` | `CE__` |
| **uncontrollable** (`E_obs`) | the plant: the user, a sensor, the physics | `order_espresso`, `grind_done`, `water_empty`, `refill_water` | `OE__` |

"Uncontrollable" means both directions: the controller can neither **cause** such an event nor
**prevent** it. It can only react to it.

## A run, event by event

The simulator can make one espresso and print every event. Run it in the repository folder
(after `just setup`):

```sh
uv run python sim/examples/basic_run.py
```

```text
   0.0s  plant       power_on         -> mode heating
   0.0s  controller  heat_to_brew     -> mode heating
  45.0s  plant       temp_reached     -> mode ready
  60.0s  plant       order_espresso   -> mode preparing
  60.0s  controller  start_grind      -> mode preparing
  65.0s  plant       cup_placed       -> mode preparing
  70.0s  plant       grind_done       -> mode preparing
  70.0s  controller  start_brew       -> mode preparing
  95.0s  plant       brew_done        -> mode preparing
  95.0s  controller  eject_grounds    -> mode ready
```

Each line: simulated time, who fired the event, the event, the machine's mode afterwards.

> The simulator still implements an older, larger scope than the net (task A4 on the
> [taskboard](../project/taskboard.md) aligns it). That is why it heats up at power-on and has a
> `cup_placed` event. The ideas in this lesson do not depend on that.

Three patterns to notice:

1. **The controller starts things, the plant finishes them.** `start_grind` (controller, 60 s),
   then `grind_done` (plant, 70 s). The controller decides when grinding *starts*. When it *ends*
   is decided by the machine.
2. **The controller only reacts.** Every controller event has the same time as the plant event
   before it. The controller wakes up on an event, decides, and waits again. This is what
   *event-based* control means.
3. **The controller also holds back.** The order comes at 60 s, but brewing only starts at 70 s:
   it needs ground coffee first. A large part of the controller's job is *not* doing things until
   they are safe.

## Waiting is not being stuck

After the espresso, the simulator lists what can happen next:

```text
possible next events: beans_empty, bin_full, brew_unit_removed, cup_removed, flow_error,
milk_empty, order_americano, order_cappuccino, order_espresso, overheat, tray_full,
water_empty, water_low
```

All of them are uncontrollable. The controller has nothing to do and waits for the user or a
sensor. That is normal. It would only be a problem if **no** event at all were possible: a
**deadlock**, where the machine is stuck forever.

## Questions

**1.** In the run, the cup is placed at 65 s, but brewing starts only at 70 s. What was the
controller waiting for?

<details><summary>Answer</summary>

For the ground coffee: `grind_done` at 70 s. Brewing needs both a cup and ground coffee.

</details>

**2.** The controller started the brewing. Why is `brew_done` a *plant* event?

<details><summary>Answer</summary>

The controller cannot decide when brewing is finished: that depends on the machine (25 s in the
simulator). It can only observe the end. So `brew_done` is uncontrollable.

</details>

**3.** Only one order can be in progress at a time (requirement S6). Orders are uncontrollable,
so the controller cannot block them. What blocks a second order? Look at the inputs of
`OE__order_americano` in `nd`.

<details><summary>Answer</summary>

The machine itself. Every order takes the single token of `drink_done`, and only the end of the
drink gives it back. Without the token the order transition cannot fire. S6 is enforced by the
plant, not by the controller.

</details>

## Read more

- [Event catalogue](../domain/events.md): every event and whether it is controllable
- [System overview](../domain/system-overview.md)
