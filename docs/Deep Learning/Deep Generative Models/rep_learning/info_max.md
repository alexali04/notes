# Information Maximization

[TOC]

## Representation Collapse

An (arguably) desirable property of representations is that invariance under a certain class of transformations of the input. For example:

- In digit classification, translating the digit in any given direction should not change my classification.

- In object classification, reflections around the $y$-axis typically does not change the object (a car is still a car if it is pointing left or right).

Generally, given some data $x$, suppose we apply $T_0, T_1$ to $x$ where $T_0, T_1$ are belong to some class of transformations $T$. It's possible that $T_0$ is the identity transformation. An encoder which learns representations invariant under $T$ should possess the property that:

$$
f_{\theta}(T_0(x)) \approx f_{\theta}(T_1(x))
$$

We can even directly train the encoder on a loss which encodes this property (i.e. punish the network for learning varying representations under $T$). In other words, we want to push the embeddings (read: representations) of these different views close to one another. Let's call this loss the *similarity loss*.

While this may seem intuitive, this naive approach exhibits the failure mode known as **representational collapse**.

The encoder can simply cheat by mapping both inputs to $0$ or some constant. This trivially solves the problem of being invariant under $T$ by *being invariant to the input*. We have a total loss of variance / information given by the data. There are also more subtle forms of collapse where most of the dimensions of the representation have collapsed although some are still being used.

Collapse is so pervasive that we can broadly organize the approaches to representation learning via how they deal with representational collapse.

- **Pretext methods** have a stable target - AutoEncoders, RotNet, Jigsaw are all trying to predict the original data given some corrupted version of it. The loss is just reconstruction loss so naturally the encoder cannot achieve low loss when discarding variance in the data.

- **Information Maximization** methods seek to regularize the similarity loss by maximizing the information content of the learned embeddings.

- **Teacher-Student Methods** do something I haven't figured out yet.

- **Contrastive Representation Learning** push representations of positive and negative examples away from one another, requiring that the representations at least be able to recognize whether data points belong to a positive or negative class.

Often times, fairly minute training details are actually key to prevent collapse. In this section, we consider information maximization methods.

## Barlow Twins

The Barlow Twins approach takes a batch of images $X$ and applies two transformations $t_1(X), t_2(X)$ where $t_i \sim \mathcal{T}$. Then, an encoder $f_{\theta}$ computes representations $Y_1 = f_{\theta}(t_1(X)), Y_2 = f_{\theta}(t_2(X))$. The encoder is called *Siamese* since the two representations share the same encoder.

Then, a Siamese projector $g_{\phi}$ computes projections $Z_1 = g_{\phi}(Y_1)$ and $Z_2 = g_{\phi}(Y_2)$. Here, $Z_1 = [z_1^{(1)}, \dots, z_n^{(1)}]$ and $Z_2 = [z_1^{(2)}, \dots, z_n^{(2)}]$. The elements of $Z$ are the data points in the batch, *not* the dimensions.

We compute the mean and standard deviation over the batch of projections for $Z_j$ as:

$$
\mu^{(j)} = \frac{1}{n} \sum_{i = 1}^n z_i^{(j)}
$$

$$
\sigma^{(j)} = \sqrt{\frac{1}{n - 1} \sum_{i = 1}^n (z_i^{(j)} - \mu^{(j)})^2}
$$

Then, we compute the cross-correlation matrix:

$$
C = \frac{1}{n} \sum_{i = 1}^n \left ( \frac{z_i^{(1)} - \mu^{(1)}}{\sigma^{(1)}} \right ) \left (  \frac{z_i^{(2)} - \mu^{(2)}}{\sigma^{(2)}}\right )^T
$$

The loss function is then defined as:

$$
\mathcal{L}_{\theta, \phi}^{\text{BT}} = \sum_{k = 1}^d (1 - C_{kk})^2 + \lambda \sum_{k = 1}^d \sum_{k' \neq k} C_{kk'}^2
$$

where $d$ is the number of dimensions of the projections and $\lambda > 0$ is a hyperparameter.

Generally (assuming normalization),

$$
C_{k k'} = \frac{\text{Cov}(z^{(1)}_k, z_{k'}^{(2)})}{\sigma^{(1)}_k \sigma^{(2)}_{k'}}
$$


The first term is minimized when $C_{kk} = 1$. Fix some point $x$ and two representations of different views of $x$, $z^{(1)}, z^{(2)}$. For a specific dimension $k$, the two representations should be perfectly correlated (after normalization). This is true over the batch.

The second term is minimized when $C_{kk'} = 0$. Again, consider two representations of two different views of $x$. This term encourages that dimension $k$ of view $1$ is uncorrelated with dimension $k'$ of view $2$.

The first term promotes dimension-wise invariance to the different views while the second term prevents collapse.

One potential weakness of Barlow Twins is that the diagonal term is doing double-duty - it's trying to promote invariance but its also trying to keep each dimension non-zero. The off-diagonal term can go to $0$ when a representation collapses thus providing a trivial solution (since correlation between $0$'s is also $0$ after adding $\epsilon$ to the denominator). However, this would mean the diagonal term is $1$.

## VICReg

VICReg more explicitly defines its regularization objectives - specifically it wants invariance, variance, and covariance and optimize each independently.

VICReg operates in the same setting: take a batch of images $X$ and apply two transformations $t_1(X), t_2(X)$ where $t_i \sim \mathcal{T}$. Then, an encoder $f_{\theta}$ computes representations $Y_1 = f_{\theta}(t_1(X)), Y_2 = f_{\theta}(t_2(X))$. The encoder is called *Siamese* since the two representations share the same encoder.

Then, a Siamese projector $g_{\phi}$ computes projections $Z_1 = g_{\phi}(Y_1)$ and $Z_2 = g_{\phi}(Y_2)$. $Z_1 = [z_1^{(1)}, \dots, z_n^{(1)}]$ and $Z_2 = [z_1^{(2)}, \dots, z_n^{(2)}]$.

Then, the covariance matrix of the projections **for a specific view** is computed as:

$$
C^{(j)} = \frac{1}{n - 1} \sum_{i = 1}^n (z_i^{(j)} - \mu^{j}) (z_{i}^{(j)} - \mu^{(j)})^T
$$

where $\mu^{(j)} = \frac{1}{n} \sum_{i = 1}^n z_i^{(j)}$. The **variance** or V-term aims to keep the standard-deviation of each element of the embedding over the batch above some margin $b$ (preventing collapse within the batch),

$$
\ell_V(Z^{(j)}) = \frac{1}{d} \sum_{k = 1}^d \max(0, b - \sqrt{C^{(j)}_{kk} + \epsilon})
$$

VICReg doesn't apply a normalization so it uses the margin loss to restrict the optimization.

The **covariance** term decorrelates elements of embedding vectors for a given view to reduce redundancy / prevent collapse by minimizing the squared off-diagonal elements:

$$
\ell_C(Z^{(j)}) = \frac{1}{d} \sum_{k = 1}^d \sum_{k' \neq k} (C^{(j)}_{kk'})^2
$$

This is again similar to Barlow Twins but it minimizes covariance across dimensions within a single view vs Barlow Twins minimizes covariance across dimensions between views.

Finally, the **invariance** term maximizes agreement between two projections of the same image (minimize squared-error):

$$
\ell_I(Z^{(1)}, Z^{(2)}) = \frac{1}{n} \sum_{i = 1}^n d_{\text{se}}(z_i^{(1)}, z_i^{(2)})
$$

Then, we can define the overall loss as:

$$
\mathcal{L}_{\theta, \phi}^{\text{VICReg}}(X) = \lambda_V [\ell_V(Z^{(1)}) + \ell_V(Z^{(2)})] + \lambda_C[\ell_C(Z^{(1)}) + \ell_C(Z^{(2)})] + \lambda_I \ell_I(Z^{(1)}, Z^{(2)})
$$

!!! quote "Important: Why Projector?"
    Guillotine regularization.

Some issues:

- Correlations and covariances are only measures of linear relationships, different dimensions can depend on one another in more complex ways.

- This loss requires many more hyperparameters ($\lambda_V, \lambda_C, \lambda_I, b, \epsilon)$.

- It is believed that the projector needs to be extremely wide.

- Promoting invariance can sometimes hurt performance on downstream tasks.


## WMSE

Given a batch of images $X$, random transformations are applied to obtain $m$ views $X^{(j)}, j = 1 \dots m$. A Siamese encoder $f_{\theta}$ maps the views onto representations $Y^{(j)} = f_{\theta}X(^{(j)})$ which are fed into Siamese projector $g_{\phi}$ computing $Z^{(j)} = [z_1^{(j)}, \dots, z_n^{(j)}] = g_{\phi}(Y^{(j)})$. The projections are concatenated into a matrix $Z$.

Whitening a matrix $M$ means to apply some linear transformation $A$ such that $\text{Cov}(AM) = I$ - in other words, unit variance within a dimension and uncorrelated dimensions. Here,

$$
\tilde{Z} = [\tilde{z}_1^{(1)}, \dots, \tilde{z}_n^{(1)}, \dots, \tilde{z}_1^{(m)}, \dots \tilde{z}_n^{(m)}] = W_Z(Z - \frac{1}{nm} \sum_{i = 1}^n \sum_{j = 1}^m z_i^{(j)} 1_{nm}^T)
$$

where $1_{nm}^T$ is a all-ones vector with $nm$ entries and $W_Z$ is the *Cholesky* factor of the precision matrix (inverse covariance), $W_Z W_Z^T = P^{ZZ}$. Then, the loss minimizes the normalized squared error between pairs of the whitened projections:

$$
\mathcal{L}_{\phi, \theta}^{\text{WMSE}} = \frac{1}{n} \sum_{i = 1}^n \frac{2}{m(m - 1)} \sum_{j = 1}^m \sum_{k = j + 1}^m d_{\text{nse}}(\tilde{z}_i^{(j)}, \tilde{z}_i^{(k)})
$$

## References

- Uelwer, T., Robine, J., Wagner, S. S., Höftmann, M., Upschulte, E., Konietzny, S., Behrendt, M., & Harmeling, S. (2023). *A Survey on Self-Supervised Representation Learning*. arXiv:2308.11455. https://arxiv.org/abs/2308.11455 — primary source for notation and structure of this section.
- Zbontar, J., Jing, L., Misra, I., LeCun, Y., & Deny, S. (2021). *Barlow Twins: Self-Supervised Learning via Redundancy Reduction*. ICML. arXiv:2103.03230. https://arxiv.org/abs/2103.03230
- Bardes, A., Ponce, J., & LeCun, Y. (2022). *VICReg: Variance-Invariance-Covariance Regularization for Self-Supervised Learning*. ICLR. arXiv:2105.04906. https://arxiv.org/abs/2105.04906
- Ermolov, A., Siarohin, A., Sangineto, E., & Sebe, N. (2021). *Whitening for Self-Supervised Representation Learning* (W-MSE). ICML. arXiv:2007.06346. https://arxiv.org/abs/2007.06346
- Bordes, F., Balestriero, R., Garrido, Q., Bardes, A., & Vincent, P. (2023). *Guillotine Regularization: Why Removing Layers Is Needed to Improve Generalization in Self-Supervised Learning*. TMLR. arXiv:2206.13378. https://arxiv.org/abs/2206.13378
- Balestriero, R., et al. (2023). *A Cookbook of Self-Supervised Learning*. arXiv:2304.12210. https://arxiv.org/abs/2304.12210
