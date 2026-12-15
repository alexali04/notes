# Statistical decision theory, Classical Asymptotics

## Statistical decision theory

!!! info "Definition: Statistical model"

  A statistical model is a family of distributions $(P_{\theta})_{\theta \in \Theta}$:
  - Parametric: $\text{dim}(\Theta) < \infty$
  - Nonparametric: $\text{dim}(\Theta) = \infty$
  - Semiparametric: $\Theta = \Theta_1 \times \Theta_2, \text{dim}(\Theta_1) < \infty, \text{dim}(\Theta_2) = \infty$.

Observation: We observe $X \sim P_{\theta}$ with unknown $\theta \in \Theta$.

A **decision rule** is a map: $\hat{\theta}: \mathcal{X} \to A$ where $A$ is the action space.

A **loss function** is a function $L: \Theta \times A \to \R_{+}$.

The **risk** or **expected loss** of an estimator $\bar{\theta}$ under $L$ is:
$$
r(\bar{\theta}, \theta) = \mathbb{E}_{X \sim P_{\theta}}[L(\theta, \hat{\theta}(X))]
$$

!!! example "Example: Density Estimation"
  Let $(X_1, \dots, X_n) \sim f$ i.i.d. for some unknown density $f$. The parameter is $\theta = f$ and $P_{\theta} = f^{\otimes n}$. Different losses capture different goals:

  $$
  L_1(f, a) = |a - f(0)| \ \text{density at a point}
  $$

  $$
  L_2(f, a) = \int |f(x) - a(x)|^2 dx \ \text{global estimation}
  $$

## Estimator Comparison

The risk of any estimator $\hat{\theta}$ is a function of the true parameter setting $\theta$. How do we compare $\hat{\theta}_1$ vs $\hat{\theta_2}$?

### Inadmissibility

$\hat{\theta_2}$ is *inferior* to $\hat{\theta_1}$ if for every $\theta \in \Theta$, $r(\hat{\theta_2}, \theta) \geq r(\hat{\theta_1}, \theta)$ and for some $\theta$, $r(\hat{\theta_2}, \theta) > r(\hat{\theta_1}, \theta)$. Tt is never better and strictly worse at least once. Then, $\hat{\theta_2}$ is called *inadmissible*.

Admissibility is quite weak as even the constant estimator $\hat{\theta} = 0$ can be admissible.

### Bayes Risk

Given a distribution $\pi(\theta)$ over $\Theta$, the weighted average is:
$$
r_{\pi}(\hat{\theta}) = \int \pi(\theta) r(\hat{\theta}, \theta) d\theta
$$

The minimizer of this risk is called the *Bayes estimator* under $\pi$.

Note: marginalizing over the posterior is "hidden" in this formula.

$$
\int \pi(\theta) r(\hat{\theta}, \theta) d\theta = \int \pi(\theta) \mathbb{E}_{X \sim P_{\theta}}[L(\theta, \hat{\theta})] d\theta
$$
$$
= \int \sum_{x \in \mathcaL{X}} p(x \mid \theta) \pi(\theta) L(\theta, \bar{\theta}) d\theta
$$
$$
\propto \int \mathbb{E}_{}
$$