# Advanced Linear Algebra

This is mostly a skimming of some choice concepts from chapters $3$ through $5$.

## Chapter 3 - Vector Spaces

### Fields

Subfields of the field $\C$ are simplest to describe. A subfield of $\C$ (call it $F$) is a subset that is closed under addition, subtraction, multiplication, division and contains $1$. Naturally, $

$1 - 1 = 0 \in F$. $F$ is a subgroup of the additive group $(\C, +)$ and the non-zero elements of $F$ are a subgroup of the multiplicative group $(\C, \times)$.

!!! example "Example: Fields"
    - The field $\R$ of real numbers.
    - The field $\Q$ of rational numbers.
    - The field $\Q[\sqrt{2}]$ of complex numbers of the form $a + b \sqrt{2}$ where $a, b$ are rational numbers.

!!! info "Definition: Field"
    A **field** $F$ is a set together with two laws of compositions:

    $$
    F \times F \to^{+} F
    $$

    $$
    F \times F \to^{\times} F
    $$

    called addition $a, b \mapsto a + b$ and multiplication $a, b \mapsto ab$ which satisfy the following axioms:

    - Addition makes $F$ into an abelian group with identity element $0$.
    - Multiplication makes the non-zero elements of $F$ into an abelian group $F^{\times}$ with identity element $1$.
    - Distributive law: For all $a, b, c \in F$, $a(b + c) = ab + ac$.

Real numbers satisfy these operations.







