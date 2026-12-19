A guide to Rattle
**Dudley lends me the pencil**

“Show me where you went wrong,” he says, handing me the order pad. I pass it back so he can read it while I correct the numbers.

“Which numbers am I reading? The ones you’ve corrected or the ones you’re going to correct?”

Try arranging the loans. We can both read the pad. For the correction I need exclusive access. Once I’ve finished writing, he can read again. He keeps the pencil until I explain why I need it.

@@ Setting up a crate
**Three envelopes**

Dudley labels them “What I did,” “What I promised” and “How you can tell.” I give him the job of writing a caller. Which envelopes will he open?

“Where did you put the promise?”

The clauses are on the function in the source. A name in a clause may send him to the specifications. He slides the proofs back across the table unopened.

“Keep those. If you change the way you search tomorrow, I’d like to go on using the same promise.”

@@ Starting without proofs
**A perfectly safe breakfast**

I run the lookup on two rows in reverse ticket order. For ticket 41 it returns the order at position zero. Every access was in bounds.

“Does your test pass?” asks Dudley.

It checks that we found an order.

He puts a finger over the coffee column. “I can pass that test with my eyes shut.”

Change the test to compare the returned ticket with 41. Now it catches this permutation. What would make the same demand of every successful lookup? Keep that question beside the next example.

@@ Contracts
**A maximum with an accomplice**

“Your answer must be at least as big as either ticket,” Dudley dictates. “There. I’ve saved you the trouble of defining larger.”

I return 255 for 41 and 43.

He scratches out a line. “And it must be one of the two tickets.”

Try to cheat him again. Picking 41 breaks the first condition. Picking 255 breaks the second. For equal inputs you have just one possible value. Together his conditions describe the same answer as the mathematical maximum. The café search needs a similar pair of questions. Does the answer come from the orders, and does its ticket match?

@@ Invariants and models
**Two pastries short**

We pack pastries in pairs. Dudley starts with six and sells a pair. The stock is even. I quietly eat another pair. Still even.

“Excellent invariant,” he says. “Where are my pastries?”

The invariant lets the next clerk pack the remaining stock in pairs. To balance the till we need a statement connecting the count before a sale to the count afterward. Ask what the model records. If it records only a number, it can tell us how many pastries are missing. It can’t tell us who ate them.

@@ Proofs
**The line through the list**

Dudley draws a line above the first row of the order pad. “I haven’t seen 41 above this line.”

What makes that true? There are no rows above it. We inspect the next ticket. If it differs, move the line down one row. Every earlier row still differs and we’ve just checked the new one. If it matches, we’ve found the first match.

“Suppose you leave the line where it is all morning?”

His sentence stays true. Count the rows below the line as well. Each unsuccessful step must reduce that count. At zero the sentence covers the entire pad. Now we can explain an unsuccessful search to a disappointed customer.

@@ Axioms
**One small favor**

“Couldn’t we assume the tickets are in order?”

Who can check that fact? The clerk who constructs the list, or the caller about to search it. Put the condition where that person has to establish it. A model of the café with a sort button gives us an immediate reason to distrust a blanket assumption.

Dudley turns the pad upside down. “I’d rather you asked me each time.”

@@ Operators need proofs
**Yesterday’s ticket**

Our first ticket today is 41. Someone presents 40. Dudley writes down the subtraction and frowns.

“Minus one. How do you file that in an unsigned byte?”

Check the lower bound before subtracting. Now try 44 against a two-row list starting at 41. The subtraction succeeds and the index is still out of range. There are two separate obligations here, even before we ask what’s in the cup.

@@ Types are linear unless they implement `Drop`
**The unredeemed voucher**

Imagine a voucher we have to consume explicitly. The happy path exchanges it for coffee. Dudley traces the other path with his pencil. “No decaf. Where does my voucher go?”

A refund operation could consume it. Returning it to the customer could transfer ownership. Simply reaching the end of the function with the voucher still in hand is exactly the oversight a linear type can expose.

“And if you lock it in the safe forever?”

He’s found the limit. We still owe him an argument that he’ll eventually get served.

@@ Panics abort
**The till drawer**

Our clerk plans to close the drawer in a destructor. I ask Dudley to mark the last line we know will run if a panic occurs just after the drawer opens.

He puts the pencil down on “opens.”

A recovery plan that depends on a destructor running during unwinding has lost its essential step. On restart, the clerk needs a way to discover the state of the drawer.

@@ Monomorphization is optional
**Counting machines**

I draw two boxes for two uses of a generic function, one for small ticket numbers and one for large ones.

“Did you count those in the executable?” Dudley asks.

I counted the types at the call sites. The compiler can share an implementation and pass layout information to it. To answer a question about code size we’d have to inspect the particular build.

@@ Every type has a size
**A short slip for a long queue**

I show him a slice of two orders and another of two hundred. “Which reference needs more room?”

“The second one,” he says. Then he writes a shelf number and a count on two identical slips. “Ah. Which thing did you ask me to measure?”

The orders occupy different amounts of space. The two slice references have the same size. The length travels with the address.

@@ Threads
**Two clerks, two keys**

The cashier holds the till key and waits for the stock key. The baker holds the stock key and waits for the till key. Dudley lets them stand there while he finishes his toast.

“Give the till level two and stock level one. Who broke the rule?”

The baker tried to go up from one to two. Have both acquire the till first whenever they need both. A clerk waiting for the till then holds no stock key that the other needs. Draw the two arrows again and see which one has disappeared.

@@ Pinning and async
**The address on the receipt**

While we wait for the grinder, Dudley pencils an arrow from one part of our order form to another. I photocopy the form and put the original away.

“Where does your arrow point?” I ask.

“On paper? The same place on the copy. If that’s an address you wrote down, it points into the old form.”

A suspended computation can carry just such a reference into its own storage. When polling resumes, moving that storage could leave the reference pointing behind. Now reread the rule about fields. Which fields can a caller count on staying put along with the enclosing value? Look for the explicit pin marking.

@@ SIMD
**The tray of four**

Dudley lays out four counters, each an unsigned byte, showing 3, 9, 255 and 0. We add one in every lane. He predicts 4, 10, 256 and 1.

I give him a counter with room for eight bits. He rolls the third one over to zero.

“Does the fourth one get the carry?”

Each lane computes independently. The fourth stays at one. If the café needs exact counts, we have to establish enough room in every lane ourselves. A successful vector addition can quietly lose a whole day’s sales.

@@ Other features
**The relief clerk**

“Give me any procedure for making a drink,” I say. “I’ll call it for every order.”

Dudley hands me one that requires steamed milk. The first order is black coffee.

What did I leave out of the agreement? Either the caller must establish the particular procedure’s precondition each time, or I must ask for a procedure I can always call. Look back at the bound on closures. Which choice did it make?

@@ What is missing
**The last receipt**

The cashier has fixed our lookup. She shows us a test with the rows reversed and a proof about the search. Dudley asks her to circle the line that sends the result to the printer.

It calls a foreign routine. The promise we’ve given that routine says it prints the supplied ticket. What evidence have we got for that promise?

“Yesterday,” says the cashier, “I printed a hundred of them.”

That’s useful evidence. We can also inspect the routine, or replace it with code whose behavior we can establish. Until then we should write down exactly where we relied on the promise.

The printer chatters. Dudley checks the number against his receipt, then watches the cashier put the label on the cup.

“Forty-one,” he says. He lifts the lid and takes a sip.

I ask if it’s decaf.

“Ask me at three in the morning.”
