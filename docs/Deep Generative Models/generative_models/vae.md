# VAE

[TOC]

## VAE

We now move from EBMs to VAEs or **Variational Autoencoders**. VAEs are the most straightforward example of **latent variable generative models**. VAEs, Diffusion Models, Normalizing Flows, and GANs can all be viewed as different ways of doing generative modeling with latent variables. All of these models sample some noisy latent $z$ and convert it into realistic data $x$.

### AutoEncoder

Reference: Auto-Encoding Variational Bayes by Kingma & Welling[^kingma2013].

!!! info "Definition: Auto-Encoder"
    An **autoencoder** is a model that takes some vector $x$, compresses it into a lower-dimensional vector $z$ and decompresses $z$ back to $x$. Here,

    $$
    z = h_{\phi}(x), x' = f_{\theta}(z)
    $$

    Here, $h_{\phi}$ is an encoder and $f_{\theta}$ is a decoder. Typically, both functions are neural networks.

The parameters $\{\theta, \phi\}$ are learned jointly, typically via something like MSE:

$$
L_{\text{AE}}(\theta, \phi) = \frac{1}{n} \sum_{i = 1}^n (x_i - f_{\theta}(h_{\phi}(x_i)))^2
$$

### Variational Bayes

**Variational Auto-Encoders** are like probabilistic versions of autoencoders. The following derivation is taken from From Autoencoder to Beta-VAE by Lilian Weng (Lil'Log)[^weng2018].

A VAE can be viewed as a directed PGM $z \to x$. Instead of taking some input $x$ into a fixed vector $z$, we map it to a posterior distribution $p_{\theta}(z \mid x)$. This requires a prior $p(z)$ and a likelihood $p_{\theta}(x \mid z)$. The likelihood function is a conditional distribution parameterized by $\theta$ called the **decoder**.

Suppose we know the real $\theta^*$ for this distribution. To sample some $x_i$, we:

1. Sample $z_i \sim p(z)$.

2. Sample $x_i \sim p_{\theta^*}(x \mid z = z_i)$.

The optimal parameter $\theta^*$ is the one that maximizes the probability of real data samples:

$$
\theta^* = \argmax_{\theta} \prod_{i = 1}^n p_{\theta}(x_i)
$$

$$
= \argmax_{\theta} \sum_{i = 1}^n \log p_{\theta}(x_i)
$$

$$
= \argmax_{\theta} \sum_{i = 1}^n \log \int p_{\theta}(x_i \mid z) p(z) dz
$$

This integral is analytically intractable but crucially, hard to estimate. We want to estimate $\int p_{\theta}(x_i \mid z) p(z) dz$. Ideally, we could just sample $z \sim p(z)$ and then compute the density $p(x_i \mid z = z)$ and multiply the densities together. Then, we should just average those to estimate $p_{\theta}(x_i)$.

The problem is that $p_{\theta}(x_i \mid z = z), z \sim p(z)$ is nearly always $0$. Randomly sampled latents from the prior basically have zero chance of producing the observed data. Generally, the $z$'s that are likely to produce the observed $x$ occupy a tiny fraction of the prior's probability so the estimate has very high variance. As a consequence, rejection-sampling also won't work since our rejection rate will be too high.

We need to do importance sampling. Ideally, we want some tractable proposal distribution $q(z)$ which puts a lot of probability on the $z$'s that could generate $x_i$'s.

$$
p_{\theta}(x_i) = \E_{z \sim q(z)} \left [ p_{\theta}(x_i \mid z) \cdot \frac{p(z)}{q(z)} \right ]
$$

The best proposal is the posterior $p_{\theta}(z \mid x_i)$ as it ensures that the weights are just the likelihoods themselves $p_{\theta}(x_i)$. However,

$$
p_{\theta}(z \mid x) = \frac{p_{\theta}(x \mid z) p(z)}{p_{\theta}(x)}
$$

so this quantity assumes we already have access to the likelihood $p_{\theta}(x)$. Instead, we can train an encoder network $q_{\phi}(z \mid x)$ meant to approximate the posterior distribution. This can stabilize our likelihood estimate.

We can use KL-Divergence to do this (specifically, the reverse KL):

$$
\min_{\phi} D_{\text{KL}}(q_{\phi}(z \mid x) \mid \mid p_{\theta}(z \mid x))
$$

We need to use the reverse KL as we do not have the ability to sample from $p_{\theta}(z \mid x)$ and the forward KL is an expectation over the true posterior. The goal here is to isolate all of the terms we cannot compute on one side. This involves $p_{\theta}(x)$ and $p_{\theta}(z \mid x)$.

$$
\begin{aligned}
&= \int q_{\phi}(z \mid x) \log \frac{q_{\phi}(z \mid x)}{p_{\theta}(z \mid x)} dz \\
&= \int q_{\phi}(z \mid x) \log \frac{q_{\phi}(z \mid x) p_{\theta}(x)}{p_{\theta}(z, x)} dz \\
&= \int q_{\phi}(z \mid x) \left (\log p_{\theta}(x) + \log \frac{q_{\phi}(z \mid x)}{p_{\theta}(z, x)} \right ) dz \\
&= \log p_{\theta}(x) + \int q_{\phi}(z \mid x) \log \frac{q_{\phi}(z \mid x)}{p_{\theta}(z, x)} dz \\
&= \log p_{\theta}(x) + \int q_{\phi}(z \mid x) \log \frac{q_{\phi}(z \mid x)}{p_{\theta}(x \mid z) p(z)} \\
&= \log p_{\theta}(x) + \E_{q_{\phi}(z \mid x)} \left [
    \log \frac{q_{\phi}(z \mid x)}{p(z)} - \log p_{\theta}(x \mid z)
\right ] \\
&= \log p_{\theta}(x) + D_{\text{KL}}(q_{\phi}(z \mid x) \mid \mid p(z)) - \E_{q_{\phi}(z \mid x)}[\log p_{\theta}(x \mid z)]
\end{aligned}
$$

Rearranging, we have:

$$
\log p_{\theta}(x) - D_{\text{KL}}(q_{\phi}(z \mid x) \mid \mid p_{\theta}(z \mid x)) = \red{\E_{q_{\phi}(z \mid x)}[\log p_{\theta}(x \mid z)] - D_{\text{KL}}(q_{\phi}(z \mid x) \mid \mid p(z))}
$$

When learning the true distribution, we want to maximize the log-likelihood while minimizing the difference between the approximated and true posterior. Thus, our loss is:

$$
\begin{aligned}
L_{\text{VAE}}(\theta, \phi) &= - \log p_{\theta}(x) + D_{\text{KL}}(q_{\phi}(z \mid x) \mid \mid p_{\theta}(z \mid x)) \\
&= - \E_{q_{\phi}(z \mid x)}[\log p_{\theta}(x \mid z)] + D_{\text{KL}}(q_{\phi}(z \mid x) \mid \mid p(z))
\end{aligned}
$$

This loss function is known as the **ELBO**{.red} or the *evidence lower bound*. It's a lower-bound - since KL-Divergence is always non-negative:

$$
- L_{\text{VAE}}(\theta, \phi) = \log p_{\theta}(x) - D_{\text{KL}}(q_{\phi}(z \mid x) \mid \mid p_{\theta}(z \mid x)) \leq \log p_{\theta}(x)
$$

By minimizing the loss, we are maximizing a lower bound on the log-likelihood.

### Reparameterization Trick

The ELBO involves expectations which involve sampling $z \sim q_{\phi}(z \mid x)$. In this form, we cannot backpropagate to compute gradients. We use the reparameterization trick. Suppose $z \sim q_{\phi}(z \mid x_i) = \mathcal{N}(z; \mu_i, \sigma^2_i I)$. We can set $z = \mu + \sigma \odot \mathcal{N}(0, I)$. The two are equivalent but in the latter form, we can backpropagate through the parameterized mean and variance of a distribution.

We directly set the encoder to output two $d$-dimensional vectors, corresponding to the mean $\mu_{\phi}$ and the diagonal covariance $\log \sigma_{\phi}$.

!!! quote "Important: Variational Bound on MLE"
    In order to do MLE, we needed to estimate the likelihood $p_{\theta}(x)$ which would've required marginalizing over all latents $z$. This integral is analytically intractable and hard to estimate via sampling - $z$'s sampled from the prior are very unlikely to produce the observed $x$ so our likelihood estimate of $p_{\theta}(x)$ is very high variance. We need to do importance sampling and choose an appropriate proposal distribution. Ideally, we would like to sample from the posterior but that requires knowing the likelihood $p_{\theta}(x)$ in the first place.

    Instead, we can optimize the reverse KL-divergence between a learned posterior and the actual posterior. After isolating inaccessible terms, we end up with a regularized reconstruction objective which jointly trains both the encoder and decoder at the same time (minimizing an upper bound (NELBO) on the NLL). The result is a generative model which is able to produce realistic samples starting with latents sampled from the prior.

### Expectation-Maximization

https://maurocamaraescudero.netlify.app/post/variational-auto-encoders-and-the-expectation-maximization-algorithm/

## VQ-VAE

https://arxiv.org/pdf/1711.00937


[^kingma2013]: @misc{kingma2013autoencodingvariationalbayes,
      title={Auto-Encoding Variational Bayes},
      author={Diederik P. Kingma and Max Welling},
      year={2013},
      eprint={1312.6114},
      archivePrefix={arXiv},
      url={https://arxiv.org/abs/1312.6114},
    }

[^weng2018]: @article{weng2018VAE,
      title={From Autoencoder to Beta-VAE},
      author={Lilian Weng},
      journal={lilianweng.github.io},
      year={2018},
      url={https://lilianweng.github.io/posts/2018-08-12-vae/},
    }