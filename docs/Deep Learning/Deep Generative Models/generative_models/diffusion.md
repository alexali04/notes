# Diffusion

[TOC]

Diffusion models are similar to VAEs but factorize their generation into many smaller denoising steps.

## Variational Diffusion Models

Reference: Understanding Diffusion Models: A Unified Perspective by Calvin Luo[^luo2022].

**Hierarchical Variational Autoencoders** generalize VAEs to multiple hierarchies over latent variables. We focus on the special case where each transition down the hierarchy is Markovian, the **Markovian Hierarchical Variational Autoencoder**.

![](../../../images/mhvae.png)

Mathematically,

$$
p(x, z_{1:T}) = p(z_T) p_{\theta}(z \mid z_1) \prod_{t = 2}^T p_{\theta}(z_{t - 1} \mid z_t)
$$

$$
q_{\phi}(z_{1:T} \mid x) = q_{\phi}(z_1 \mid x) \prod_{t = 2}^T q_{\phi}(z_t \mid z_{t - 1})
$$

Here, $q$ (the encoder) gives the posterior over higher-level latents conditioned on lower-level latents while $p$ (the decoder) goes from higher-level latents towards the data distribution.

Then, we can extend the ELBO over the hierarchy of latents:

$$
\begin{aligned}
\log p(x) &= \log \int p(x, z_{1:T}) dz_{1:T} \\
&= \log \int \frac{p(x, z_{1:T}) q_{\phi}(z_{1:T} \mid x)}{q_{\phi}(z_{1:T} \mid x)} dz_{1:T} \\
&= \log \E_{q_{\phi}(z_{1:T} \mid x)} \left [
\frac{p(x, z_{1:T})}{q_{\phi}(z_{1:T} \mid x)}
\right ] \\
&\geq \E_{q_{\phi}(z_{1:T} \mid x)} \left [
\log \frac{p(x, z_{1:T})}{q_{\phi}(z_{1:T} \mid x)}
\right ]
\end{aligned}
\label{eq:elbo_latents}
$$

**Variational Diffusion Models** can be thought of as MHVAE with three restrictions:

- The latent dimension is equivalent to the data dimension.

- The encoder $q_{\phi}(z_t \mid z_{t - 1})$ is not learned but rather defined as a linear Gaussian model (a Gaussian centered around the output of the previous time-step)

- The Gaussian parameters of the encoders compose such that the distribution of the latent at final timestep $T$ is a standard Gaussian

![](../../../images/vdm.png)

!!! quote "Important: VAE vs Diffusion"
    Previously, in the VAE section, the encoder (approximating the posterior) was shown to be incredibly important. With a fixed decoder parameter setting $\theta$, we needed to learn the encoder in order to get stable likelihood estimates. However, diffusion models fix the encoder. How can this work?

    VAEs do one-step generation (going from $z$ to $x$ in one step) so the true posterior $p_{\theta}(z \mid x)$ is very complicated. Diffusions break generation into many simple steps. In fixing the encoder as a Gaussian, each reverse step is close to Gaussian so the learned decoder can almost exactly reverse the encoder step. When it does, the model's posterior matches the fixed encoder and the ELBO is a good estimate of $\log p_{\theta}(x)$.

    In short, VAE fits an encoder to the decoder but diffusion models fit the decoder to the encoder (made tractable by factoring generation).

## DDPM

We now review the mathematics for *DDPM* from Denoising Diffusion Probabilistic Models by Ho, Jain & Abbeel[^ho2020]. See also What are Diffusion Models? by Lilian Weng (Lil'Log)[^weng2021].

Diffusion models are latent variables of the form $p_{\theta}(x_0) = \int p_{\theta}(x_{0:T}) dx_{1:T}$. The joint distribution $p_{\theta}(x_{0:T})$ is called the *reverse process*{.blu} (Markovian, learned Gaussian transitions) where:

$$
p_{\theta}(x_{0:T}) = p(x_T) \prod_{t = 1}^T p_{\theta}(x_{t - 1} \mid x_t)
$$

$$
p_{\theta}(x_{t - 1} \mid x_t) = \mathcal{N}(x_{t - 1}; \mu_{\theta}(x_t, t), \Sigma_{\theta}(x_t, t))
$$

Here, $p(x_T) = \mathcal{N}(0, I)$. Unlike VAEs, diffusion models fix the approximate posterior called the *forward process*{.blu} as a Markov chain that gradually adds noise:

$$
q(x_{1:T} \mid x_0) = \prod_{t = 1}^T q(x_t \mid x_{t - 1})
$$

$$
q(x_t \mid x_{t - 1}) = \mathcal{N}(x_t; \sqrt{1 - \beta_t} x_{t - 1}, \beta_t I)
$$

!!! quote "Important: Closed Form $x_t$ sampling"
    The forward process admits sampling $x_t$ conditional on $x_0$ in closed form (composition of Gaussians). To see this, let $\alpha_t = 1 - \beta_t$, $\bar{\alpha}_t = \prod_{i = 1}^t \alpha_i$ and $\epsilon_i \sim \mathcal{N}(0, I)$.

    $$
    \begin{aligned}
    x_t &= \sqrt{\alpha_t} x_{t - 1} + \sqrt{1 - \alpha_t} \epsilon_{t - 1} \\
    &= \sqrt{\alpha_t} (\sqrt{\alpha_{t - 1}} x_{t - 2} + \sqrt{1 - \alpha_{t-1}} \epsilon_{t - 2}) + \sqrt{1 - \alpha_t} \epsilon_{t - 1} \\
    &= \sqrt{\alpha_t \alpha_{t - 1}} x_{t - 2} + \sqrt{\alpha_t} \sqrt{1 - \alpha_{t - 1}} \epsilon_{t - 2} + \sqrt{1 - \alpha_t} \epsilon_{t - 1} \\
    &= \sqrt{\alpha_t \alpha_{t - 1}} x_{t - 2} + \sqrt{(\alpha_t - \alpha_t \alpha_{t - 1}) + 1 - \alpha_t} \epsilon \\
    &= \sqrt{\alpha_t \alpha_{t - 1}} x_{t - 2} + \sqrt{1 - \alpha_t \alpha_{t - 1}} \epsilon \\
    &\vdots \\
    &= \sqrt{\bar{\alpha}_t} x_0 + \sqrt{1 - \bar{\alpha}_t} \epsilon
    \end{aligned}
    $$

    The trick with the epsilons takes advantage of the fact that if $X \sim \mathcal{N}(0, \sigma_1^2)$ and $Y \sim \mathcal{N}(0, \sigma_2^2)$, then $X + Y \sim \mathcal{N}(0, \sigma_1^2 + \sigma_2^2)$. In short, we have:

    $$
    q(x_t \mid x_0) = \mathcal{N}(x_t; \sqrt{\bar{\alpha}_t} x_0, (1 - \bar{\alpha}_t) I)
    $$

### Training, Sampling

We now go through the fairly thorough (from scratch) break-down of how train a DDPM using the variational bound on the NLL. Then, we will show the training algorithm.

Training is done by optimizing the variational bound on the NLL:

$$
\E[- \log p_{\theta}(x_0)] \geq \E_q \left [ - \frac{p_{\theta}(x_{0:T})}{q(x_{1:T} \mid x_0)}   \right ] = \E_{q} \left [
- \log p(x_T) - \log \prod_{t = 1}^T \frac{p_{\theta}(x_{t - 1} \mid x_t)}{q(x_t \mid x_{t - 1})}
\right ]
$$

$$
= \red{\E_{q} \left [
- \log p(x_T) - \sum_{t = 1}^T \log \frac{p_{\theta}(x_{t - 1} \mid x_t)}{q(x_t \mid x_{t - 1})}
\right ]}
\label{eq:base_elbo}
$$

The first ELBO inequality is exactly $\ref{eq:elbo_latents}$. There's an outer expectation over data-points which is collapsed into the expectation over $q$. The equation in red is the base form of our ELBO. We now break up $\ref{eq:base_elbo}$.

$$
\begin{aligned}
&= \E_{q} \left [
- \log p(x_T) - \sum_{t = 1}^T \log \frac{p_{\theta}(x_{t - 1} \mid x_t)}{q(x_t \mid x_{t - 1})}
\right ] \\
&= \E_{q} \left [
- \log p(x_T) - \sum_{t = 2}^T \log \frac{p_{\theta}(x_{t - 1} \mid x_t)}{q(x_t \mid x_{t - 1})} - \log \frac{p_{\theta}(x_0 \mid x_1)}{q(x_1 \mid x_0)}
\right ]
\end{aligned}
$$

Next, we condition on $x_0$ in the forward process. By Bayes rule:

$$
q(x_{t - 1} \mid x_t) = \frac{q(x_t \mid x_{t - 1}) q(x_{t - 1})}{q(x_t)}
$$

$$
q(x_{t - 1} \mid x_t, x_0) = \frac{q(x_t \mid x_{t - 1}, x_0) q(x_{t - 1} \mid x_0)}{q(x_t \mid x_0)}
$$

We'll return to why we need to do this later. We take advantage of the fact that $q$ is Markovian and write $q(x_t \mid x_{t - 1}) = q(x_t \mid x_{t - 1}, x_0)$. Then,

$$
= \E_{q} \left [
- \log p(x_T) - \sum_{t = 2}^T \log \frac{p_{\theta}(x_{t - 1} \mid x_t)}{q(x_{t - 1} \mid x_t, x_0)} \cdot \frac{q(x_{t - 1} \mid x_0)}{q(x_t \mid x_0)}
- \log \frac{p_{\theta}(x_0 \mid x_1)}{q(x_1 \mid x_0)}
\right ]
$$

The $q(x_{t - 1} \mid x_0)$ and $q(x_t \mid x_0)$ telescope leaving only $- \log q(x_t \mid x_0)$ and $\log q(x_T \mid x_0)$. So we have:

$$
= \E_{q} \left [
- \log \frac{p(x_T)}{q(x_T \mid x_0)} - \sum_{t = 2}^T \log \frac{p_{\theta}(x_{t - 1} \mid x_t)}{q(x_{t - 1} \mid x_t, x_0)} - \log p_{\theta}(x_0 \mid x_1)
\right ]
$$

$$
= \E_{q} \left [
D_{\text{KL}}(q(x_T \mid x_0) \mid \mid p(x_T)) + \sum_{t = 2}^T D_{\text{KL}}(q(x_{t - 1} \mid x_t, x_0) \mid \mid p_{\theta}(x_{t - 1} \mid x_t)) - \log p_{\theta}(x_0 \mid x_1)
\right ]
$$

Let $L_T = D_{\text{KL}}(q(x_T \mid x_0) \mid \mid p(x_T)), L_{t - 1} = \sum_{t = 2}^T D_{\text{KL}}(q(x_{t - 1} \mid x_t, x_0) \mid \mid p_{\theta}(x_{t - 1} \mid x_t))$ and $L_0 = - \log p_{\theta}(x_0 \mid x_1)$.

In $L_T$, both distributions $q(x_T \mid x_0)$ and $p(x_T)$ are Gaussian so this can be computed analytically. In $L_{t - 1}$, $p_{\theta}(x_{t - 1} \mid x_t)$ is also Gaussian (with mean / variance parameterized by a neural network). Additionally,

$$
q(x_{t - 1} \mid x_t, x_0) = \mathcal{N}(x_{t - 1} \mid \tilde{\mu}_t(x_t, x_0), \tilde{\beta}_t I)
$$

We leave the proof to the appendix. Therefore, all KL-divergences involved are comparisons between Gaussians so we can compute them in closed form. The original DDPM paper likens this to Rao-Blackwellization.

By fixing forward process variances $\beta_t$ as constants, the first term becomes a constant w.r.t. $\theta$. The approximate posterior $q$ has no learnable parameters so we can ignore $L_T$.

In computing $L_{1:T - 1}$, we essentially want the decoder $p_{\theta}(x_{t - 1} \mid x_t)$ to match the forward process posterior $q(x_{t - 1} \mid x_t, x_0)$. Recall that $p_{\theta}(x_{t - 1} \mid x_t) = \mathcal{N}(x_{t - 1}; \mu_{\theta}(x_t, t), \Sigma_{\theta}(x_t, t))$ for $1 < t \leq T$. The DDPM paper sets $\Sigma_{\theta}(x_t, t) = \sigma_t^2 I$ to "untrained time-dependent constants". Then,

$$
L_{t - 1} = \E_q \left [
\frac{1}{2 \sigma_t^2} || \tilde{\mu}_t(x_t, x_0) - \mu_{\theta}(x_t, t)||^2
\right ] + C
$$

The most straightforward parameterization is just to make the neural network predict the mean of the forward process posterior. The DDPM paper demonstrates we can also predict the noise via $\epsilon_{\theta}$. The DDPM paper also demonstrated that variational diffusion models highly resemble denoising score matching.

Thus, we present the algorithms for training / sampling from these *Gaussian diffusion models*.

!!! abstract "Algorithm: Gaussian Diffusion Training (ELBO)"
    1. Sample data-point $x_0 \sim q(x_0)$.
    2. Sample time $t \sim \text{Unif}(\{1, \dots, T\})$.
    3. Sample noise $\epsilon \sim \mathcal{N}(0, I)$.
    5. Forward process, $x_t = \sqrt{\bar{\alpha}_t} x_0 + \sqrt{(1 - \bar{\alpha}_t)} \epsilon$.
    6. Take a gradient descent step on :

    $$
    \nabla_{\theta} \frac{1}{2 \sigma_t^2} || \tilde{\mu}_t(x_t, x_0) - \mu_{\theta}(x_t, t)||^2
    $$

!!! abstract "Algorithm: Sampling from Gaussian Diffusion Models"
    1. Sample $x_t \sim \mathcal{N}(0, I)$.
    2. for $t = T, \dots, 1$:
    3. $\quad z \sim \mathcal{N}(0, 1)$ if $t > 1$, else $z = 0$.
    4. $\quad x_{t - 1} = \mu_{\theta}(x_t, t) + \sigma_t z$.
    5. return $x_0$.

### Equivalence to Score Matching





For a more complete treatment of diffusion models, check out [x].


## Appendix

### ELBO - Jensen

We show an alternative derivation of the ELBO term via Jensen's inequality (since $\log$ is concave).

$$
\begin{aligned}
\log p(x) &= \log \int p(x, z) dz \\
&= \log \int \frac{p(x, z) q_{\phi}(z \mid x)}{q_{\phi}(z \mid x)} dz \\
&= \log \E_{q_{\phi}(z \mid x)} \left [
\frac{p(x, z)}{q_{\phi}(z \mid x)}
\right ] \\
&\geq \E_{q_{\phi}(z \mid x)} \left [ \log
\frac{p(x, z)}{q_{\phi}(z \mid x)}
\right ]
\end{aligned}
$$

### Gaussian $q(x_{t - 1} \mid x_t, x_0)$


[^luo2022]: @misc{luo2022understandingdiffusionmodelsunified,
      title={Understanding Diffusion Models: A Unified Perspective},
      author={Calvin Luo},
      year={2022},
      eprint={2208.11970},
      archivePrefix={arXiv},
      url={https://arxiv.org/abs/2208.11970},
    }

[^ho2020]: @inproceedings{ho2020denoising,
      title={Denoising Diffusion Probabilistic Models},
      author={Jonathan Ho and Ajay Jain and Pieter Abbeel},
      booktitle={Advances in Neural Information Processing Systems},
      volume={33},
      pages={6840--6851},
      year={2020},
      eprint={2006.11239},
      archivePrefix={arXiv},
      url={https://arxiv.org/abs/2006.11239},
    }

[^weng2021]: @article{weng2021diffusion,
      title={What are Diffusion Models?},
      author={Lilian Weng},
      journal={lilianweng.github.io},
      year={2021},
      url={https://lilianweng.github.io/posts/2021-07-11-diffusion-models/},
    }
