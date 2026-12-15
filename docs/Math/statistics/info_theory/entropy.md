# Entropy, Mutual Information

## Entropy

!!! info "Definition: Entropy"

  Let $X$ be a discrete RV taking values in alphabet $\mathcal{X}$ with pmf $p$. The entropy is

  $$
  H(X) = \sum_{x \in \mathcal{X}} p(x) \log \frac{1}{p(x)}
  $$

  The term $\log \frac{1}{p(x)}$ is called the surprisal of event $x$. So entropy is expected surprisal of a random variable.

!!! info "Definition: AEP"

  Entropy can be written as;

  $$
  H(X) = \mathbb{E}_{X \sim p} \left [ \log \frac{1}{p(x)} \right ]
  $$

  Consider $X_1, \dots, X_n \sim p$ i.i.d. If $H(X) < \infty$, by the LLN,

  $$
  \frac{1}{n} \log \frac{1}{p(X_1, \dots, X_n)} = \frac{1}{n} \sum_{i = 1}^n \log \frac{1}{p(X_i)} \to_{n \to \infty} \mathbb{E} \left [ \log \frac{1}{p(X)} \right ] = H(X)
  $$

  For $\epsilon > 0$, define the *typical set*

  $$
  T_n^{\epsilon} = \left \{ x^n \in \mathcal{X}^n \mid p(x^n) \in [2^{-n (H(X) + \epsilon)}, 2^{-n (H(X) - \epsilon)}] \right \}
  $$


## Joint Entropy, Mutual Information

!!! info "Definition: Joint, Conditional Entropy"

  For a pair $(X, Y)$ define:

  $$
  H(X, Y) = \mathbb{E}_{X, Y} \left [ \frac{1}{p(X, Y)} \right ]
  $$

  $$
  H(Y \mid X) = \mathbb{E}_{X, Y} \left [ \log \frac{1}{p(Y \mid X)} \right ] = H(X, Y) - H(X)
  $$

  As entropy works in log-space, information is additive. The joint entropy is the joint uncertainty for two random variables. The conditional entropy is the joint entropy minus the unique uncertainty associated with one of the random variables. This leaves the remaining uncertainty associated with $Y$ after having observed $X$.

!!! info "Definition: Mutual Information"

  $$
  I(X; Y) = H(X) + H(Y) - H(X, Y)
  $$
  $$
  = H(Y) - H(Y \mid X)
  $$
  $$
  = \mathbb{E}_{X, Y} \left [ \log \frac{p(X, Y)}{p(X) p(Y)}   \right ]
  $$

  This is the intersection in the venn-diagram. We add the uncertainty associated with $X$ and with $Y$ and subtract their joint uncertainty. The outcome is the information the two RVs contain about each other. 







