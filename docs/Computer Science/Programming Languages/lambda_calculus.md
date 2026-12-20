# Lambda Calculus

What's the smallest universal programming language we can define?
In the 1930s, computer scientists were trying to define a notion of
what is computable. Independently, **Turing machines** and **lambda calculus**
as *models of computation* were discovered (by
Alan Turing and Alonzo Church).


[TOC]

## Definitions

A function is a mapping from inputs to outputs.

Suppose we want to map a number to its square, i.e. $2 \to 4, 3 \to 9$. Generally, we can write:

$$
x \to x^2
$$

We could use any symbol to define the rule, i.e. $y \to y^2$ or $\star \to \star^2$. We
say these functions are **$\alpha$-equivalent** and renaming the variable is called **$\alpha$-conversion**.

!!! info "Definition: $\lambda$-abstraction"
    To avoid writing arrows everywhere, we write $x \to M$ as

    $$
    \lambda x . M
    $$

    This function is called a **$\lambda$-abstraction**.

Suppose we have the function $\lambda x . x + 1$. How do we find out what the value of this function for the input $3$ is?
We can substitute in $3$ for our input variable, replacing any $x$ in the output with a $3$.

$$
(\lambda x . x + 1) 3 \to 3 + 1
$$

The process of input-substitution is called a $\beta$-reduction.

!!! info "Definition: $\beta$-reduction"
    Suppose we have a function $\lambda x. M$ and we want to apply it to an input $N$ written as $(\lambda x. M) N$. We can apply a $\beta$-reduction

    $$
    (\lambda x . M) N \to_{\beta} M[x := N]
    $$

    where $x := N$ means $N$ is substituted-in for $x$.

## Universal Machine

Given only,

**Syntax**:

- Variables $x, y, \dots$
- $\lambda$-Abstraction: $\lambda x . M$
- Applications: $M N$

**Computation**:

- $\beta$-Reduction: $(\lambda x . M) N \to_{\beta} M[x := N]$

we can make *anything* a computer can do. This tiny programming language is called the **$\lambda$-Calculus**.

How is this possible? It seems like a programming language like Python or Java can do much more than is expressible
in this language.

Our functions are *higher-order* - functions can be:

- passed as inputs into other functions
- return functions as an output

## Currying

How can we add two numbers and output their sum in $\lambda$-calculus? Define,

$$
\lambda x. \lambda y. x + y
$$

$$
(\lambda x . \lambda y . x + y) 1 \to_{\beta} \lambda y. 1 + y
$$

Then,

$$
(\lambda y . 1 + y) 2 \to_{\beta} 1 + 2
$$

We've essentially given this function its inputs *sequentially* and it has at each stage, returned a function which can then be applied
to the next input. This is called **currying**. Generalizing,

$$
(\lambda x . \lambda y . L) M N \to_{\beta} (\lambda y . L[x := M]) N \to_{\beta} L[x := M] [y := N]
$$

The output is a substitution for $x$ and a substitution for $y$ in $L$ based on inputs $M, N$.

!!! info "Informal Definition: Currying"
    The formal definition of currying was given above. Let's given an informal definition.
    Given $f: (X \times Y) \to Z$, **currying** constructs a new function $g: X \to (Y \to Z)$. In other words,
    $g$ takes an argument of type $X$ and returns a function of type $Y \to Z$. Then, $g(x)(y) = f(x, y)$.

!!! example "Example: Python Curry Add"

    ```python
    (lambda x: lambda y: x + y) (1) (2)
    ```

## Common Concepts

!!! info "Definition: Boolean"

    Let's define, True, False as the following Lambda terms.

    $$
    \begin{gathered}
    \text{True } = \lambda x. \lambda y. x \\
    \text{False } = \lambda x. \lambda y. y
    \end{gathered}
    $$

    This seems arbitrary. But lets try defining `ifthen`:

    $$
    \text{IfThen } = \lambda b . \lambda x . \lambda y. b \ x \ y
    $$

    $$
    (\lambda x . \lambda x . \lambda y. b \ x \ y) \text{ True } M \ N = M
    $$

    $$
    (\lambda x . \lambda x . \lambda y. b \ x \ y) \text{ False } M \ N = N
    $$

    This is the Python abstraction:

    ```python
    def ifthen(b, x, y):
        if b:
            return x
        else:
            return y
    ```

Let's see what happens:

$$
\begin{gathered}
(\lambda b . \lambda x . \lambda y. b \ x \ y) \text{ True } M \ N \to_{\beta} \\
(\lambda x . \lambda y . \text{ True } x \ y) M \ N \to_{\beta} \\
(\lambda y . \text{ True } M \ y) N \to_{\beta} \\
\text{ True } M \ N = \\
(\lambda x. \lambda y. x) M \ N \to_{\beta} \\
(\lambda y. M) N \to_{\beta} \\
= M
\end{gathered}
$$

As you can see, it's fairly tedious to work with conditionals / Booleans in lambda calculus compared to a language like Python.
Luckily, once we've defined structures like Booleans, we don't need to expand their underlying $\lambda$ definitions anymore.

We can also define numbers, recursion, and data-types like pairs.

## Simply-Typed Lambda Calculus

Consider the function:

not $= \lambda b.$ if $b$ then False else True.

There's no requirement that $b$ be a Boolean. Consider applying not 1. Can we add rules to prevent this kind of behavior?

!!! info "Definition: Type"
    We will assign a label called a *type* to terms in the lambda calculus which make sense - the types `Bool` and `Num` for numerical values.

    We would write `True : Bool` to indicate that `True` is of type `Bool`.

    Lambda-abstractions $\lambda x. M$ have type $A \to B$, i.e. $\lambda x. M : A \to B$ where $x : A$ and $M : B$.

    We will write the input having type $A$ as $\lambda x^A . M$. Then,

    $$
    (\lambda x^A . M) N : B
    $$


## Curry-Howard Correspondence

The Simply-Typed $\lambda$-Calculus has an interpretation in mathematical logic as well. We can interpret Types as Propositions, i.e.
statements which are True or False. Then, each Term in the lambda calculus can be seen as a Proof that the Proposition corresponding
to that terms type is True.

!!! example "Example: "
    Let an arbitrary type $A \iff$ some proposition. We will think of a term of type A as a proof that A is True. If no term exists, A is not provable.

    Then, $A \to B \iff A \implies B$. On the left $A, B$ are types (the type of a lambda abstraction) while on the right, $A, B$ are logical propositions.

The correspondence between types and propositions lets one write down proofs in code. These languages are called proof assistants (famously, Lean).


There's also more stuff about scope, free, and bounded variables