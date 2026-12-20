# Teacher-Student Methods

Teacher-student methods are similar to information maximization methods. The student learns to predict the teacher's representations across different image transformations. The teacher provides a stable target representation thus preventing collapse - it typically is not updated using gradient descent.

The relationship between the teacher and student is that the teachers' weights are slowly copied over to the student.

## BYOL

![](../../../images/byol.png)

**Bootstrap Your Own Latent (BYOL)** defines

- Student network: Encoder $f_{\theta}$, projector $g_{\phi}$ and *predictor* $q_{\varphi}$.
- Teacher network: Encoder $f_{\bar{\theta}}$, projector $g_{\bar{\phi}}$.

Given an image $x_i$, BYOL applies transformations $t_1, t_2 \sim \mathcal{T}$ to product views $x_i^{(1)}, x_i^{(2)}$. The student network computes representations, $y_i^{(j)} = f_{\theta}(x_i^{(j)})$, projections $z_i^{(j)} = g_{\phi}(y_i^{(j)})$ and predictions $\hat{z}_i^{(j)} = q_{\varphi}(z_i^{(j)})$. Here, $j$ indexes the view.

The views are also fed to the teacher network to obtain target projections $\bar{z}_i^{(j)} = g_{\bar{\phi}}(f_{\bar{\theta}}(x_i^{(j)}))$.

BYOL minimizes the squared error between (i) the prediction for the first view and the target projection for the 2nd view and (ii) the prediction for the second view and the target prediction for the first view.

$$
\mathcal{L}_{\theta, \phi, \varphi}^{\text{BYOL}} = \frac{1}{n} \sum_{i = 1}^n \left [ d_{\text{nse}}(\hat{z}_i^{(1)}, \bar{z}_i^{(2)}) + d_{\text{nse}}(\hat{z}_i^{(2)}, \bar{z}_i^{(1)})
\right ]
$$

Loss is minimized when cosine similarity between the vectors is $1$ - representations are learned that are similar for two different transformations.

Only the weights of the student are updated by the gradient of the loss function (LARS). Teacher weighrts are updated using an EMA of the student weights:

$$
\bar{\theta} \leftarrow \tau \bar{\theta} + (1 - \tau) \theta
$$

$$
\bar{\phi} \leftarrow \tau \bar{\phi} + (1 - \tau) \phi
$$

where $\tau \in [0, 1]$ controls the rate of update.

BYOL success relies on two components: (i) keeping the predictor $q_{\varphi}$ near-optimal by predicing stable target representations and (ii) updating w.r.t. the student network parameters and not the teacher networks - the loss and update do not jointly optimize $\theta, \phi, \bar{\theta}, \bar{\phi}$ which would cause collapse.

## DINO

**Self-DIstillation with No Labels (DINO)** uses the teachers to provide soft labels (applying softmax on the output). Again, a student and teacher network are defined
with encoder $f_{\theta}$ (typically a ViT) and projector $g_{\phi}$, an MLP. The teacher has the same architecture but with parameters $\hat{\theta}, \hat{\phi}$.

DINO uses a multiple-crop strategy - it creates a batch of $m$ views $X_i = [x_i^{(1)}, \dots, x_i^{(m)}]$. Each view is a random crop of $x_i$ with more transformations.
Some of these crops cover a small region but others are of high resolution. Call these local and global views and let $M_i$ index the set of global views.

For each view, compute representation $y_i^{(j)} = f_{\theta}(x_i^{(j)})$ and projections $z_i^{(j)} = g_{\phi}(y_i^{(j)})$. The teacher computes target projections $\bar{z}_i^{(j)} = g_{\bar{\phi}}(f_{\bar{\theta}}(x_i^{(j)}))$ for global views $j \in M_i$.


![](../../../images/dino.png)

The DINO paper discovers two forms of collapse - the computed probability distribution is uniform or one input dimension always dominates.

To prevent collapse, the target distribution of the teacher is sharpened by setting the temperature parameter $\tau$ to be small.

To prevent one-dimension from dominating, the teacher output is centered to make it more unifrom (adding a centering vector $c$ as a bias),

$$
c \leftarrow \beta c + (1 - \beta) \bar{z}
$$

where $\beta \in [0, 1]$ is a decay hyperparameter and

$$
\bar{z} = \frac{1}{n} \sum_{i = 1}^n \frac{1}{|M_i|} \sum_{j \in M_i} \bar{z}_i^{(j)}
$$

is "the mean of all projections of the teacher".

The big idea behind DINO is essentially to treat target projection like knowledge distillation. Projections are converted into probability distributions by
applying softmax over all components so the teacher acts like a "soft labeler" where

$$
\mathcal{L}_{\theta, \phi}^{\text{DINO}} = \frac{1}{n} \sum_{i = 1}^n \sum_{j \in M_i} \sum_{k \neq j} d_{\text{ce}}(\text{softmax}_{\tau}(\bar{z}_i^{(j)} - c), \text{softmax}_{\rho}(z_i^{(k)}))
$$

where $\tau, \rho > 0$ are temperature hyperparameters for the teacher / student. Then,

$$
\bar{\theta} \leftarrow \alpha \bar{\theta} + (1 - \alpha) \theta
$$

$$
\bar{\phi} \leftarrow \alpha \bar{\phi} + (1 - \alpha) \phi
$$

The teacher only ever sees "global crops" while the student sees both global and local crops. The final MLP layer is a projection to $K$ made-up categories (like soft clusters). For the student to do well, it must identify the whole image given only a local crop, promoting a "local-to-global" correspondence.


## Other Good Ideas

- SimSiam - using a simple Siamese encoder / projector and a single predictor, compute the loss from one view's prediction against another view's projection ( a similar loss to BYOL). To avoid collapse, avoid propagating gradients into the network for either "branch".

    $$
    \mathcal{L}_{\theta, \phi, \varphi}^{\text{SimSiam}} = - \frac{1}{n} \sum_{i = 1}^n \frac{1}{2} \left [ s_{\text{cos}}(\hat{z}_i^{(1)}, \text{sg}(z_i^{(2)})) + s_{\text{cos}}(\hat{z}_i^{(2)}, \text{sg}(z_i^{(1)})) \right ]
    $$

    where $\text{sg}(\cdot)$ means stop-gradient.

![](../../../images/sim_siam.png)

## References

- Uelwer, T., Robine, J., Wagner, S. S., Höftmann, M., Upschulte, E., Konietzny, S., Behrendt, M., & Harmeling, S. (2023). *A Survey on Self-Supervised Representation Learning*. arXiv:2308.11455. https://arxiv.org/abs/2308.11455 — primary source for notation and structure of this section.
- Grill, J.-B., Strub, F., Altché, F., et al. (2020). *Bootstrap Your Own Latent: A New Approach to Self-Supervised Learning* (BYOL). NeurIPS. arXiv:2006.07733. https://arxiv.org/abs/2006.07733
- Caron, M., Touvron, H., Misra, I., Jégou, H., Mairal, J., Bojanowski, P., & Joulin, A. (2021). *Emerging Properties in Self-Supervised Vision Transformers* (DINO). ICCV. arXiv:2104.14294. https://arxiv.org/abs/2104.14294
- Chen, X., & He, K. (2021). *Exploring Simple Siamese Representation Learning* (SimSiam). CVPR. arXiv:2011.10566. https://arxiv.org/abs/2011.10566
