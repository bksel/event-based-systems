# Lesson 3: EF, next_state and safe

**Goal:** know the three functions the course uses to describe a controlled system, and how the
controller uses them to decide. About 25 minutes. Needs lessons 0–2.

## EF and next_state: you have used them already

**`EF(s)`**, the set of **enabled events** in state `s`, is the `firable:` line in `play`, read
as events. After switching on and ordering an espresso:

```text
state 2: ... recipe__brewing recipe__grinding recipe__heating_to_brew ...
firable: CE__heat_to_brew CE__start_grind OE__milk_empty OE__water_empty
```

`EF(s2) = {heat_to_brew, start_grind, milk_empty, water_empty}`.

**`next_state(s, e)`** is what one `f` command does: take the tokens from the inputs of the
transition for `e`, put tokens into its outputs. `next_state(s2, heat_to_brew)` is the next
state `play` shows.

## Transitions and events are not quite the same

`play` shows **transitions** (the squares). `EF` contains **events** (what happens in the real
machine). To get the event from a transition name:

1. note the prefix (`CE__` controllable, `OE__` uncontrollable), then drop it;
2. drop an ending that only tells transitions of the same event apart: `_from_steam`,
   `_brewing`, `_steaming`, `_espresso`, `_americano`, `_cappuccino`, and `_brew` / `_steam` after
   `temp_reached`.

Example, after brewing has started:

| Transition | Event | Who decides |
|---|---|---|
| `CE__empty_cup` | `empty_cup` | controller |
| `OE__brew_done` | `brew_done` | plant |
| `OE__milk_empty` | `milk_empty` | plant |
| `OE__water_empty_brewing` | `water_empty` | plant |

The water tank running empty is one real event. The net has two transitions for it because what
must happen differs: `OE__water_empty` when nothing is brewing, `OE__water_empty_brewing` when the
brew has to stop as well.

`next_state` is only well defined if no state enables **two** transitions of the same event.
That is checked automatically by `test_next_state_is_a_function` in `tests/test_petri_net.py`.

## safe: what the controller should allow

Imagine the machine with **no controller logic**: just hardware. The pump could physically run
with an empty tank. It would run dry and break, but nothing stops the motor. So "start the pump
only with water" is not physics: it is a **decision** of the controller, because of the safety
requirement S1.

Each condition of a transition is one of two kinds:

- **plant**: the machine cannot do it otherwise, or it is the recipe order (no brewing before
  grinding);
- **safety**: the machine *could* do it, but it would break one of the requirements S1–S6.

**`safe(s, e)`** collects the safety conditions of a controllable event `e`. For uncontrollable
events `safe` is always true: the controller cannot prevent them anyway.

## The controller's menu

Put together, the controller decides like this:

```text
menu   = the events in EF(s) that are controllable and safe
choice = the policy picks one event from the menu, or waits
```

When the menu has two items, the controller has a real choice. After an order, `heat_to_brew`
and `start_grind` are both on the menu: heat first, or both at once? That choice is conflict C2,
and the **policy** decides it (lesson 6). The code is the `decide` function in
[sim/espresso/controller.py](../../sim/espresso/controller.py), about 15 lines.

## Questions

**1.** After switching on, ordering an espresso, heating, grinding and starting the brew, `play`
shows:

```text
firable: CE__empty_cup OE__brew_done OE__milk_empty OE__water_empty_brewing
```

What is the controller's menu?

<details><summary>Answer</summary>

`{empty_cup}`: it is the only controllable event, and nothing makes it unsafe in the net. But
emptying the cup during brewing is wrong (known issue N1), so a good controller waits for
`brew_done` instead.

</details>

**2.** `CE__start_brew` needs `recipe__brewing`, `heating_to_brew_ended`, `grinding_ended`,
`brew_unit__loaded`, `pump__idle`, `cup__empty` and `water_available`. Which one is there
because of a safety requirement?

<details><summary>Answer</summary>

`water_available`, because of S1 ("the pump never runs without water"). Without it the hardware
could still run the pump. The others are plant or recipe conditions: without `grinding_ended`
there is simply no coffee to brew.

</details>

**3.** Why is `safe(s, water_empty)` always true?

<details><summary>Answer</summary>

`water_empty` is uncontrollable: the controller cannot prevent it, so there is nothing to allow
or forbid. The controller must be ready for any uncontrollable event (the property is called
*controllability*).

</details>

**4.** After a cappuccino the boiler is at `steam`. Order an espresso: `play` offers
`CE__heat_to_brew_from_steam`, not `CE__heat_to_brew`. Which event is it, and why does the net
need two transitions for it?

<details><summary>Answer</summary>

The event is `heat_to_brew`. `CE__heat_to_brew` takes `boiler__cold`, the other takes
`boiler__steam`: going to brewing temperature is a different physical action from cold (heating)
and from steam (cooling down). For the controller it is the same command.

</details>

## Read more

- [Semantics](../domain/semantics.md), sections 2–4: `EF`, `next_state` and `safe` for every
  event
- [Properties](../requirements/properties.md): S1–S6
