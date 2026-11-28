# Lesson 0: Petri net basics

**Goal:** read the diagram of our net and predict what can happen next. About 30 minutes,
including the exercise.

Our coffee machine is modelled as a **Petri net** in `model/model.ndr`. You can open it in `nd`
(the drawing tool) or step through it in `play` (in the terminal). Both come with Tina, see
[model/TINA.md](../../model/TINA.md) for installing it.

## The five symbols

| In the diagram | Name | Meaning |
|---|---|---|
| ○ circle | **place** | A condition the machine can be in: "water available", "boiler is cold" |
| ● dot inside a circle | **token** | "This condition holds right now". A number instead of a dot means several tokens: `beans_available` with **4** means four portions of beans |
| □ square | **transition** | An **event**: something that happens, like `power_on` or `start_grind` |
| → arrow | **arc** | Connects a place and a transition. Its direction matters, see below |
| ─o arrow ending in a small circle | **inhibitor arc** | "Only if this place is **empty**" |

The places that hold tokens at a given moment are called the **marking**. The marking is the
state of the machine.

## What the arrows mean

**Place → transition (input):** the event **needs** a token in this place, and **takes** it when
it happens.

**Transition → place (output):** when the event happens, it **puts** a token in this place.

Example: switching the machine on.

```text
   before                         after
   (●) machine__off               ( ) machine__off
         │                              │
         ▼                              ▼
   [OE__power_on]                 [OE__power_on]
         │                              │
         ▼                              ▼
   ( ) boiler__cold               (●) boiler__cold
```

The token moves from "machine is off" to "boiler is cold". That is the whole idea: **events move
tokens between conditions**.

**Arrows in both directions (read arc):** the event needs the token but **gives it back**.
Example: `CE__start_steam` and `milk_available`. You cannot steam without milk, but starting to
steam does not use the milk up.

**Inhibitor arc (─o):** the event may only happen while that place is **empty**. Example:
`OE__beans_empty` has an inhibitor arc from `beans_available`: the sensor reports "beans empty"
only when no bean tokens are left.

**A number on an arc** moves that many tokens at once. `OE__refill_beans` puts **4** tokens into
`beans_available`.

## The one rule

> A transition can **fire** when **every** input place has a token and **every** inhibitor place
> is empty. Firing **takes** one token from each input place and **puts** one into each output
> place.

Everything else is applying this rule again and again. The most common mistake is to check one
input, see that it has a token, and stop. Check **all** of them.

## The names

Every transition name starts with a prefix:

- `CE__` (controllable event): the **controller** decides when it happens, e.g. `CE__start_grind`.
- `OE__` (observable event): it **happens to** the machine, from the user or a sensor, e.g.
  `OE__order_espresso`, `OE__water_empty`.

Lesson 1 explains why this difference matters so much.

## Exercise: play with it

In the repository folder, start the net in the terminal:

```sh
play model/model.ndr
```

`play` shows the marking (`state 0: ...`) and the transitions that can fire (`firable: ...`).
Type `f` and a transition name to fire it, `q` to quit. Names must be exact, including the two
underscores.

Fire `OE__power_on`, then `OE__order_espresso`. You should see:

```text
state 0: beans_available*4 bin_space_available*5 brew_unit__empty cup__empty drink_done machine__off milk_available pump__idle water_available
firable: OE__milk_empty OE__power_on OE__water_empty

? f OE__power_on
state 1: beans_available*4 bin_space_available*5 boiler__cold brew_unit__empty cup__empty drink_done milk_available pump__idle water_available
firable: OE__milk_empty OE__order_americano OE__order_cappuccino OE__order_espresso OE__water_empty

? f OE__order_espresso
state 2: beans_available*4 bin_space_available*5 boiler__cold brew_unit__empty cup__empty milk_available pump__idle recipe__brewing recipe__grinding recipe__heating_to_brew water_available
firable: CE__heat_to_brew CE__start_grind OE__milk_empty OE__water_empty
```

Now try to order a second drink, `f OE__order_americano`. Then keep firing transitions until the
espresso is done and the order buttons are back in the `firable` list. Open the net in `nd` next
to it and find each transition you fire.

## Questions

Try each one before opening the answer.

**1.** In state 1, `OE__power_on` is no longer in the `firable` list. Why?

<details><summary>Answer</summary>

Its only input place, `machine__off`, has no token any more: firing `OE__power_on` took it. So
the machine can be switched on only once.

</details>

**2.** In state 2, `OE__order_americano` cannot fire (`play` says "not firable"). Which input
place is empty?

<details><summary>Answer</summary>

`drink_done`. Every order takes its token, and only the end of the drink gives it back. It works
like a single key: one drink at a time.

</details>

**3.** Ordering the espresso put tokens into three places. What do they mean, and which two
transitions became firable because of them?

<details><summary>Answer</summary>

`recipe__heating_to_brew`, `recipe__grinding` and `recipe__brewing` are the three tasks of an
espresso still to do. `CE__heat_to_brew` and `CE__start_grind` became firable: heating and
grinding can both start, in either order or together. Brewing has to wait for both.

</details>

**4.** A place with an inhibitor arc to a transition holds one token. Can the transition fire?

<details><summary>Answer</summary>

No. An inhibitor arc allows firing only while its place is **empty**.

</details>

**5.** In `nd`, find `CE__start_grind`. How many bean tokens does one grind use, and what happens
to `brew_unit__empty`?

<details><summary>Answer</summary>

One: `beans_available` is an input, so each grind takes one token (4 → 3). `brew_unit__empty` is
also an input, and the transition puts a token into `brew_unit__loaded`: the brew unit goes from
empty to loaded.

</details>

## Read more

- [model/README.md](../../model/README.md): what each part of the net does, and its known issues
- [Glossary](../domain/glossary.md)
