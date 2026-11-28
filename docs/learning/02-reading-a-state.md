# Lesson 2: Reading a state

**Goal:** look at a marking and say in words what the machine is doing. About 30 minutes.
Needs lessons [0](00-petri-net-basics.md) and [1](01-plant-and-controller.md).

## The state is the marking

The state of the machine is written `s = (m, r, c, F, p)`:

| Part | Meaning | Read it from |
|---|---|---|
| `m` | mode: `off`, `ready`, `preparing` | `machine__off` marked → `off`. Otherwise: `drink_done` empty → `preparing`, else `ready` |
| `r` | resources: boiler, pump, brew unit, cup | `boiler__*`, `pump__*`, `brew_unit__*`, `cup__*`: exactly one of each group is marked |
| `c` | consumables: water, milk, beans, grounds | `water_available`, `milk_available`, the tokens in `beans_available`, and 5 minus the tokens in `bin_space_available` |
| `F` | active faults | `fault__*` places |
| `p` | the current order | the `recipe__*` places and the operation places (`*_started`, `*_ended`, `*_failed`) |

The full table is in [semantics](../domain/semantics.md), section 1.

## The method: read, do not predict

To read a state, look only at **what is marked now** and look up what each place means. Do not
reason about what could happen next: that comes later.

Two words to keep apart:

- **marked**: the place has a token in *this* state;
- **reachable**: the net *can get to* some state, from the start.

## An order is a set of tasks

An order puts one token per **task** into the `recipe__*` places. An espresso has three tasks:
heat, grind, brew. They are not one sequence: heating and grinding can run **in parallel**, and
brewing waits for **both** (a *join*). An americano adds `recipe__hot_water`, a cappuccino adds
`recipe__steam_heating` and `recipe__milk`. So you can tell the drink from the task places.

Each operation has its own places for its progress: `grinding_started` (running),
`grinding_ended` (done), `grind_failed`. The same for brewing and steaming.

## Exercise

Here is a real marking of the net. Places not listed have no token.

```text
beans_available*2  bin_space_available*3  boiler__brew  brew_unit_used  brewing_failed
cup__full  fault__water_empty  milk_available  pump__busy
recipe__brewing  recipe__milk  recipe__steam_heating
```

Answer the questions below. Use the table above, and `nd` to look at the arcs.

## Questions

**1.** What is the mode `m`? Which places tell you?

<details><summary>Answer</summary>

`preparing`. `machine__off` is not marked (the machine is on), and `drink_done` is not marked
(an order holds the one-drink permit).

</details>

**2.** Which drink is being made?

<details><summary>Answer</summary>

A cappuccino: only `order_cappuccino` creates `recipe__steam_heating` and `recipe__milk`.

</details>

**3.** How many bean portions are left, and how many coffee pucks are in the grounds bin?

<details><summary>Answer</summary>

2 bean portions (`beans_available*2`). The bin has 5 slots and 3 are free, so 2 pucks are in it:
the grounds are counted backwards.

</details>

**4.** What went wrong? Tell the story of the last two events.

<details><summary>Answer</summary>

`CE__start_brew` started brewing: it filled the cup (`cup__full`), used the brew unit
(`brew_unit_used`) and reserved the pump (`pump__busy`). Then the water ran out during brewing:
`OE__water_empty_brewing` marked the fault (`fault__water_empty`) and stopped the brew in the
same step (`brewing_failed`).

</details>

**5.** `pump__busy` is marked, but `brewing_started` is not, so nothing is pumping. What does
"busy" mean here?

<details><summary>Answer</summary>

**Reserved**: the pump is held for this brew while it waits for water. After `refill_water`,
`CE__restart_brew` continues the same brew. See issue N7 in [model/README.md](../../model/README.md).

</details>

**6.** Which events can happen next? For each, say whether it is controllable. One of them is a
known problem: which one, and why?

<details><summary>Answer</summary>

Three:

- `OE__refill_water` (uncontrollable): the user refills the tank.
- `OE__milk_empty` (uncontrollable): the milk can still run out. Not `OE__milk_empty_steaming`,
  because steaming is not running.
- `CE__empty_cup` (controllable): it needs only `cup__full`. But emptying the cup now throws the
  espresso away before the milk goes in. This is known issue N1: the net allows it, but it should
  not.

So the only thing the controller *can* do here is the wrong thing. A correct controller waits.

</details>

## Read more

- [Semantics](../domain/semantics.md), section 1: the full mapping from places to the state
- [model/README.md](../../model/README.md): the structure of the net and its known issues
