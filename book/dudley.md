# Dudley gets the wrong coffee

*A guide to Rattle for people who already have Rust and Lean*

![Dudley at his café table, looking for the pencil behind his ear.](../cover/dudley-cafe.png)

**Meet Dudley.** A regular at a café on West 72nd Street, Dudley can lose the pencil behind his ear and still spot a missing case in your proof. In a Dudley edition he takes the other chair. He tries the next line before we explain it, objects when we skip a step, and occasionally makes a mistake worth keeping. Try answering him before you read on.

*Portrait from [Functional Programming in Lean for Functional Programmers, Edition 2D](https://firstpair.org/read/fpilfp/2d/), created with [OpenAI’s image generator](https://github.com/firstpair/fpilfp/blob/734f0db7/docs/Dudley.md).*

At a café on West 72nd Street Dudley orders a decaf and I order a regular. The cashier writes 41 on his receipt and 42 on mine. The screen behind the counter says

| Position | Ticket | Coffee |
|---|---|---|
| 0 | 41 | decaf |
| 1 | 42 | regular |

We’re writing the little program that tells the person at the machine which coffee to make. Give it a ticket and it looks up the order.

You know how to do this with a list. Look for the first order whose ticket equals the number on the receipt. Return the order if you find one. Leave room in the answer for the possibility that you didn’t.

The cashier has a quicker way. The tickets go up by one. Subtract the first ticket on the screen from Dudley’s ticket and use the difference as a position.

Try 42. You get 1. Now try 41.

> **Dudley saves us a subtraction**
>
> “Why not Rust? I have a little thing in Rust that does this. I forget what it’s called. You give it a position and it gives you a coffee or it gives you nothing.”
>
> The method is `get`. What position will you give it?
>
> “Zero. I’m forty-one.”
>
> The cashier taps the heading marked Coffee. The screen sorts alphabetically. Decaf still comes first.
>
> “Tap it again.”
>
> Regular comes first.
>
> “You see, I could have saved you the subtraction. Give everybody the first cup. It’s equally safe.”

Rust’s slice `get` has kept its promise. Position 0 exists and we got the order at position 0. Try writing down the promise you thought you bought.

## Why not Rust?

Keep Rust for a moment. With two orders we can afford to search. Use `iter().find(...)` with a predicate that compares the two ticket numbers. The result has type `Option<&Order>`. You can borrow the order if the search succeeds. You have to allow for failure.

Change the predicate so it accepts every order. The type stays the same. Change it so it rejects every order. Same type again.

Here’s a first attempt at a contract for the search.

*Whenever the search returns an order, its ticket is the requested ticket.*

Which of our two bad predicates can we rule out?

The first fails on the reversed screen when we ask for 41. The second passes on every screen. Read the word *whenever* again. A search that always comes up empty has made remarkably few commitments.

Add a second clause.

*Whenever the search comes up empty, no order on the screen has the requested ticket.*

Now put two orders with ticket 41 on the screen, one regular and one decaf. Either answer meets both clauses. If we want the first match, we owe the reader a few more words. If the café promises unique tickets, we owe the programmer who maintains the list a new job.

This is a good place to decide how much work the café can afford. A search in Rust and a test that reverses the rows would be a reasonable afternoon’s work. Keep that test. It took us a while to think of it.

Rattle lets us make a further demand. For a verified build, have the compiler produce the questions that must be answered about the implementation, and have a proof checker check the answers. We can ask for both clauses over every list the contract admits.

We still have to think of the second clause.

## Why not Lean?

Put the coffee aside. Take a list of orders and a ticket number. In Lean we can define a search by cases on the list and prove both clauses by induction.

Start with the second clause. On the empty list there’s nowhere for a match to hide. On a nonempty list, look at the first ticket. If it matches, the search succeeds and we’re finished with the case in which it fails. If it differs, a failed search of the whole list means the search of the tail failed. The induction hypothesis rules out a match in the tail. We checked the head ourselves.

> **Dudley asks for his list back**
>
> “Why not Lean? I followed that. I’m a little annoyed, frankly. I’d been saving the afternoon for induction.”
>
> Good. Let’s use your theorem. The cashier kept the subtraction.
>
> “On my list?”
>
> On your list.
>
> “I’d like to withdraw my theorem from the café. It’s still perfectly good. I have another use for it.”

There are two functions on the table. We can keep the slow one as a specification. Then we have a useful theorem to aim for. Under conditions we’ll spell out, the quick one gives the same answer as the slow one.

We could do that proof in Lean too. The Rattle repository even includes a [compiler proved in Lean](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56/x86-model/x86-demo) whose theorem reaches x86 machine code. If you like Lean, go and see how far it gets.

Rattle’s own compiler generates obligations in **AnTT**, the proof assistant used for its program logic and backend proofs. AnTT checks and caches individual declarations. Its designers favored predictable proof search even where that costs the writer extra annotations. A Lean theorem would need a checked connection to the particular obligation AnTT asks us to discharge.

What does one of those obligations look like?

## The missing order

Go back to the subtraction. Allow the cashier to finish one order while we’re talking. Start with 41, 42, 43 in that order. Finish 42 and close up the gap.

| Position | Ticket | Coffee |
|---|---|---|
| 0 | 41 | decaf |
| 1 | 43 | espresso |

Ask for 42. The difference is 1. The position is in bounds. We hand somebody an espresso. Ask for 43. The difference is 2. We report that the espresso doesn’t exist.

One short list has broken both halves of our contract. We didn’t even sort it.

Here’s a condition strong enough for the shortcut. On a nonempty screen, **the ticket at each position equals the first ticket plus that position**, using mathematical arithmetic. On an empty screen, return no order. Otherwise reject a ticket smaller than the first before subtracting. Reject a difference at least as large as the length before indexing.

Try the proof in the other direction. Suppose the ticket we want occurs at position *j*. Its number is the first number plus *j*. Subtract the first number. We get *j* back. Since *j* was a position on the screen, the bounds check must succeed. That’s the bit of reasoning that rules out a false report of an empty result.

In Rattle, ordinary unsigned subtraction asks us to prove it won’t underflow. Indexing asks us to prove the position is in bounds. The two guards supply those facts. The extra condition about tickets earns its keep when we prove which **order** we got.

A function can demand that condition in a `requires` clause. Now every caller must establish it. The cashier who removed 42 has an excellent reason to object.

For this café I’d keep the search.

## Where the proof goes

Open the [Rattle guide](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/GUIDE.md) at *Contracts*. Its example takes two unsigned bytes and returns the larger one. For a minute, let 41 and 43 be the two numbers. The implementation compares them and returns 43.

The contract says the result equals the value of a mathematical function called `specs.larger`. The equality lives in an `ensures` clause. The program pays for one comparison. Nobody runs a second implementation of maximum at the counter.

Look in the example crate’s [specs](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/programs/separate/a/specs/Lib.antt) folder for the meaning of “larger.” Look in [proofs](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/programs/separate/a/proofs/Lib.antt) for the answer to a question the compiler generated. The question has a name, `needs.max-needs`. It’s a record type with a field called `returns`.

The proof gets to know which way the comparison went. In one branch the second number is larger. In the other the first is at least as large. An arithmetic tactic finishes each branch. Try equal numbers. Which branch did you use? Where did equality go?

Follow a verified program a little farther. Rattle gives a precise meaning to its intermediate code, called MIR. The proof obligations concern that code. The backend proofs carry guarantees down to the executable bytes under the assumptions in the [threat model](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/THREAT_MODEL.md). To find out what the whole program promises, read the contract of `main`. A lovely theorem about a search leaves plenty of room for the caller to print the wrong receipt.

> **Dudley takes delivery**
>
> “Suppose I read the whole thing. Suppose it says forty-one, decaf. How far down do I have to read before I can drink it?”
>
> We can describe the bytes the program asks Linux to write to the printer.
>
> “Fine. I’ll stand by the printer.”
>
> The man at the machine puts down two cups. Dudley takes the slip marked 41 and waits.
>
> “I’m watching to see which one he sticks it on.”
