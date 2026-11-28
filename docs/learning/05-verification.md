# Lesson 5: Verification

**Goal:** know how we prove that the net is safe and recoverable, and what a counterexample is.
About 30 minutes. Needs lessons 0–4.

## The reachability graph

In `play` you follow **one** path: one firing after another. Now follow **every** firable
transition from **every** state, until no new marking appears. The result is the
**reachability graph**:

- **nodes**: every marking the net can ever reach;
- **edges**: one firing each.

This only ends because the net is **bounded**: no place can grow forever (at most 4 beans, 5
bin slots, one token elsewhere). Tina checks that first, so the graph is **complete**: it really
contains every reachable state. Once the graph is complete, checking every node is a proof.

Build it yourself:

```sh
tina -R -s 0 model/model.ndr
```

```text
# net model, 38 places, 35 transitions, 167 arcs                       #
# bounded, not live, not reversible                                    #
# abstraction        count      props      psets       dead       live #
#      states        14012         38          ?          0      13776 #
# transitions        57874         35          ?          0         33 #
```

14,012 states, 0 of them dead (no deadlock).

## Two kinds of property

**Safety: something bad never happens.** S1, "the pump never runs without water", is a property
of a single state: `brewing_started` marked and `water_available` not. To prove it, check all
14,012 states. To refute it, **one** bad state is enough, and the path from the start to it is a
**counterexample**.

**Recoverability: something good is always still possible.** L1, "from every state the machine
can get back home" (on, no order, no faults), is not about one state but about the **paths
leaving** each state. It fails if some state has **no** path home. That can be a **deadlock**
(nothing can happen) or a **livelock** (things keep happening, but never lead home). Faults and
refills can almost always happen in our net, so a broken model would show up as a livelock, not
a deadlock. That is why L1 has its own check.

Tina's **"not reversible"** means the **initial** marking (machine off) is never reached again.
That is expected: nothing switches the machine off. It does not contradict L1, which is about
the **home** state.

## A real counterexample

The first version of the net broke S1. The shortest counterexample was:

```text
power_on → order_americano → heat_to_brew → start_grind → grind_done →
temp_reached_brew → start_brew → water_empty
```

After the last step the pump was still running without water: `water_empty` only marked the
fault, and a separate transition stopped the brew later. The fix (N8) made `water_empty` stop
the brew **in the same step**. The graph shrank from 18,716 to 14,012 states: adding an arc adds
a condition, and a condition can only remove behaviour.

## Exercise: check a property with Tina

`selt` checks a formula on the reachability graph. `[]` means "always", `-` means "not", `/\`
means "and". Build the graph into a file, check S1, then delete the file:

```sh
tina -R -s 0 model/model.ndr net.ktz
selt -q -b net.ktz -f "[] - (brewing_started /\ - water_available);"
```

```text
TRUE
```

Then run all the checks the project has, as every `just check` does:

```sh
just test -k petri
```

## Questions

**1.** Your `play` runs visit maybe 30 states. Why can Tina say "S1 holds" with certainty?

<details><summary>Answer</summary>

It visits **every** reachable state, and the net is bounded, so that list is complete. A `play`
run only shows that one path is safe.

</details>

**2.** What would you need to show that L1 is violated?

<details><summary>Answer</summary>

A reachable state from which **no** path leads home: a deadlock, or a livelock (a group of
states the machine can move around in forever without reaching home). One path is not enough:
it is a claim about all paths from that state.

</details>

**3.** A teammate sees "not reversible" and says "so L1 fails". What do you answer?

<details><summary>Answer</summary>

"Reversible" is about the initial marking (machine off), which is never reached again, as
expected. L1 is about the home state (on, idle, no faults), and that one is reachable from every
state: `tests/test_petri_net.py` checks it.

</details>

**4.** Write the `selt` formula for S3, "the steamer never runs without milk". Check it.

<details><summary>Answer</summary>

`[] - (steam_started /\ - milk_available);` It prints `TRUE`.

</details>

## Read more

- [model/README.md](../../model/README.md), "Verification status": every result, the formulas,
  the counterexamples and the fixes
- [tests/test_petri_net.py](../../tests/test_petri_net.py): how the checks are done
