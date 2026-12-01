# 2.4 - Normalizing Flows

[TOC]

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


## Appendix

### Citations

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