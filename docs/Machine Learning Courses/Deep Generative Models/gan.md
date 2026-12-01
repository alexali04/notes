# Generative Adversarial Networks

[TOC]

## GANs

Reference: From GAN to WGAN by Lilian Weng (Lil'Log)[^weng2017gan].

### Zero-Sum Game

**Generative Adversarial Networks** or GANs are inspired by game theory. Two models, a generator and a discriminator. These models compete with one another while making each other stronger.

!!! info "Definition: Jensen-Shannon Divergence"
    The **Jensen-Shannon Divergence** is a measure of similarity between two probability distributions, bounded by $[0, 1]$. This is symmetric and smooth.

    $$
    D_{\text{JS}}(p \mid \mid q) = \frac{1}{2} D_{\text{KL}} \left (
        p \mid \mid \frac{p + q}{2}
    \right ) + \frac{1}{2} D_{\text{KL}} \left ( q \mid \mid \frac{p + q}{2} \right )
    $$

GANs consist of a discriminator $D$ which estimates the probability of a given sample coming from the real dataset. It's like a critic. A generator $G$ otuputs synthetic samples given a noise variable input $z$, trained to capture the real data distribution.

Let $p_z$ be the data distribution over noise input $z$. Let $p_g$ be the generator's distribution over data points $x$ and $p_r$ be the data distribution over real samples $x$.

We want to ensure that the discriminator $D$'s decisions over real data is accurate by maximizing $\E_{x \sim p_r(x)}[ \log D(x)]$. When given a fakek sample $G(z), z \sim p_z(z)$, the discriminator should output a probability $D(G(z))$ close to $0$ by maximizing $\E_{z \sim p_z(z)} [\log(1 - D(G(z)))]$. The generator is trained to minimize that same quantity. In combining both aspects, $D$ and $G$ are playing a **minimax game**.

We have the loss function:

$$
\begin{aligned}
\min_G \max_D L(D, G) &= \E_{x \sim p_r(x)}[\log D(x)] + \E_{z \sim p_z(x)}[\log(1 - D(G(z)))] \\
&= \E_{x \sim p_r(x)}[\log D(x)] + \E_{z \sim p_g(x)}[\log(1 - D(x))]
\end{aligned}
$$

$\E_{x \sim p_r(x)}[\log D(x)]$ has no impact on $G$ during updates via gradient descent.

### Training Instability

We skip over some details about the optimal values for $D(x)$ and the loss function. GANs are infamously unstable - some reasons include:

- Each model updates its cost independently without respect to the other player in the game. Generally, these models are seeking Nash equilibrium.

- Since $p_r, p_g$ likely rest on low-dimensional manifolds within the ambient space, they almost certainly have disjoint supports which means we can find a discriminator that perfectly separates real and fake samples.

- When the discriminator is too strong, we are guarnateed that $D(x) = 1$ for all $x \in p_r$ and $D(x) = 0$ for all $x \in p_g$. Then, the loss $L$ falls to $0$ and we recieve no gradient to update the loss. If the discriminator is bad, the generator doesn't have accurate feedback. If the discriminator is too good, the gradient of the loss functions drops to $\epsilon$ and the learning slows down.

- Mode collapse: the generator may collapse to a setting where it produces the same outputs. The generator is only really learning to trick the discriminator, not to represent the data distribution.

- Hard to evaluate - GANs don't have a natural evaluation metric to tell us when to stop training.

References: Improved Techniques for Training GANs by Salimans et al.[^salimans2016] and Towards Principled Methods for Training Generative Adversarial Networks by Arjovsky & Bottou[^arjovsky2017].

These two papers propose a set of solutions:

1. Feature Matching - optimize the discriminator to check if the generator's outputs matche expected statistics of the real samples.

2. Minibatch Discrimination - approximate the closeness between each pair of samples $c(x_i, x_j)$ and get the summary of one data point by summing up closeness against other samples in the same batch, $o(x_i) = \sum_j c(x_i, x_j)$. $o(x_i)$ is explicitly added to the input of the model.

3. Historical Averaging - Essentially just EMA on model weights.

4. One-sided label smoothing - instead of providing $0, 1$ labels, use softened values like $0.9$ and $0.1$.

5. Virtual Batch Normalization - each data sample is normalized based on a reference batch of data, chosen once and staying the same throughout training.

6. Add continuous noise to the input of the discriminator $D$, solving the disjoint manifold support problem.

7. Use the Wasserstein metric instead of JS-Divergence.

Wasserstein distance can be preferable to KL / JS-Divergence because it still provides a meaningful representation of distance even when two distributions have disjoint support. I leave out the details for now - but even WGAN still suffers from vanishing gradients and unstable training.

### GANs, EBMs

GANs compute $\min_q \max_f J(q, f)$. EBMs estimate $\max_f \E_p[\log p(x)]$. This is equivalent to:

$$
\max_f \E_p[f(x)] - \E_p[\log Z(f)]
$$

Since $Z(f) = \int \exp(f(x)) dx$, it doesn't depend on $p$ and we can remove it from the expectation integral. So:

$$
\max_f \E_p[f(x)] - \E_p[\log Z(f)] = \max_f \E_p[f(x)] - \log Z(f)
$$

We can re-write:

$$
\log Z(f) = \log \int \exp(f(x)) dx = \log \int \frac{\exp(f(x))}{q(x)} q(x) dx
$$

We apply Jensen's inequality. In this case, it is an equality since the distribution $q$ which maximizes the quantity is tight with the log normalizing constant (just let $q = p$, the EBM distribution).

$$
= \max_q \int q(x) \log \frac{\exp(f(x))}{q(x)} dx
$$

$$
= \max_q \int q(x) [f(x) - \log q(x)] dx
$$

$$
= \max_q \E_q[f(x)] + H(q)
$$

Then, the original objective becomes:

$$
\max_f \E_p[f(x)] - \left (\max_q \E_q[f(x)] + H(q) \right )
$$

$$
= \max_f \min_q \E_p[f(x)] - \E_q[f(x)] - H(q)
$$

This is the objective function of a GAN with an entropy term called entropy regularization. Intuitively, the model and the data are playing a minimax game with the (negative) energy landscape described by $f$. $f$ wants to assign high energy to the data ($p$) and low energy to synthetic model samples ($q$). $q$ is trying to put its samples where $f$ is high.

## Appendix

### Citations

[^weng2017gan]: @article{weng2017gan,
      title={From GAN to WGAN},
      author={Lilian Weng},
      journal={lilianweng.github.io},
      year={2017},
      url={https://lilianweng.github.io/posts/2017-08-20-gan/},
    }

[^salimans2016]: @inproceedings{salimans2016improved,
      title={Improved Techniques for Training GANs},
      author={Tim Salimans and Ian Goodfellow and Wojciech Zaremba and Vicki Cheung and Alec Radford and Xi Chen},
      booktitle={Advances in Neural Information Processing Systems},
      volume={29},
      year={2016},
      eprint={1606.03498},
      archivePrefix={arXiv},
      url={https://arxiv.org/abs/1606.03498},
    }

[^arjovsky2017]: @misc{arjovsky2017principled,
      title={Towards Principled Methods for Training Generative Adversarial Networks},
      author={Martin Arjovsky and L{\'e}on Bottou},
      year={2017},
      eprint={1701.04862},
      archivePrefix={arXiv},
      url={https://arxiv.org/abs/1701.04862},
    }