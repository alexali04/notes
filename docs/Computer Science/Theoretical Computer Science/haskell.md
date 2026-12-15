# Haskell

[TOC]

## Crash Course

Haskell is $\lambda$-calculus with:

- better syntax
- types
- built-in features (booleans, numbers, characters, records, lists, recursion)

Similarities:

- Programs in Haskell are **expressions**, *not* a sequence of statements. THey evaluate to a value (they do *not* perform actions)

- Functions are first-class values which can be passed as arguments to other functions, returned as results from other functions, or be partially applied. Unlike $\lambda$-calculus, not everything is a function.

- Bindings - we can name terms to use them later.

Consider trying to evaluate a function like `def weirdo(): return 0(1)`.

Lambda-calculus (in its simplest form) is untyped and will evaluate to something nonsensical. Python is *dynamically typed* meaning that when it is evaluated,
it will cause a run-time error. Java is *statically typed* so it will be rejected by the compiler.

Haskell is like Java - every expression either has a type or is ill-typed and rejected at compile-time.

Types can be annotated like:

```haskell
haskellIsAwesome :: Bool
haskellIsAwesome = True
```

Functions in Haskell have arrow types (like in $\lambda$-calculus).

Broadly, Haskell is:

- statically typed
- purely functional (pure = programs don't have side-effects - *referential transparency* means the same expression always evaluates to the same value)
- lazy - expressions are only evaluated when the result is needed

There's all sorts of interesting stuff about how Haskell works with lists, lets and where.

## Data Types

**Algebraic Data Types** can build up types to represent complex data.

1. Product Types - a value of type `T` contains `T1` and `T2`
2. Sum Types - a value of `T` contains `T1` *or* `T2`
3. Recursive Types - a value of `T` contains a sub-value of type `T`

*Record syntax* lets you name constructor parameters and access them via function.

You can also pattern-match on sum-types (this is extremely useful!).

## Type Class

A collection of methods that must exist for every instance i.e. `Eq`.

A type `T` is an instance of `Eq` if there are functions `(==) :: T -> T -> Bool` and
`(/=) :: T -> T -> Bool`.

In other words, a function determines if two values are equal and a if two are disequal.

## Functors

`Functors` intuitively take objects inside a box, unwrap the box, apply some function to the objects, and re-wrap them.

![](../../images/functor.png)

Haskell has a `Maybe` type to indicate a value could either be something or `Nothing`. Specifically, `Maybe a = Just a | Nothing`.

`fmap` handles this: `fmap (+ 3) (Just 2)` evaluates to `Just 5`.

Specifically, `fmap :: (a -> b) -> f a -> f b`. Take a function `(a -> b)` like `+ 3`, some contextual data type like `Just 2` i.e. `f a` and return the contextual data type `f b`.

A `Functor` is a type class that defines how `fmap` applies to it. Instances include the `Maybe` example, applying a function to a list of values, and functions themselves! `fmap (+ 3) (+ 2)` evaluates to `(+ 5)` so functions are functors too.

We're skipping over applicatives b/c its late.

## Monads

Monads are just a way of threading through some context over a series of applications.

Specifically, `Monad` is a typeclass that defines the `bind` function `>>= :: m a -> (a -> m b) -> m b`. Specifically, `m a` takes a wrapped value (like `Just 3`), a function that returns a `Monad` and returns a `Monad`.

`Maybe` is a Monad. Define:

```haskell
half :: Int -> Maybe Int
half x = if even x then Just (x `div` 2) else Nothing
```

This is a function which takes in an unwrapped type `Int` and produces a Monad `Maybe Int`.

Monads take a wrapped value like `Just 3`, a function which takes in the unwrapped value and returns a wrapped value and returns the wrapped value. The point of `bind` is to unwrap the wrapped value and feed it into the function.

The real value of Monads is their ability to chain together a bunch of functions while maintaining wrapped-ness / state / context the entire time.

*Monads also have a second method `return :: a -> m a` which wraps a plain value.

## References

- @misc{bhargava2013functors,
      title={Functors, Applicatives, and Monads in Pictures},
      author={Aditya Bhargava},
      year={2013},
      url={https://www.adit.io/posts/2013-04-17-functors,_applicatives,_and_monads_in_pictures.html},
  }

- @book{lipovaca2011lyah,
      title={Learn You a Haskell for Great Good!},
      author={Miran Lipovača},
      publisher={No Starch Press},
      year={2011},
      url={https://learnyouahaskell.github.io/},
  }

- @misc{knoth2022cse130,
      title={CSE 130: Programming Languages},
      author={Tristan Knoth},
      year={2022},
      url={https://tjknoth.github.io/teaching/cse130fa22/lectures.html},
  }
