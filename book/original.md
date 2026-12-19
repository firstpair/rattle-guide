# A guide to Rattle

Rattle should feel familiar if you know Rust. Each value has a single owner, who can lend it to many readers with `&` or to one writer with `&mut`, and the language has structs, enums, pattern matching, generics, traits, closures and `async`.

The main difference is that Rattle asks for a proof wherever the type system can't show that code is safe. You can then use the same machinery to prove that your code is correct. Contracts and proofs are written in AnTT, a proof assistant similar to Agda or Lean, and we explain its syntax as we go. This guide covers the basics, and [the reference](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/REFERENCE.md) has the detailed rules and edge cases.

## Setting up a crate

A crate keeps its code, specifications and proofs in separate folders. To learn what a crate promises, you only need to read its contracts, its `specs/`, the definitions that they import, and its Bazel file, since AnTT checks the proofs for you.

| Path | Contents |
|---|---|
| `src/` | The code and its contracts, in `.rt` files. Code without contracts can also use `.rs` files. |
| `specs/` | The definitions that contracts use, written in AnTT |
| `proofs/` | The proofs, also written in AnTT |
| `lemmas/` | Proofs that other crates can import |
| `BUILD.bazel` | A `rattle_library` or `rattle_binary` rule |

```
load("@rattle//bazel:rules.bzl", "rattle_binary")

rattle_binary(
    name = "program",
    deps = ["@rattle//library/std"],
)
```

The crate's name is defined in its Bazel file, and its root is `src/main.rt` or `src/lib.rt`. See [`tests/outside`](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/outside) for how to use Rattle from your own Bazel module. If the crate uses `thread_local!` or has a constant or static that calls into the library, like `AtomicUsize::new(0)`, add `const_eval = True` to its rule.

Building a crate also verifies it, including its [`#[test]` functions](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/runner/README.md), and the build fails unless every proof checks, apart from any modules that its Bazel file lists as unproved. A passing build prints nothing about its proofs except for any axioms, and `o3 = True` in a binary's rule gives you an optimized executable. A build verifies the whole crate again after each edit, so we have a few ways to iterate faster.

- **Incremental checking**: `bazel run //PACKAGE:NAME.dev` only rechecks what changed, and adding `-- --only PREFIX` narrows it to specific functions. You still need a normal build to verify the whole program.
- **Skipping proofs**: `proved = False` in a rule skips its proofs and its dependencies' proofs, and a verified crate can't depend on it. `rattle build --unproved` also skips proofs, works without Bazel, and supports `--incremental` and `--watch`. Rattle makes no guarantees for these builds, even for safe code.

## Starting without proofs

The easiest way to get started is the Rust dialect, which you get from `#![dialect(Rust)]` or a `.rs` file. In this dialect, overflows and out of bounds indices panic, floats can be NaN, and every type that you declare can be dropped. For example, Rattle proves [this function](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/first_programs/word_frequency/src/main.rt) safe without any contracts or handwritten proofs.

```rattle
fn normalize(word: &str) -> String {
    word.chars()
        .filter(|c| c.is_alphabetic())
        .collect::<String>()
        .to_lowercase()
}
```

This only shows that the program is safe, so it may still panic, run forever or print the wrong answer. The two dialects can call each other, and [the dialect's README](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/dialect/README.md) describes how it differs from Rust. The rest of this guide is about plain Rattle.

## Contracts

A contract states what a function assumes and what it guarantees.

```rattle
#[total]
pub fn max(x: u8, y: u8) -> u8
    ensures { result ≡ specs.larger x y }
{
    if x < y { y } else { x }
}
```

The text within a clause's braces is an AnTT proposition, and it never runs. AnTT applies functions without parentheses, so `specs.larger x y` is like `specs::larger(x, y)`, and this clause reads "the return value equals the larger of `x` and `y`". The compiler puts the following names in scope for each clause:

- **Arguments**: Each of the function's parameters is available under its own name.
- **The return value**: An `ensures` clause calls it `result`.
- **Your specifications**: `specs` is the crate's own AnTT library, from its `specs/` folder. Clauses can't call Rattle functions, so this is where you define the vocabulary for your contracts.
- **Your types and constants**: `types` has the AnTT definitions that the compiler generates for them, such as `types.LIMIT`.
- **A prelude**: [Common definitions](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/compiler/proving/statements/README.md#the-prelude) for numbers, lists and logic are always available, and [`ghost { from .. use .. };`](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/REFERENCE.md#imports) imports more.

Clauses work with mathematical values, so a `u8` is a natural number and a `Vec` is a list. We write `≡` for equality, `×` for "and", `⊎` for "or" and `→` for "implies". Signed integers have type `ℤ` and their own operators, as in `x <ℤ pos 100`.

Here is `larger`, from the crate's [`specs/Lib.antt`](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/programs/separate/a/specs/Lib.antt).

```antt
from Prim.Native.Nat use ℕ
from native.Bool use ltb
from std.Bool use cond

abbrev pub larger : ℕ → ℕ → ℕ
larger x y = cond (ltb x y) y x
```

After the imports, the first line says that `larger` takes two natural numbers (`ℕ`) and returns one, and the second defines it as `if x < y { y } else { x }`. `abbrev` lets proofs see through the name to its definition. See AnTT's `docs/primer.md` to learn more.

A function's contract is made up of the following clauses and attributes.

| Syntax | Meaning |
|---|---|
| No contract | The function has no undefined behavior and does no IO except through its arguments or a static, but it may panic or never return. |
| `requires { P }` | Each verified caller must prove `P`. Nothing checks it at run time. |
| `ensures { Q }` | `Q` holds if the function returns. |
| `#[never_panics]` | The function doesn't panic. |
| `#[total]` | The function doesn't panic, and it terminates if no thread is starved. A system call may block, so total code does no IO. |
| `#[unconfined]` | The function may exit and do any IO, such as `println!`. |

You can set a default for the whole crate with `#![total]` or `#![never_panics]`, and `#[partial]` opts a function out of `#![total]`. Crates in the Rust dialect generally default to `#[unconfined]`, so they can do IO anywhere. A `main` that uses `println!` has to be unconfined, so it can't be total or have an `ensures`.

References need a way to talk about change. For a `&`, `x.now` is the value that it points to. For a `&mut`, `x.old` is the value before the call and `x.new` is the value when the borrow ends. So this contract says that the new vector is the old one with `value` appended.

```rattle
pub fn push(&mut self, value: T)
    ensures { self.new ≡ self.old ++ [ value ] }
```

A contract never rules out running out of stack, and only [a special limit](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/compiler/proving/statements/README.md#what-a-call-may-do) rules out running out of heap. A generic function's contract assumes that the trait methods it calls behave too. [The reference](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/REFERENCE.md#contracts) has the other limits, including for threads, `async` and IO.

Contracts can also describe [IO](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/programs/cat/src/main.rt), [locks](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/programs/counter/src/main.rt) and [cancellation](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/programs/cancel/src/main.rt). See [the notation table](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/library/core/README.md#reading-a-contract) for how to read these, and [the contract reference](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/compiler/proving/statements/README.md) for the other clauses.

### Invariants and models

Types can have contracts too. An invariant is a fact that verified code keeps true for every value of a type, and a model is the mathematical value that stands for it in contracts.

```rattle
use std::marker::Model;

#[derive(Drop)]
pub struct Even {
    n: u8,
    ghost even: { n % 2 ≡ 0 },
}

impl Model for Even {
    ghost Value = { ℕ };
    ghost Even = { λ n. n };
}

impl Even {
    #[total]
    pub fn new() -> Even
        ensures { result ≡ 0 }
    {
        Even { n: 0 }
    }
}
```

- **The invariant**: `even` is a `ghost` field, so it only exists in proofs. Code that creates or modifies an `Even` has to prove it, and any code that has an `Even` can assume it.
- **The model**: `Value` says that contracts see an `Even` as a natural number, and the next line says how to compute that number from its field (`λ n. n` is like `|n| n`). This is why `new` can simply say `result ≡ 0`.

This example leaves two goals, which the default tactic in the next section proves.

Traits can have ghost members too, as shown in [the reference](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/REFERENCE.md#invariants-and-models).

## Proofs

For most safe code, the compiler handles the reasoning about memory and leaves you a list of goals, which are the facts that it needs you to prove. The build prints each open goal along with what is known at that point in the code. Our `max` function has one goal, that its return value meets the `ensures`, and here is [its proof](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/programs/separate/a/proofs/Lib.antt).

```antt
from RattleGenerated.Prelude use ThisTarget
mod proofs ⦃this_target : ThisTarget⦄ where

use Rattle.a.crate.needs as needs
from std.Logic use inl, inr

pub max {𝓁} : needs.max-needs {𝓁}
max = record { returns = λ known. elim known.if-x-y.branch [ inl way ↦ grind_qf | inr way ↦ grind_qf ] }
```

- **The goals**: The compiler generates a record type, `needs.max-needs`, with one field for each of `max`'s goals. A proof is a value of this type, so proving a function is like filling in a struct.
- **What is known**: `λ known. ..` is a closure, and its argument holds the facts that you can use. Here, `known.if-x-y.branch` says which way the `if` went.
- **The proof**: `elim` is like `match`, with one arm for each branch of the `if`. Each arm calls `grind_qf`, a tactic that searches for a proof using equalities and arithmetic.
- **Boilerplate**: Proof files like this one start with the same first two lines, and each proof passes along `{𝓁}`. The name after `mod` is `proofs` in `Lib.antt`, and usually the file's own name elsewhere. The `a` in `Rattle.a.crate.needs` is the crate's name.

You can write `?` for any part of a proof that you haven't finished, and the build will print what it needs there. You can also set [a default tactic](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/compiler/proving/derivation/README.md#answers) in `proofs/Lib.antt`, which tries every goal that you haven't proven yourself.

```antt
pub from Rattle.core.specs.Lemmas.Auto use auto as default_tactic
```

If several goals need the same fact, state it once in the function's body with `prove!`.

```rattle
let (left, right) = (a / 2, b / 2);
prove! { left + right < 256 };
left + right
```

This adds a goal named `prove`, and later goals can use it as `known.prove`. It never runs and isn't part of the function's contract.

To prove something about a loop, you give it an invariant, which is a fact that holds on every iteration. To prove that a loop or recursive function terminates, you give it a measure, which is a number that always decreases. Both go in [`proofs/Invariants.antt`](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/programs/vec/app/proofs/Invariants.antt), and the reference has [a full example](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/REFERENCE.md#a-loop).

Code that uses raw pointers needs [a handwritten proof](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/BY_HAND.md) in separation logic, which is much more work. For now, this is also true of [some safe code](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/compiler/proving/derivation/README.md#when-you-prove-by-hand).

### Axioms

An axiom is a fact that is assumed without proof, and proofs can't use any by default. If you need classical mathematics, you can allow excluded middle and choice in the crate's Bazel file.

```
rattle_library(name = "shapes", axioms = ["Prim.Axiom.lem", "Prim.Axiom.ac"])
```

Every crate that depends on this one has to list the same axioms. Verifying a program prints each axiom's name and type, and [the threat model](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/THREAT_MODEL.md) describes how axioms affect what you trust. A crate can't declare its own axioms, but it can use ones from an AnTT library, as in [this example](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/prover/axioms/classical/BUILD.bazel).

## The language

### Operators need proofs

Rattle doesn't check for overflows or out of bounds indices at run time. Instead, each of these operators creates a proof obligation.

| You write | You prove |
|---|---|
| `a + b`, `a - b`, `a * b`, `-a` | It doesn't overflow. |
| `a / b`, `a % b` | `b` isn't zero and the quotient doesn't overflow. |
| `a << n`, `a >> n` | `n` isn't negative and is less than the number of bits in `a`. |
| `a[i]` | `i` is in bounds. |
| `&a[i..j]` | The range is in bounds and, for strings, falls on character boundaries. |
| `n as u8` | The number fits. A `usize` may have 32 bits, unless the crate has `#![targets("x86_64-linux")]`. |
| Arithmetic on `f32` or `f64` | The result isn't NaN. |

Use methods like `wrapping_add` if you want wrapping, and `std::num::MaybeNan<f64>` if you want to allow NaNs. Only the operators and `f64::sqrt` rule out NaNs, so methods like `mul_add` and `hypot` can still produce one in a verified program.

### Types are linear unless they implement `Drop`

Rattle has three kinds of types, which differ in what happens when a value goes out of scope.

- **Linear (the default)**: A value must be consumed exactly once, so letting it go out of scope is an error.
- `Drop`: These types are affine, like most Rust types, so a value may go out of scope. The compiler then drops it, which can optionally run your own destructor.
- `Copy`: A value may go out of scope too, and it can be duplicated freely with a `memcpy`. These types have no destructor.

Type parameters are also linear by default, so generic code that drops a `T` needs a `T: Drop` bound. For your own types, deriving `Drop` gives you Rust's usual behavior.

```rattle
#[derive(Drop)]
struct Pause {
    is_over: bool,
}
```

You can consume a linear value with a pattern that names all of its fields. Linearity doesn't rule out leaks, since safe code can still leave a value in a static or an `Rc` cycle.

To add a destructor, implement `fn drop(&mut self) { .. }`. The compiler drops each field after the destructor runs, so a type with a linear field can't implement `Drop`.

### Panics abort

There is no unwinding, so a panic kills the process with `SIGILL` without running any destructors. Most of the library's panics print a message to standard error, but `panic!` and `assert!` generally only do so in crates that use the Rust dialect. A stack overflow silently kills the process with `SIGTRAP`.

### Monomorphization is optional

The compiler is free to compile a generic function just once and pass in its types' sizes and methods at run time, similar to Swift. It can also specialize the function for particular types, as Rust does, so monomorphization is just an optimization. Either way, the function is only verified once for every type that satisfies its bounds.

Since generic code may lay out its types at run time, it can abort if a type is too large, contains itself or nests too deeply. The default depth limit is 128, and you can change it with `--//bazel:max_type_depth`.

### Every type has a size

`str`, `[T]` and `dyn Trait` aren't types in Rattle. Instead, pointers like `&[T]` and `Box<dyn Trait>` are two-word library structs, and a generic item only accepts these arguments if it explicitly supports them. You can add `dyn` support to [your own pointer types](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/programs/owner/pointer/src/lib.rt).

### Threads

A plain `Mutex` doesn't need any proofs, but it may deadlock. To rule this out, use a `Mutex<T, Leveled>`, which gives each lock a numeric level. You then prove that your code takes locks from the highest level to the lowest and releases every guard. Rattle only proves a program free of deadlocks if its `main` is `#[total]`, which means that it can't read or write. Unlike in Rust, `lock()` and `join()` don't need an `unwrap()`.

Dropping a `JoinHandle` detaches its thread, and `Relaxed` atomics behave like acquires or releases.

### Pinning and async

Pinning is part of the language, so futures are polled through `&pin mut` references, and a field of a pinned value is also pinned if it's marked `pin`. `Pin<&mut T>` and `Pin<Box<T>>` are aliases for `&pin mut T` and `PinBox<T>`.

`async` blocks can have [the same clauses](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/programs/blocks/src/main.rt) as an `async fn`. `async` closures are more limited, since they can't have clauses or lend out their captures yet.

### SIMD

`Simd<T, N>` is a vector with `N` lanes, where `N` is a power of two up to 64. Its operators don't need proofs: integer lanes wrap, float lanes may become NaN, and integer division panics on a zero divisor. Contracts see a vector as the list of its lanes, and each operation specifies [what happens in a single lane](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/library/core/specs/Numbers/Simd.antt).

### Other features

- **Trait laws**: A handwritten `PartialEq` or `Ord` impl has to prove that it's lawful, for example that its order is transitive. Its specification goes in `specs/Impls.antt` and its proofs go in `proofs/Impls.antt`.
- **Named impls**: A type can implement a trait in more than one way, since any crate can add [a named impl](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/programs/orders/README.md) such as `impl Ord for Point as ByX`.
- **Closure contracts**: Closures have contracts too, so calling an `F: Fn(u8)` means proving its `requires`. Add an `F: Unconditional` bound to only accept closures that can always be called.
- **Unsafe code**: `unsafe` marks the places where the borrow checker isn't enough, so we prove safety in the logic instead.
- **Inline assembly**: [An `asm fn`](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/logic/assembly/README.md) contains machine code that is verified against its contract.
- **Borrow checking**: [The borrow checker](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/compiler/borrowck/README.md) tracks loans separately along each path, so returning a borrow in one branch doesn't block the others.

See the READMEs for [`core`](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/library/core/README.md) and [`std`](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/library/std/README.md) to learn about the standard library.

## What is missing

- **Language features**: There is no `static mut`, `union`, `repr(packed)`, `repr(C)` on enums, `asm!`, `core::arch` or `include_bytes!`. We also don't have procedural macros, build scripts or a package manager.
- **A full standard library**: The library has most of the usual types, but it lacks their rarer methods and can't start a process. `os::linux` only has some system calls, and it doesn't have `mmap` or `io_uring`.
- **Library contracts**: All but a few modules of the library are proven safe, but most of it doesn't have functional contracts yet. For example, you can't prove anything that depends on what some iterators yield.
- **Verified FFI**: Calling [a foreign function](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/compiler/backend/abi/ffi/README.md#with-a-verdict) takes its contract as an axiom, and no theorem covers the resulting executable. A program that foreign code calls into needs `proved = False`.
- **Complete proof generation**: The compiler can't generate proofs for [some safe code](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/compiler/proving/proof-terms/README.md#what-is-unsupported), and for some valid functions it generates a proof that doesn't check. Very large functions and crates can also exceed AnTT's step limit.
- **Compile-time checks for generic types**: A type that is too large, nests too deeply or contains itself may compile and then abort at run time, even in a verified program.
- **Debug information**: Executables have function names but no line or unwind tables, and an inlined function shows up under its caller's name in profiles and debuggers.

[The reference](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/REFERENCE.md#other-rules) lists the smaller restrictions.

## Source and license

Rattle. Copyright 2026 Anthropic PBC. This edition adapts the links in [the original guide](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/GUIDE.md) for standalone reading.

Apache License
Version 2.0, January 2004
http://www.apache.org/licenses/

TERMS AND CONDITIONS FOR USE, REPRODUCTION, AND DISTRIBUTION

1. Definitions.

"License" shall mean the terms and conditions for use, reproduction,
and distribution as defined by Sections 1 through 9 of this document.

"Licensor" shall mean the copyright owner or entity authorized by
the copyright owner that is granting the License.

"Legal Entity" shall mean the union of the acting entity and all
other entities that control, are controlled by, or are under common
control with that entity. For the purposes of this definition,
"control" means (i) the power, direct or indirect, to cause the
direction or management of such entity, whether by contract or
otherwise, or (ii) ownership of fifty percent (50%) or more of the
outstanding shares, or (iii) beneficial ownership of such entity.

"You" (or "Your") shall mean an individual or Legal Entity
exercising permissions granted by this License.

"Source" form shall mean the preferred form for making modifications,
including but not limited to software source code, documentation
source, and configuration files.

"Object" form shall mean any form resulting from mechanical
transformation or translation of a Source form, including but
not limited to compiled object code, generated documentation,
and conversions to other media types.

"Work" shall mean the work of authorship, whether in Source or
Object form, made available under the License, as indicated by a
copyright notice that is included in or attached to the work
(an example is provided in the Appendix below).

"Derivative Works" shall mean any work, whether in Source or Object
form, that is based on (or derived from) the Work and for which the
editorial revisions, annotations, elaborations, or other modifications
represent, as a whole, an original work of authorship. For the purposes
of this License, Derivative Works shall not include works that remain
separable from, or merely link (or bind by name) to the interfaces of,
the Work and Derivative Works thereof.

"Contribution" shall mean any work of authorship, including
the original version of the Work and any modifications or additions
to that Work or Derivative Works thereof, that is intentionally
submitted to Licensor for inclusion in the Work by the copyright owner
or by an individual or Legal Entity authorized to submit on behalf of
the copyright owner. For the purposes of this definition, "submitted"
means any form of electronic, verbal, or written communication sent
to the Licensor or its representatives, including but not limited to
communication on electronic mailing lists, source code control systems,
and issue tracking systems that are managed by, or on behalf of, the
Licensor for the purpose of discussing and improving the Work, but
excluding communication that is conspicuously marked or otherwise
designated in writing by the copyright owner as "Not a Contribution."

"Contributor" shall mean Licensor and any individual or Legal Entity
on behalf of whom a Contribution has been received by Licensor and
subsequently incorporated within the Work.

2. Grant of Copyright License. Subject to the terms and conditions of
this License, each Contributor hereby grants to You a perpetual,
worldwide, non-exclusive, no-charge, royalty-free, irrevocable
copyright license to reproduce, prepare Derivative Works of,
publicly display, publicly perform, sublicense, and distribute the
Work and such Derivative Works in Source or Object form.

3. Grant of Patent License. Subject to the terms and conditions of
this License, each Contributor hereby grants to You a perpetual,
worldwide, non-exclusive, no-charge, royalty-free, irrevocable
(except as stated in this section) patent license to make, have made,
use, offer to sell, sell, import, and otherwise transfer the Work,
where such license applies only to those patent claims licensable
by such Contributor that are necessarily infringed by their
Contribution(s) alone or by combination of their Contribution(s)
with the Work to which such Contribution(s) was submitted. If You
institute patent litigation against any entity (including a
cross-claim or counterclaim in a lawsuit) alleging that the Work
or a Contribution incorporated within the Work constitutes direct
or contributory patent infringement, then any patent licenses
granted to You under this License for that Work shall terminate
as of the date such litigation is filed.

4. Redistribution. You may reproduce and distribute copies of the
Work or Derivative Works thereof in any medium, with or without
modifications, and in Source or Object form, provided that You
meet the following conditions:

(a) You must give any other recipients of the Work or
Derivative Works a copy of this License; and

(b) You must cause any modified files to carry prominent notices
stating that You changed the files; and

(c) You must retain, in the Source form of any Derivative Works
that You distribute, all copyright, patent, trademark, and
attribution notices from the Source form of the Work,
excluding those notices that do not pertain to any part of
the Derivative Works; and

(d) If the Work includes a "NOTICE" text file as part of its
distribution, then any Derivative Works that You distribute must
include a readable copy of the attribution notices contained
within such NOTICE file, excluding those notices that do not
pertain to any part of the Derivative Works, in at least one
of the following places: within a NOTICE text file distributed
as part of the Derivative Works; within the Source form or
documentation, if provided along with the Derivative Works; or,
within a display generated by the Derivative Works, if and
wherever such third-party notices normally appear. The contents
of the NOTICE file are for informational purposes only and
do not modify the License. You may add Your own attribution
notices within Derivative Works that You distribute, alongside
or as an addendum to the NOTICE text from the Work, provided
that such additional attribution notices cannot be construed
as modifying the License.

You may add Your own copyright statement to Your modifications and
may provide additional or different license terms and conditions
for use, reproduction, or distribution of Your modifications, or
for any such Derivative Works as a whole, provided Your use,
reproduction, and distribution of the Work otherwise complies with
the conditions stated in this License.

5. Submission of Contributions. Unless You explicitly state otherwise,
any Contribution intentionally submitted for inclusion in the Work
by You to the Licensor shall be under the terms and conditions of
this License, without any additional terms or conditions.
Notwithstanding the above, nothing herein shall supersede or modify
the terms of any separate license agreement you may have executed
with Licensor regarding such Contributions.

6. Trademarks. This License does not grant permission to use the trade
names, trademarks, service marks, or product names of the Licensor,
except as required for reasonable and customary use in describing the
origin of the Work and reproducing the content of the NOTICE file.

7. Disclaimer of Warranty. Unless required by applicable law or
agreed to in writing, Licensor provides the Work (and each
Contributor provides its Contributions) on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or
implied, including, without limitation, any warranties or conditions
of TITLE, NON-INFRINGEMENT, MERCHANTABILITY, or FITNESS FOR A
PARTICULAR PURPOSE. You are solely responsible for determining the
appropriateness of using or redistributing the Work and assume any
risks associated with Your exercise of permissions under this License.

8. Limitation of Liability. In no event and under no legal theory,
whether in tort (including negligence), contract, or otherwise,
unless required by applicable law (such as deliberate and grossly
negligent acts) or agreed to in writing, shall any Contributor be
liable to You for damages, including any direct, indirect, special,
incidental, or consequential damages of any character arising as a
result of this License or out of the use or inability to use the
Work (including but not limited to damages for loss of goodwill,
work stoppage, computer failure or malfunction, or any and all
other commercial damages or losses), even if such Contributor
has been advised of the possibility of such damages.

9. Accepting Warranty or Additional Liability. While redistributing
the Work or Derivative Works thereof, You may choose to offer,
and charge a fee for, acceptance of support, warranty, indemnity,
or other liability obligations and/or rights consistent with this
License. However, in accepting such obligations, You may act only
on Your own behalf and on Your sole responsibility, not on behalf
of any other Contributor, and only if You agree to indemnify,
defend, and hold each Contributor harmless for any liability
incurred by, or claims asserted against, such Contributor by reason
of your accepting any such warranty or additional liability.

END OF TERMS AND CONDITIONS

APPENDIX: How to apply the Apache License to your work.

To apply the Apache License to your work, attach the following
boilerplate notice, with the fields enclosed by brackets "[]"
replaced with your own identifying information. (Don't include
the brackets!)  The text should be enclosed in the appropriate
comment syntax for the file format. We also recommend that a
file or class name and description of purpose be included on the
same "printed page" as the copyright notice for easier
identification within third-party archives.

Copyright [yyyy] [name of copyright owner]

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
