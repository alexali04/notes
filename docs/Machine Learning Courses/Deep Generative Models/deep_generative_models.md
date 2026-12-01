# Deep Generative Models

[TOC]

## EBM


The following is taken from How to Train Your Energy-Based Models by Song & Kingma[^song2021].

Probabilistic models require a *tractable likelihood*. This allows for straightfoward comparison between models and optimization via MLE. Even if the likelihood isn't completely tractable, we can often optimize a *variational lower-bound* on the likelihood.

Models with tractable likelihoods are constrained in that they are defined as a sampling procedure. Auto-regressive models factorize the joint distribution as a product of conditional distributions. Flow-based models model the data distribution as a sequence of invertible transformations from some base distribution.

**Energy-based models** only specify the unnormalized negative log-probability called the *energy function*. The energy function need not integrate to $1$ and can be parameterized with any non-linear regression function. While they are more flexible, absent an exact likelihood / sampling procedure, training is difficult.

This paper presents three methods for training EBMs - MCMC sampling, Score Matching, and Noise Contrastive Estimation.

!!! info "Definition: Energy Based Models"
    EBMs specify a energy function $E_{\theta}(x)$. The probability density of some sample $x$ is given by:

    $$
    p_{\theta}(x) = \frac{\exp(-E_{\theta}(x))}{Z_{\theta}}
    $$

    $$
    Z_{\theta} = \int \exp(- E_{\theta}(x)) dx
    $$

    The partition function is constant w.r.t. $x$ but is a function of $\theta$.

### EBM Motivation

We take a brief detour for motivation and show we can derive EBMs from the principle of *maximum entropy*. Consider the following variational problem over the space of distributions $\Delta$.

$$
\max_{P \in \Delta} H(P) = \int P(x) \log \frac{1}{P(x)} dx, \ \E_{P(x)}[f(x)] = \mu
$$

where $f$ is some vector of statistics. Why maximum entropy? Suppose you know some data statistics (mean, variance). The maximum entropy principle states to pick the distribution with the highest entropy while still matching those statistics - any lower-entropy distribution is making assumptions about where the distribution is concentrated without evidence.

We can solve MaxEnt via calculus of variations, associating with the functional:

$$
\mathcal{L}(P, \alpha, \eta) = \int P(x) \log \frac{1}{P(x)} dx - \alpha \left(
\int P(x) dx - 1 \right) - \left ( \eta^T \E_{P(x)}[f(x)] - \mu \right )
$$

with Lagrange multipliers $\alpha, \eta$. The entropy attains its maximum when:

$$
\frac{\delta \mathcal{L}}{\delta P} P = \log P(x) + 1 - \alpha - eta^T f(x) = 0
$$

Solving for $P(x)$, we get:

$$
\log P(x) = \eta^T f(x) + \alpha - 1 \implies P(x) \propto \exp(\eta^T f(x))
$$

To show this is a maximum, you can take the second variation. This is the form of the exponential family and why EBMs take a similar form.

EBMs have advantages. They can be easily combined:

$$
P_1(x) \propto \exp(f_{\theta_1}(x)), P_2(x) \propto \exp(f_{\theta_2}(x))
$$

Then, $P(x) \propto P_1(x) P_2(x) \propto \exp(f_{\theta_1}(x) + f_{\theta_2}(x))$.

It is also easy to analyze relationships between different coordinates. Suppose $x, y$ represent different data types. Then, $P(x, y) \propto \exp(\psi(y)^T \varphi(y))$.

However, they have several disadvantages. They're hard to sample from (MCMC), hard to evaluate (due to intractability of $Z_{\theta}$) and hard to learn due to $Z_{\theta}$.

### Training - MCMC

We return to the paper and present how train your EBM. Specifically, we can do maximum likelihood training with MCMC sampling, Score Matching, and Noise Contrastive Estimation. We begin with MCMC.

MLE proceeds like $\E_{x \sim p_{\text{data}}(x)}[ \log p_{\theta}(x)]$. Maximizing likelihood is equivalent to minimizing KL-divergence between $p_{\text{data}}(x)$ and $p_{\theta}(x)$ - **why?**{.red}:

$$
- \E_{x \sim p_{\text{data}}(x)}[ \log p_{\theta}(x)] = D_{\text{KL}}(p_{\text{data}}(x) \mid \mid p_{\theta}(x)) - \E_{x \sim p_{\text{data}}(x)}[\log p_{\text{data}}(x)]
$$

The last term is constant w.r.t. $\theta$ so optimizing likelihood is minimizing the KL-divergence between the model's distribution and the data distribution.

EBMs cannot compute likelihoods since they don't have access to $Z_{\theta}$. However, with MCMC procedures, they can estimate the gradient of the log-likelihood and perform gradient ascent to do likelihood maximization. Intuitively, we want the network to assign low-energy to observed samples and high-energy everywhere else.

In particular,

$$
\nabla_{\theta} \log p_{\theta}(x) = \nabla_{\theta} (- E_{\theta}(x) - \log Z_{\theta})
$$

$$
= - \nabla_{\theta} E_{\theta}(x) - \E_{x \sim p_{\theta}(x)}[- \nabla_{\theta} E_{\theta}(x)]
$$

The first term on the RHS is $- \nabla_{\theta} E_{\theta}[x_{\text{data}}]$ in other words, seeking to decrease energy at the real data.

The second term is $\nabla_{\theta} E_{\theta}[x_{\text{model}}]$, seeking to increase energy for the model samples. Raising energy just for model samples is enough because that's the area the model currently assigns low energy (when it should assign high energy). Eventually, once the model samples are similar to the real data, the two gradients should cancel out.

The first term can be evaluated via auto-differentiation. Recall that for an exponential family, $\frac{d A(\eta)}{d \eta} = \E_{\eta}[T(x)]$. In this case, the integrand is $\exp(\eta^T T(x))$ and its derivative w.r.t. $\eta$ is $T(x) \exp(\dots)$. In EBMs, the integrand is $\exp(-E_{\theta}(x))$ and the derivative doesn't have a closed form so it's just $- \nabla_{\theta} E_{\theta}(x) \exp(\dots)$. Therefore,

$$
\nabla_{\theta} \log Z_{\theta} = \E_{x \sim p_{\theta}(x)}[- \nabla_{\theta} E_{\theta}(x)]
$$

Using MCMC procedures we can sample $\tilde{x} \sim p_{\theta}(x)$. Then, we can compute our estimate of the gradient of the log-partition function as $\nabla_{\theta} \log Z_{\theta}(x) \approx - \sum_{i = 1}^k \nabla_{\theta} E_{\theta}(\tilde{x})$ and do gradient ascent.

!!! quote "Important: Maximum Likelihood vs Marginal Likelihood"
    The term $Z(\theta)$ is the partition function integrating over data points $x$. Although it is a normalizing constant, it is distinct from the *marginal likelihood* which integrates over parameters $\theta$.

We naturally have access to the first term using auto-diff. Since the second term is just the gradient of the EBM w.r.t. $\theta$ where $x$ is sampled from the model's learned distribution of data, as long as we can draw random samples, we can perform gradient ascent on the log-likelihood w.r.t. $\theta$.


!!! abstract "Algorithm: MCMC for MLE"
    We want to optimize

    $$
    \nabla_{\theta} \log p_{\theta}(x) = - \nabla_{\theta} E_{\theta}(x) + \E_{x \sim p_{\theta}(x)}[\nabla_{\theta} E_{\theta}(x)]
    $$

    Start with $\theta_t$.

    1. Draw real data $x_1, \dots, x_n \sim p_{\text{data}}(x)$.
    2. Draw $m$ samples from the model using Langevin MCMC. Specifically, sample noise $\tilde{x}^0$ and repeat:

        $$
        \tilde{x}^{k + 1} \leftarrow \tilde{x}^k - \frac{\epsilon^2}{2} \nabla_x E_{\theta_t}(\tilde{x}^k) + \epsilon z, \ z \sim \mathcal{N}(0, I)
        $$

    3. Compute gradient estimate

        $$
        \hat{\nabla}_{\theta_t} = - \frac{1}{n} \sum_{i = 1}^n \nabla_{\theta_t} E_{\theta_t}(x_i) + \frac{1}{m} \sum_{j = 1}^m \nabla_{\theta_t} E_{\theta_t}(\tilde{x}_j)
        $$

    4. Update

    $$
    \theta_{t + 1} \leftarrow \theta_t + \eta \hat{\nabla}_{\theta_t}
    $$

In short, we use real data to compute the gradient of the negative energy (assign lower energy to real samples). We then generate samples from the network (doing gradient descent on the learned energy landscape) to estimate the gradient of the partition function. Then, we can add the two to get a gradient estimate of the log-likelihood.

Note that this is merely for density estimation, i.e. learning $p(x)$ to get a generative model. For supervised learning, energy takes the input and label and defines $E_{\theta}(x, y)$. The normalizing constant sums over labels $y$. In a discrete classification scenario, thisis just a standard classification model. In a continuous or structured $y$, the normalizing constant becomes intractable again.

### Score Matching

If two continuously differentiable real-valued functions $f(x)$ and $g(x)$ have equal first derivatives everywhere, then $f(x) = g(x) + C$. When $f(x)$ and $g(x)$ are log density functions with equal first derivatives, then they have equivalent normalizing constants and $f(x) = g(x)$. Therefore, one can learn an EBM by matching the first derivative of its log-PDF with the first derivative of the log-PDF of the data distribution. This is called **score matching**[^hyvarinen2005].

Recall:

$$
\nabla_x \log p_{\theta}(x) = - \nabla_x E_{\theta}(x) - \nabla_{x} \log Z_{\theta} = - \nabla_x E_{\theta}(x)
$$

since the partition function is constant w.r.t $x$.
!!! info "Definition: Score Matching (Fisher)"
    Let $p_{\text{data}}$ be the data distribution. The basic Score Matching objective minimizes the *Fisher Divergence*:

    $$
    D_F(p_{\text{data}}(x) \mid \mid p_{\theta}(x)) = \E_{p_{\text{data}}(x)} \left [
    \frac{1}{2} || \nabla_x \log p_{\text{data}}(x) - \nabla_x \log p_{\theta}(x)||^2
    \right ]
    $$

This is impractical since we typically don't have access to $\nabla_x \log p_{\text{data}}(x)$. Under regularity conditions, the Fisher divergence can be re-written using integration by parts:

$$
D_F(p_{\text{data}}(x) \mid \mid p_{\theta}(x)) =  \E_{p_{\text{data}}(x)} \left [
\frac{1}{2} \sum_{i = 1}^d \left ( \frac{\partial E_{\theta}(x)}{\partial x_i} \right )^2 + \frac{\partial^2 E_{\theta}(x)}{(\partial x_i)^2}
\right ]
$$

$$
= \E_{p_{\text{data}}(x)} [\text{Tr}(\nabla^2_x E_{\theta}(x)) + \frac{1}{2} || \nabla_x E_{\theta}(x) ||^2]
$$

where $d$ is the dimensionality of $x$ and $\nabla^2_x E_{\theta}(x)$ is the Hessian of the energy w.r.t. $x$. Naturally, for high-dimensionality, the Hessian is very expensive to compute.

#### Denoising Score Matching

The score matching objective requires regularity conditions for $\log p_{\text{data}}(x)$ (continuously differentiable, finite everywhere). However, a distribution of images is discrete and bounded - $\log p_{\text{data}}$ is discontinuous and negative infinity outside the range.

Thus, we can add a bit of noise to each data point, $\tilde{x} = x + \epsilon$. As long as $p(\epsilon)$ is smooth, the noisy data distribution, $q(\tilde{x}) = \int q(\tilde{x} \mid x) p_{\text{data}}(x) dx$ is smooth and the Fisher divergence $D_F(q(\tilde{x}) \mid \mid p_{\theta}(\tilde{x}))$ is a proper objective.

Vincent[^vincent2011] showed that:

$$
D_F(q(\tilde{x}) \mid \mid p_{\theta}(\tilde{x})) = \E_{q(\tilde{x})} \left [
\frac{1}{2} || \nabla_x \log q(\tilde{x}) - \nabla_x \log p_{\theta}(\tilde{x}) ||_2^2
\right ]
$$

$$
= \E_{q(x, \tilde{x})} \left [
\frac{1}{2} || \nabla_x \log q(\tilde{x} \mid x) - \nabla_x \log p_{\theta}(\tilde{x}) ||_2^2
\right ]
$$

This completely avoids the unknown term and second-order derivatives. Formulas can be traced back to Tweedie's formula and SURE (Stein's Unbiased Risk Estimation).

When $p_{\text{data}}$ is already well-behaved and satisfies the regularity conditions given by Score Matching, $D_F(q(\tilde{x}) \mid \mid p_{\theta}(\tilde{x})) \neq D_F(p_{\text{data}}(x) \mid \mid p_{\theta}(x))$. The optimal EBM matches the noisy distribution and not the data distribution.


### NCSN

The following is taken from "Generative Modeling by Estimating Gradients of the Data Distribution" by Song & Ermon[^song2019].

Score-matching is not scalable due to the computation of $\text{Tr}(\nabla_x s_{\theta}(x))$. Denoising score-matching cirucmvents the trace computation *but* the optimal score network only learns the score of the data distribution at very low noise levels. Sliced score-matching is more expensive than regular score-matching.

Generally, score-based generative modeliing faces two major obstacles.

1. The manifold hypothesis suggests that the data distribution is clustered on a low-dimensional manifold embedded in a higher-dimensional ambient space. First, the score is a gradient taken in the *ambient space* meaning it is undefined when confining $x$ to the low-dimensional space. Second, the score-matching objective only provides a *consistent* estimator when the support of the data distribution is the ambient space.

2. In regions of low data density, score matching is too low sample to estimate the score accurately. This means that Langevin dynamics (which we use to sample from the model, like in the EBM section) may not be able to traverse low-density regions to go from one mode to another.

![](../../images/low_sample_score.png){ .center width="400" }

**Noise Conditional Score Networks** find that perturbing the data with random Gaussian noise makes the data distribution easier to model. It means the perturbed data distribution isn't confined to the low-dimensional manifold making score-estimation well-defined. Gaussian noise also fills the low-density regions. By using multiple levels of noise, NCSN achieves a sequence of noise-perturbed distributions which converge to the true data distribution.

!!! info "Definition: Noise Conditional Score Networks"
    Consider a sequence of noise levels $\sigma_1, \dots, \sigma_L$ where $\sigma_j / \sigma_{j + 1} > 1$. So $\sigma_1$ corresponds to a high-noise level and $\sigma_L$ to a low-noise level.

    Let $q_{\sigma}(\tilde{x}) = \int p_{\text{data}}(x) \ \mathcal{N}(\tilde{x} \mid x, \sigma^2 I) \ dx$ be the perturbed data distribution. We want to train a conditional score network to jointly estimate the scores of all perturbed data distributions,

    $$
    s_{\theta}(x, \sigma) \approx \nabla_x \log q_{\sigma}(x)
    $$

    The noise distribution is $q_{\sigma}(\tilde{x} \mid x) = \mathcal{N}(\tilde{x} \mid x, \sigma^2 I)$. Therefore, $\nabla_{\tilde{x}} \log q_{\sigma}(\tilde{x} \mid x) = - \frac{\tilde{x} - x}{\sigma^2}$. For a given $\sigma$, the objective (taken from DSM) is:

    $$
    l(\theta, \sigma) = \frac{1}{2} \E_{p_{\text{data}}} \E_{\tilde{x} \sim \mathcal{N}(x, \sigma^2 I)} \left [
    \left | \left | s_{\theta}(\tilde{x}, \sigma) + \frac{\tilde{x} - x}{\sigma^2} \right | \right |_2^2
    \right ]
    $$

    We combine this for all $\sigma$ to get:

    $$
    L(\theta, \{\sigma_i\}_{i = 1}^L) = \frac{1}{L} \sum_{i = 1}^L \lambda(\sigma_i) l(\theta, \sigma_i)
    $$

    where $\lambda(\sigma_i)$ is a coefficient function dependeing on $\sigma_i$.

In the loss derived in DSM, the network was trained such that the *score of the network* matched the score of the single noise-perturbed distribution. Generally, EBMs produce a scalar $E_{\theta}(x)$ and the score is derived from a backwards pass. NCSNs directly output a $d$-dimensional vector and are parameterized to directly predict the score of the noise-perturbed distribution.

![alt text](../../images/annealed_langevin.png){ .center width="400" }

The idea of progressively de-noising will be revisited soon. These models are known as **diffusion models**.


## VAE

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

### Reparameterization

The ELBO involves expectations which involve sampling $z \sim q_{\phi}(z \mid x)$. In this form, we cannot backpropagate to compute gradients. We use the reparameterization trick. Suppose $z \sim q_{\phi}(z \mid x_i) = \mathcal{N}(z; \mu_i, \sigma^2_i I)$. We can set $z = \mu + \sigma \odot \mathcal{N}(0, I)$.

We directly set the encoder to output two $d$-dimensional vectors, corresponding to the mean $\mu_{\phi}$ and the diagonal covariance $\log \sigma_{\phi}$.

### Summary

In short, in order to do MLE, we needed to estimate the likelihood $p_{\theta}(x)$ which would've required marginalizing over all latents $z$. This integral is analytically intractable and hard to estimate via sampling - $z$'s sampled from the prior are very unlikely to produce the observed $x$ so our likelihood estimate of $p_{\theta}(x)$ is very high variance. We need to do importance sampling and choose an appropriate proposal distribution. Ideally, we would like to sample from the posterior but that requires knowing the likelihood $p_{\theta}(x)$ in the first place.

Instead, we can optimize the reverse KL-divergence between a learned posterior and the actual posterior. After isolating inaccessible terms, we end up with a regularized reconstruction objective which jointly trains both the encoder and decoder at the same time (minimizing an upper bound (NELBO) on the NLL). The result is a generative model which is able to produce realistic samples starting with latents sampled from the prior.

## Diffusion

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

### MHVAE

Reference: Understanding Diffusion Models: A Unified Perspective by Calvin Luo[^luo2022].

**Hierarchical Variational Autoencoders** generalize VAEs to multiple hierarchies over latent variables. We focus on the special case where each transition down the hierarchy is Markovian, the **Markovian Hierarchical Variational Autoencoder**.

![](../../images/mhvae.png)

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

### VDM / DDPM

**Variational Diffusion Models** can be thought of as MHVAE with three restrictions:

- The latent dimension is equivalent to the data dimension.

- The encoder $q_{\phi}(z_t \mid z_{t - 1})$ is not learned but rather defined as a linear Gaussian model (a Gaussian centered around the output of the previous time-step)

- The Gaussian parameters of the encoders compose such that the distribution of the latent at final timestep $T$ is a standard Gaussian

![](../../images/vdm.png)

!!! quote "Important: VAE vs Diffusion"
    Previously, in the VAE section, the encoder (approximating the posterior) was shown to be incredibly important. With a fixed decoder parameter setting $\theta$, we needed to learn the encoder in order to get stable likelihood estimates. However, diffusion models fix the encoder. How can this work?

    VAEs do one-step generation (going from $z$ to $x$ in one step) so the true posterior $p_{\theta}(z \mid x)$ is very complicated. Diffusions break generation into many simple steps. In fixing the encoder as a Gaussian, each reverse step is close to Gaussian so the learned decoder can almost exactly reverse the encoder step. When it does, the model's posterior matches the fixed encoder and the ELBO is a good estimate of $\log p_{\theta}(x)$.

    In short, VAE fits an encoder to the decoder but diffusion models fit the decoder to the encoder (made tractable by factoring generation).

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

#### DDPM Training, Sampling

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

## Normalizing Flows

### Change of Variables

Reference: Calculus (5th edition) by James Stewart[^stewart2003].

Consider evaluating the integral $\int 2x \sqrt{1 + x^2} dx$. A typical solution is to perform a change of variables, $u = 1 + x^2$. Then, $\frac{du}{dx} = 2x$ and

$$
\int \sqrt{1 + x^2} \ 2x \ dx = \int \sqrt{u} \ du = \frac{2}{3} u^{3 / 2} + C = \frac{2}{3} (1 + x^2)^{3 / 2}
$$

This is called the substitution rule. Where $x = g(u)$, we can write:

$$
\int f(x) dx = \int f(g(u)) g'(u) du
$$

Observe that $g'(u) = \frac{dx}{du}$.

Reference: Intuitive proof of multivariable changing of variables formula (Math Stack Exchange)[^mse267267].

Consider integrating some function $f(x, y)$ over some region $R$. Intuitively, we chop up $R$ into many small boxes of area $dx \cdot dy$, evaluate the function at a point within the box and multiply it by the area of the box. This is a standard Riemann sum.

$$
\sum_{b \in \text{Boxes}} f(x, y) \ \text{Area}(b)
$$

In doing a change of variables, we set $x = x(u, v), y = y(u, v)$. Let this transformation be called $G$. We chop the $uv$-plane into boxes and then consider how those boxes change under $G$.

Consider a single box defined as $(u, v) + (du, dv)$. This has corners $(u, v)$, $(u + du, v)$ and $(u, v + dv)$. Consider mapping each corner with $G$. $G(u, v) = (x, y)$. Crucially, the vectors $du, dv$ when transformed by $G$ are:

$$
\begin{aligned}
G : du &\to du \left ( \frac{\partial x}{\partial u}, \frac{\partial y}{\partial u}   \right ) \\
G : dv &\to dv \left ( \frac{\partial x}{\partial v}, \frac{\partial y}{\partial v}   \right ) \\
G(u + du, v) &\approx (x, y) + du \left ( \frac{\partial x}{\partial u}, \frac{\partial y}{\partial u}   \right ) \\
G(u, v + dv) &\approx (x, y) + dv \left ( \frac{\partial x}{\partial v}, \frac{\partial y}{\partial v}   \right )
\end{aligned}
$$

Subtracting $(x, y)$, the two edges of the transformed box are then $\left (du \left ( \frac{\partial x}{\partial u}, \frac{\partial y}{\partial u}   \right ), dv \left ( \frac{\partial x}{\partial v}, \frac{\partial y}{\partial v}   \right ) \right )$. To clarify, here $du, dv$ are just widths. Lining up these column vectors and taking its determinant, we get:

$$
\left | \frac{\partial x}{\partial u} \frac{\partial y}{\partial v} - \frac{\partial y}{\partial u} \frac{\partial x}{\partial v} \right | \ du \ dv
$$

More generally, if $T: (u_1, \dots, u_n) \mapsto (x_1(u_1, \dots, u_n), \dots, x_n(u_1, \dots, u_n))$, then define the **Jacobian** as the matrix of partial derivatives where $J_{ij} = \frac{\partial x_j}{\partial u_i}$. Then, $| \det J |$ is the volume *scaling factor*. $| \det J | du_1 \dots du_n$ gives the new box's area. So generally,

$$
\int_R f(x) \ dx_1 \ dx_2 \dots dx_n = \int_S f(T(u)) \left | \det \frac{\partial (x_1, \dots, x_n)}{\partial (u_1, \dots, u_n)} \right | \ du_1 \ du_2 \dots du_n
$$

![](../../images/change_of_vars.png)

### Flows

Reference: Flow-based Deep Generative Models by Lilian Weng (Lil'Log)[^weng2018flow].

**Normalizing Flows** are built off of the change of variables theorem. The big idea is to successively change a basic probability distributions by invertible transformations into a more complex one.

Consider a random variable $z \sim \pi(z)$. We construct a new random variable using a one-to-one function $f$ where $x = f(z)$. $f$ is invertible so $z = f^{-1}(x)$. How do we infer the probability density function $p(x)$?

Since $f$ is one-to-one, the probability is preserved. However, probability *density* is about probability per unit volume and the volume does change under $f$. So generally,

$$
p(x) = \pi(z) \left | \det \frac{dz}{dx} \right | = \pi(f^{-1}(x)) \left | \det \frac{df^{-1}}{dx}  \right |
$$

Normalizing Flows transform a simple distribution into a complex one by applying invertible transformation functions.

!!! quote "Important: Analogy"
    Consider sand on a sticky rubber sheet. Stretchingt the sheet moves every grain of sand alongside its patch so each patch keeps the same amount of sand. But a patch which is stretched to twice its area has half the sand per unit area.

![](../../images/nf.png)

Generally:

$$
\begin{aligned}
z_{i - 1} &\sim p_{i - 1}(z_{i - 1}) \\
z_i &= f_i(z_{i - 1}) \\
p_i(z_i) &= p_{i - 1}(f_i^{-1}(z_i)) \left | \det \frac{d f_i^{-1}}{dz_i} \right |
\end{aligned}
$$

Let's convert this to be in terms of $z_i$.

$$
\begin{aligned}
p_i(z_i) &= p_{i - 1}(f_i^{-1}(z_i)) \left | \det \frac{d f_i^{-1}}{dz_i} \right | \\
&= p_{i - 1}(z_{i - 1}) \left | \det \left (\frac{d f_i}{dz_i} \right )^{-1} \right | \\
&= p_{i - 1}(z_{i - 1}) \left | \det \frac{d f_i}{dz_i} \right |^{-1} \\
\log p_i(z_i) &= \log p_{i - 1}(z_{i - 1}) - \log \left | \det \frac{d f_i}{dz_i} \right |
\end{aligned}
$$

The manipulation of inverse signs in the derivative and Jacobian respectively use the *inverse function theorem* which states (under regularity conditions):

$$
(f^{-1})' f(a) = f'(a)^{-1}
$$

and the determinant inverse,

$$
\det (M^{-1}) = (\det M)^{-1}
$$

Let's unroll the recurrence:

$$
\begin{aligned}
\log p(x) = \log \pi_K(z_K) &= \log \pi_{K - 1}(z_{K - 1}) - \log \left | \det \frac{d f_K}{dz_{K - 1}} \right | \\
&= \log \pi_{K - 2}(z_{K - 2}) - \log \left | \det \frac{d f_{K - 1}}{dz_{K - 2}} \right |   - \log \left | \det \frac{d f_K}{dz_{K - 1}} \right | \\
&\vdots \\
&= \log \pi_0(z_0) - \sum_{i = 1}^K \log \left | \det \frac{d fi}{dz_{i - 1}} \right |
\end{aligned}
$$

Generally, $f_i$ has two properties - it's easily invertible and the Jacobian determinant is easy to compute. Thanks to NF, we have a tractable expression for the NLL so training is just MLE.

### RealNVP

Reference: Density Estimation using Real NVP by Dinh, Sohl-Dickstein & Bengio[^dinh2016].

The **RealNVP** is the classic example of how to actually construct a Flow-based model. In each function $f: x \to y$, an *affine coupling layer*, the input dimension is split into two.

- The first $d$ dimensions stay the same.

- The $d + 1$ to $D$ dimensions undergo "scale-and-shift":

$$
y_{1:d} = x_{1:d}
$$

$$
y_{d + 1:D} = x_{d + 1:D} \odot \exp(s(x_{1:d})) + t(x_{1:d})
$$

where $s, t$ are *scale* and *translation* functions mapping $\R^d \mapsto \R^{D - d}$. This is easily invertible:

$$
x_{d + 1:D} = (y_{d + 1:D} - t_{y_{1:d}}) \odot \exp(-s(y_{1:d}))
$$

Crucially, inverting $f$ doesn't require inverting $s$ or $t$ so they can be expressive as you want (i.e. a DNN).

The Jacobian is also easy to compute:

$$
J = \begin{bmatrix}
I & 0 \\
\frac{\partial y_{d + 1:D}}{\partial x_{1:d}} & \text{diag}(\exp(s(x_{1:d})))
\end{bmatrix}
$$

The determinant is just:

$$
\det J = \prod_{j = 1}^{D - d} \exp(s(x_{1:d}))_j = \exp \left (\sum_{j = 1}^{D - d} s(x_{1:d})_j \right )
$$

We need to leave the first half of the dimensions (channels) unchanged in order to a) have a tractable inverse and b) making the determinant cheap. RealNVP alternates which dimensions each layer attends to so eventually, all layers are transformed.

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

### Sliced Score Matching

Instead of minimizing Fisher divergence, **Sliced Score Matching** minimizes the sliced Fisher divergence.

!!! info "Definition: Sliced Score Matching"
    Randomly sample a projection $v$. Take the inner-product between $v$ and the two scores and compare the scalars. This forms an objective called **Sliced Fisher Divergence**:

    $$
    D_{SF}(p_{\text{data}}(x) \mid \mid p_{\theta}(x)) =
    \E_{p_{\text{data}}} \E_{p(v)} \left [
        \frac{1}{2} v^T(\nabla_x \log p_{\text{data}}(x) - \nabla_x \log p_{\theta}(x))
    \right ]
    $$

    $$
    =  \E_{p_{\text{data}}} \E_{p(v)} \left [
        \frac{1}{2} \left (v^T \nabla_x \log p_{\text{data}}(x) - v^T \nabla_x \log p_{\theta}(x) \right )
    \right ]
    $$

    Again, we don't have access to the gradients of the data distribution. So the implicit form is:

    $$
    = \E_{p_{\text{data}}} \E_{p(v)} \left [
        \frac{1}{2} \sum_{i = 1}^d \left ( \frac{\partial E_{\theta}(x)}{\partial x_i}  v_i \right )^2 + \sum_{i = 1}^d \sum_{j = 1}^d \frac{\partial^2 E_{\theta}(x)}{\partial x_i \partial x_j} v_i v_j
        \right ] + C
    $$

The second term involves second-derivatives of the $E_{\theta}(x)$ but that can be computed efficiently in $O(d)$. This is because:

$$
\sum_{i = 1}^d \sum_{j = 1}^d \frac{\partial^2 E_{\theta}(x)}{\partial x_i \partial x_j} v_i v_j = \sum_{i = 1}^d \frac{\partial}{\partial x_i} \left ( \sum_{j = 1}^d \frac{\partial E_{\theta}(x)}{\partial x_j} v_j \right) v_i
$$

The term in the parantheses does not depend on $i$ so we only need to compute it once with a $O(d)$ computation and another $O(d)$ computation for the outer sum. For many $p(v)$, the SSM objective can be evaluated in closed form. When $p(v) = \mathcal{N}(0, I)$, we have:

$$
\E_{p_{\text{data}}} \E_{p(v)} \left [
    \frac{1}{2} \sum_{i = 1}^d \left ( \frac{\partial E_{\theta}(x)}{\partial x_i}  v_i \right )^2 = \E_{p_{\text{data}}} \left [
        \frac{1}{2} \sum_{i = 1}^d \left ( \frac{\partial E_{\theta}(x)}{\partial x_i} \right )^2
        \right
    ]
\right ]
$$

Therefore,

$$
D_{SF}(p_{\text{data}}(x) \mid \mid p_{\theta}(x)) = \E_{p_{\text{data}}} \E_{v \sim \mathcal{N}(0, 1)} \left [
    \frac{1}{2} \sum_{i = 1}^d \left ( \frac{\partial E_{\theta}(x)}{\partial x_i} \right )^2 + \sum_{i = 1}^d \sum_{j = 1}^d \frac{\partial^2 E_{\theta}(x)}{\partial x_i \partial x_j} v_i v_j
    \right
]
$$

with a constant $C$ omitted. The left-term is the squared norm of the gradient of the energy w.r.t. $x$.

### VAE and EM

https://maurocamaraescudero.netlify.app/post/variational-auto-encoders-and-the-expectation-maximization-algorithm/


### More Diffusion Math




### Gaussian $q(x_{t - 1} \mid x_t, x_0)$



### Citations

[^song2021]: @misc{song2021trainenergybasedmodels,
      title={How to Train Your Energy-Based Models},
      author={Yang Song and Diederik P. Kingma},
      year={2021},
      eprint={2101.03288},
      archivePrefix={arXiv},
      url={https://arxiv.org/abs/2101.03288},
    }

[^hyvarinen2005]: @article{hyvarinen2005estimation,
      title={Estimation of Non-Normalized Statistical Models by Score Matching},
      author={Aapo Hyvärinen},
      journal={Journal of Machine Learning Research},
      volume={6},
      pages={695--709},
      year={2005},
      url={https://jmlr.org/papers/v6/hyvarinen05a.html},
    }

[^vincent2011]: @article{vincent2011connection,
      title={A Connection Between Score Matching and Denoising Autoencoders},
      author={Pascal Vincent},
      journal={Neural Computation},
      volume={23},
      number={7},
      pages={1661--1674},
      year={2011},
      doi={10.1162/NECO_a_00142},
    }

[^song2019]: @inproceedings{song2019generative,
      title={Generative Modeling by Estimating Gradients of the Data Distribution},
      author={Yang Song and Stefano Ermon},
      booktitle={Advances in Neural Information Processing Systems},
      volume={32},
      year={2019},
      eprint={1907.05600},
      archivePrefix={arXiv},
      url={https://arxiv.org/abs/1907.05600},
    }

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

[^stewart2003]: @book{stewart2003calculus,
      title={Calculus},
      author={James Stewart},
      edition={5th},
      publisher={Brooks/Cole},
      year={2003},
    }

[^mse267267]: @misc{mse267267,
      title={Intuitive proof of multivariable changing of variables formula (Jacobian) without using mapping and/or measure theory?},
      howpublished={Mathematics Stack Exchange},
      url={https://math.stackexchange.com/questions/267267},
    }

[^weng2018flow]: @article{weng2018flow,
      title={Flow-based Deep Generative Models},
      author={Lilian Weng},
      journal={lilianweng.github.io},
      year={2018},
      url={https://lilianweng.github.io/posts/2018-10-13-flow-models/},
    }

[^dinh2016]: @misc{dinh2016realnvp,
      title={Density estimation using Real NVP},
      author={Laurent Dinh and Jascha Sohl-Dickstein and Samy Bengio},
      year={2016},
      eprint={1605.08803},
      archivePrefix={arXiv},
      url={https://arxiv.org/abs/1605.08803},
    }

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
