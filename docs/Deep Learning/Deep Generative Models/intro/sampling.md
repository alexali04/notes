# Random Sampling

We review sampling briefly.

[TOC]

## Motivation

Consider the supervised learning setting. Bayes rule states that:

$$
p(\theta \mid D) = \frac{p(D \mid \theta) p(\theta)}{p(D)}
$$

where $\theta$ is our parameter set and $D$ is a dataset. $p(\theta)$ is a prior over $\theta$, $p(D)$ is the marginal likelihood / partition function, $p(D \mid \theta)$ is the likelihood and $p(\theta \mid D)$ is the posterior distribution.

Assuming i.i.d.'ness of the dataset $D$, the likelihood is:

$$
p(D) = \prod_{i = 1}^n p(y_i \mid x_i, \theta)
$$

Then,

$$
p(D) = \int_{\theta} p(D, \theta) d\theta = \int \prod_{i = 1}^n p(y_i \mid x_i, \theta) p(\theta) d\theta
$$

The posterior probability for $\theta$ is:

$$
p(\theta \mid \{x_i, y_i\}_{i = 1}^n) = \frac{\prod_{i = 1}^n p(y_i \mid x_i, \theta)}{\int \prod_{i = 1}^n p(y_i \mid x_i, \theta) p(\theta) d\theta}
$$

Given some $x_{\text{test}}$, we can derive the *posterior predictive distribution* as:

$$
p(y_{\text{test}} \mid x_{\text{test}}, D) = \int_{\Theta} p(y_{\text{test}}, \theta \mid x_{\text{test}}, D) d\theta
$$

$$
= \int_{\Theta} p(y_{\text{test}} \mid \theta, x_{\text{test}}, D) p(\theta \mid x_{\text{test}}, D) d\theta
$$

$$
= \int_{\Theta} p(y_{\text{test}} \mid \theta, x_{\text{test}}) p(\theta \mid D) d\theta
$$

This integral is very hard to compute since for modern models, we have billions or even trillions of parameters. Thus, we need to find some way to sample $\theta \mid D$ to compute an estimate of the expected posterior prediction.

## Monte Carlo

We want to estimate $\E_p[f(x)] = \int f(x) p(x) dx$.

!!! info "Definition: Monte Carlo Approximation"

    Sample points $x_i \sim p(x)$ such that $\sum_{i = 1}^n f(x_i) \approx \E_p[f(x)]$.

!!! quote "Important: Properties"
    The Monte Carlo estimator has good properties. Specifically, it is

    1. **Unbiased**

        $$
        \E[\frac{1}{k} \sum_{i = 1}^k f(x_i)] = \frac{1}{k} \sum_{i = 1}^k \E[f(x_i)] = \E_p[f(x)]
        $$

        All that we require for unbiasedness is identically distributed $x$'s, i.e. each $x_i \sim p(x)$.

    2. **Adheres to LLN**

        $$
        \lim_{k \to \infty} \frac{1}{k} \sum_{i = 1}^k f(x_i) =^{\text{a.s.}} \E_p[f(x)]
        $$

        This requires *almost sure convergence*.

    3. **Variance tends to $0$**

        $$
        \text{Var}[\frac{1}{k} \sum_{i = 1}^k f(x_i)] = \frac{1}{k^2} \sum_{i = 1}^K \text{Var}(f(x_i)) = \frac{1}{k} \text{Var}(f(x))
        $$

        This requires that the $x$'s are identically *and* independently distributed.

### Basic Sampling
I have learned about sampling techniques in a previous machine learning course so I have copied-and-pasted my notes here.

### Inverse Probability Transform

If we know the inverse CDF of some distribution, then we can sample randomly from that distribution by using transformed samples from a uniform distribution.

If we think of the CDF of a Gaussian distribution, most of the probability density is concentrated around the mean. So the CDF will "jump" near the mean, going from a low value to a high value. Say we we sample uniformly from $[0, 1]$ on the y-axis and walk rightwards until we hit the CDF curve, and then go straight down. We're most likely to hit the CDF curve along the mostly vertical span which, on the $x$-axis, constitutes sample points near the mean.

This is nice but requires knowing $F^{-1}$ of the distribution we wish to sample from which is burdensome.

### Rejection Sampling

**Rejection sampling** is essentially sampling from some easy-to-sample-from **proposal distribution** $q(x)$ which "covers" our target distribution $\tilde{p}(x)$. Specifically, we want $\tilde{p}(x) \leq k q(x)$ for all $x$.

- Sample $x_0 \sim k q(x)$.
- Sample $y_0 \sim \text{Uniform}[0, kq(x_0)]$.
- Accept $x_0$ if $y_0 \leq \tilde{p}(x_0)$

Basically, we know and can sample from $k q(x)$. By only sampling from the subset of $k q(x)$ corresponding to $\tilde{p}(x)$ in proportion to the height of $\tilde{p}(x)$, we can drawn samples proportionally to $p(x)$.

Rejection Sampling is a **exact-sampling procedure** which means the samples it draws exactly follow the target probability distribution.

Naturally, the proposal distribution must be chosen well and the constant $k$ must be chosen well. However, this method suffers from the curse of dimensionality in that the reject rate increases with the dimension. The accept rate can be computed as the fraction of the area occupied by $\tilde{p}(x)$ divided by the total are from which we are sampling. So we have

$$
    p(\text{Accept}) = \frac{\int \tilde{p}(x) \ dx}{\int k q(x) \ dx} = \frac{\int \tilde{p}(x)}{k}
$$

Now assume that $\tilde{p}(x)$ is normalized and that both distributions are multi-variate Gaussians, i.e. $q(x) \sim \mathcal{N}(\mu, \sigma_q^{\frac{d}{2}} I ), p(x) \sim \mathcal{N}(\mu, \sigma_p^{\frac{d}{2}} I)$ and $\sigma_q^{\frac{d}{2}} \geq \sigma_p^{\frac{d}{2}}$. Then, we have:

$$
    p(\text{Accept}) = \frac{\int p(x)}{\int q(x)} = \frac{(2 \pi \sigma_p^2)^d}{(2 \pi \sigma_q^2)^d} = \frac{\sigma_p^{2d}}{\sigma_q^{2d}} \implies k = \left ( \frac{\sigma_q}{\sigma_p} \right )^D
$$

As $D$ increases to many dimensions (i.e. if we want to sample from the posterior distribution of some neural network), the probability of acceptance decreases very quickly.

### Importance Sampling

One could view rejection sampling as wasteful given that it discards many samples. **Importance sampling** gives us a very flexible method for dealing with this problem by essentially assigning weights to samples.

We can write:

$$
\begin{align}
    \int f(x) p(x) \ dx &= \int f(x) \frac{p(x)}{q(x)} q(x) \ dx \\
    &\approx \frac{1}{J} \sum_{j = 1}^J \frac{p(x^{(j)})}{q^{(j)}} f(x^{(j)}) \\
    E_p[f(x)] &\approx E_q[f(x) w(x)], w(x) = \frac{p(x)}{q(x)}
\end{align}
$$

Basically, the weights are related to how far the sample's probability density is from the boundary between $p(x)$ and $q(x)$.

It is not necessary that $q(x)$ be bigger than $p(x)$ for all $x$.

The weakness of this method is that the **proposal distribution** must be chosen extremely carefully.

### Ancestral Sampling

**Ancestral Sampling** is essentially sampling from a Bayes net. We have some joint distribution which we specify a partial ordering on.

$$
p(a, b, c, d) = p(a) p(b) p(c \mid a, b) p(d \mid c)
$$

The algorithm is extremely simple:

- Sample from the marginal distributions.
- Conditioned on the nodes parent, sample from the nodes


This eventually gives us a sample from the joint distribution.

## MCMC

I didn't write down notes for this but I don't want to do it again. But here are 3 techniques.

#### Metropolis Hastings


#### Gibbs Sampling


#### Slice Sampling
