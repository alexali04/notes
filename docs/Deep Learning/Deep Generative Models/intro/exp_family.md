# Density Parameterization

[TOC]

Convex optimization via methods like gradient descent are *solvers* for Machine Learning but *density parameterization* is a *modeler* for Machine Learning.

## Canonical Form

We introduce a base measure $h(x)$. Then, we introduce a sufficient statistic $T(x)$ which is used in conjunction with the partition function to express the density. The following form is called the *canonical form* of an *exponential family*.

!!! info "Definition: Exponential Family"
    $$
    p(x) = h(x) \exp(\eta^T T(x) - A(\eta))
    $$

    Here $\eta$ parameterizes the distribution, $T(x)$ is the sufficient statistic, and $h(x)$ is the base measure.

!!! info "Definition: Log Partition"
    $A(\eta)$ is the log partition function defined as:

    $$
    A(\eta) = \log \int \exp(\eta^T T(x)) dx
    $$

    Then,

    $$
    \int p(x) dx = \int h(x) \exp(\eta^T T(x)) \cdot \exp(- A(\eta)) dx
    $$

    $\exp(\eta^T T(x))$ and $\exp(-A(\eta))$ cancel out so the integrand becomes $h(x)$ and the density integrates to $1$.

    Since,

    $$
    \int p(x) dx = 1 = \left [ \int h(x) \exp(\eta^T T(x)) dx \right ] \exp(A (\eta))
    $$

    Then,

    $$
    \int h(x) \exp(\eta^T T(x)) dx  = \exp(A(\eta))
    $$

## Conditional Distribution Modeling

We now give some examples of distributions. We model the conditional Gaussian for regression:

$$
y \mid x, \omega \sim \mathcal{N}(\omega^T x, \sigma^2)
$$

Then,

$$
P(y \mid x, \omega) = \frac{1}{\sqrt{2 \pi \sigma}} \exp \left ( - \frac{1}{2 \sigma^2} (y - \omega^T x)^2 \right )
$$

Then, maximizing the log-likelihood becomes:

$$
\text{MLE} = \min_{\omega} \sum_{i = 1}^n ||y_i - \omega^T x_i||^2
$$

We can also model classification using a Bernoulli distribution:

$$
y \mid x, \omega \sim \text{ Bernoulli}(p)
$$

$$
p = \frac{1}{1 + \exp(\omega^T x)}
$$

Then,

$$
P(y \mid p) = p^y (1 - p)^{1 - y}
$$

## Members of Exponential Family

We now show that the Bernoulli distribution is in the exponential family.

$$
p(x) = \pi^x (1 - \pi)^{1 - x}, / \pi \in \{0, 1\}
$$

Then,

$$
p(x) = \exp(x \log \pi + (1 - x) \log (1 - \pi))
$$

$$
p(x) = \exp \left ( x \log \frac{\pi}{1 - \pi} + \log (1 - \pi) \right )
$$

Here, $T(x) = x, \eta = \log(\pi / (1 - \pi)), h(x) = 1$.

Now, the Gaussian.

$$
p(x) = \frac{1}{\sqrt{2 \pi \sigma^2}} \exp( - \frac{(x - \mu)^2}{2 \sigma^2})
$$

$$
p(x) = \exp \log \left ( \frac{1}{\sqrt{2 \pi \sigma^2}} \exp( - \frac{(x - \mu)^2}{2 \sigma^2}) \right )
$$

$$
p(x) = \exp \left ( - \frac{(x - \mu)^2}{2 \sigma^2} - \log \sqrt{2 \pi \sigma^2} \right )
$$

$$
p(x) = \exp \left ( - \frac{x^2 - 2 x \mu + \mu^2}{2 \sigma^2} - \log \sqrt{2 \pi \sigma^2} \right )
$$

Here, $h(x) = 1, T(x) = [x^2, x], \eta = [- \frac{1}{2 \sigma^2}, \frac{\mu^2}{\sigma^2}]$. Then,

$$
A(\eta) = -\frac{\mu^2}{2 \sigma^2} - \log \sqrt{2 \pi \sigma^2}
$$

## Log Partitions, MLE

The log partition function $A(\eta)$ has important properties. Let's first take its derivative:

$$
\frac{dA(\eta)}{d\eta} = \frac{d}{d\eta} \log \int \exp(\eta^T T(x)) dx
$$

Let's assume that differentiating through the integral is allowed (dominated convergence theorem). Then,

$$
\frac{dA(\eta)}{d\eta} = \frac{\int \frac{d}{d\eta} \exp(\eta^T T(x)) dx}{\int \exp(\eta^T T(x)) dx}
$$

$$
= \frac{\int T(x) \exp(\eta^T T(x)) dx}{\exp(A(\eta))}
$$

$$
= \int T(x) \frac{\exp(\eta^T T(x))}{\int \exp(\eta^T T(x)) dx}
$$

$$
= \E_{\eta}[T(x)] = \int p_{\eta}(x) T(x) dx
$$

where

$$
p_{\eta}(x) = \exp(\eta^T T(x) - A(\eta))
$$

Taking the second derivative provides:

$$
\frac{d^2A(\eta)}{d\eta_a d\eta_b} = \int \frac{d}{d\eta_b} p_{\eta}(x) T_a(x) dx
$$

Then,

$$
\frac{d}{d \eta_b} p_{\eta}(x) = p_{\eta}(x) (T_b(x) - \E_{\eta}[T_b(x)])
$$

$$
\frac{d^2A(\eta)}{d\eta_a d\eta_n} = \int T_a(x) p_{\eta}(x) (T_b(x) - \E_{\eta}[T_b(x)]) dx
$$

$$
= \int p_{\eta}(x) T_b(x) T_a(x) - p_{\eta}(x) T_a(x) \E_{\eta}[T_b(x)]
$$

$$
= \E_{\eta}[T_a(x) T_b(x)] - \E_{\eta}[T_a(x)] \E_{\eta}[T_b(x)]
$$

$$
= \text{Cov}(T_a(x), T_b(x))
$$

Thus, we can infer two important properties.

First, since the 2nd-order derivatives form a covariance matrix, the Hessian of the log-partition function is PSD (the second-order condition for convexity). Therefore,the log-partition function is convex w.r.t. the natural parameter $\eta$.

$$
A(t \eta_1 + (1 - t)\eta_2) \leq t A(\eta_1) + (1 - t) A(\eta_2)
$$

Second, the $k$'th order derivative of the log partition function is the $k$'th cumulant of the partition function.