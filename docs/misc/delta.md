# Gated Delta-Network

Gated Delta Network is a linear attention method.

## Linear Attention

Given $x: [L, d_{\text{model}}]$, a single head of softmax or quadratic attention computes:


$$Q, K, V = x W_{QKV}$$

$$\text{Attention}(Q, K, V) = \sigma(QK^T) V$$

where each of $Q, K, V$ are $[L, d_{\text{head}}]$. This is quadratic in context-length since $QK^T$ is $L \times L$. $\sigma$ is the softmax function (and a mask). Both $QK^T$ and $\sigma(\cdot) V$ cost roughly $L^2 \cdot d_{\text{head}}$ MACs.

Linear attention removes the softmax. Instead, we can compute:

$$(QK^T) V = Q (K^T V)$$

By re-associating, we never materialize the $L^2$ attention score matrix. $S := K^T V$ is $d_{\text{head}}^2 \cdot L$ as is the multiplication with $Q S$.

This also means that our KV-cache is constant size at $d_{\text{head}} \times d_{\text{head}}$.

## GDN Recurrence

For the purposes of masking, we take $S$ in its running-sum form. All matrix multiplies can be expressed as a sum of outer-products (between the LHS columns and RHS rows). So we can write:

$$ S_t = \sum_{s \leq t} k_s v_s^T $$

$$ o_t = S_t^T q_t $$

This also gives us a recurrent form for $S_t$.

$$
S_t = S_{t - 1} + k_t v_t^T
$$

We can "query" $S$ for the weighted sum of value tensors.

$$S_t^T q = \sum_{i = 1}^t v_i (k_i^T q)$$

## Soft Deletion and Delta-Rule

Generall, we have $\text{rank}(S) \leq \min(L, d_{\text{head}})$. Since the KV-cache is fixed, it has capacity issues. If we stuff S with too many outer-products, our retrievals become messy. Suppose $q = k_1$ (assume proper normalization). Then,

$$
S_t^T q = S_t^T k_1 = \sum_{i = 1}^t v_i (k_i^T k_1)
$$

If the keys are not orthogonal with each-other, we end up retrieving value vectors we did not intend (if $k_2^T k_1 \neq 0$).

The typical delta-rule is:

$$
w_{ji}^{(t)} = w_{ji}^{(t - 1)} + \alpha (t_j - y_j) x_i
$$

This is an error-correction rule. $t_j$ is the target and $y_j$ is the prediction and $x_i$ is the input activation value which produced the prediction. Delta-rule specifically

GDN computes:

$$
S_t = S_{t - 1} + \beta_t k_t (v_t - S_{t - 1}^T k_t)^T
$$

Here, the target is $v_t$ - we wish to cleanly retrieve the value vector. The predicted / noisy value vector is $S_{t - 1}^T k_t$ and the "input activation" is $k_t$.

If we expand the update-rule, we get:

$$
S_t = S_{t - 1} + \beta_t k_t v_t^T - \beta_t k_t (k_t^T S_{t - 1})
$$

$$
= S_{t - 1} + \beta_t k_t v_t^T - \beta_t k_t (S_{t - 1}^T k_t)^T
$$

This is doing a soft-deletion - we are trying to add $k_t v_t^T$ but need to remove the clutter first.

We can re-associate to get:

$$
S_t = (I - \beta k_t k_t^T) S_{t - 1} + \beta_t k_t v_t^T
$$

When $\beta = 1$ and $k_t$ is normalized, $k_t \in \text{Ker}(I - \beta k_t k_t^T)$ - this is called an orthogonal projector. But since $\beta$ is learned, this is a soft-deletion.

In practice there's a gate $\alpha$ before the term $(I - \dots)$.

# Chunkwise Prefill

The recurrence we've written down naturally lends itself towards decode but not towards prefill. Due to some clever linear algebra, we can come up with a chunkwise prefill algorithm. Let $C$ be our chunk-size (roughly) $64$. Let's also call $P_t = I - \beta k_t k_t^T$ the **erase matrix**.

## Parallelizing Vanilla Linear Attention

Let's briefly forget about the erase matrix. Suppose we have the update rule

$$
S_{t} = S_{t - 1} + k_t v_t^T
$$

and we want to convert this into a matrix-multiply form. The key is to recognize that matrix multiplies can be written as sums of outer-products (and vice versa). Specifically, the sum of the $i$'th LHS column $\otimes$ the $i$'th RHS row. Here, each $k_t$ is the $t$'th row of $K$ but we need the LHS's columns (and same transpose for the RHS). So we get:

$$
S_{C} = S_0 + K^T V
$$

Then,

$$
O_C = Q S_0 + (Q K^T \odot M) V
$$

Due to the presence of the attention mask, we do lose out on the linear scaling but we are only quadratic over the chunk. Compared to the naive recurrence we go from $\mathcal{O}(L)$ sequential steps to $\mathcal{O}(L / C)$ sequential steps.

## Return of the Eraser

What happens when we add back the erase matrix? Let's unroll the recurrence. Let's call $r_t = \beta_t k_t v_t^T$ ($r$ for re-write). So we have:

$$
S_{t + 1} = P_t S_t + r_t
$$

$$
S_{t + 2} = P_{t + 1} (S_{t + 1}) + r_{t + 1} = P_{t + 1} P_t S_t + P_{t + 1} r_t + r_{t + 1}
$$

$$
S_{t + 3} = P_{t + 2} S_{t + 2} + r_{t + 2} = P_{t + 2} P_{t + 1} P_t
S_t + P_{t + 2} P_{t + 1} r_t + P_{t + 2} r_{t + 1} + r_{t + 2}
$$

Let $P'_{a:b} = P_b P_{b - 1} \dots P_a$. Then, we can infer that

$$
S_C = P'_{1:C} S_0 + \sum_{t = 1}^C P'_{t + 1:C} r_t
$$

Since the product of erase matrices sits in front of $r_t$, we can't (immediately) write the sum as a matrix multiply as $P'$ is dependent on the sum index. Fortunately, we can write the GDN update rule in a way which avoids the presence of a specific erase matrix.

## Return of the Delta Rule

Consider:

$$
S_t = S_{t - 1} + \beta_t k_t (v_t - S_{t - 1}^T k_t)^T
$$

This is the original GDN update-rule written as the delta-rule.

Call

$$
u_t = \beta_t (v_t - S_{t - 1}^T k_t)
$$

Then, we recover the vanilla linear attention chunk-wise algorithm.

$$
S_C = S_0 + \sum_{t \leq C} k_t u_t^T
$$

So the problem of parallelizing the GDN update amounts to computing $u_t$ efficiently. Naturally, this isn't trivial since $u_t$ includes $S_{t - 1}$. $u_t$ is basically the "corrected values". However, we don't want to sequentially materialize and update $S_i$.

## Vectors Only

Let's examine $S_{t - 1}^T k_t$.

$$
S_C = S_0 + \sum_{i = 1}^C k_i u_i^T
$$

Then,

$$
S_{t - 1}^T k_t = S_0^T k_t + \sum_{i = 1}^{t - 1} u_i (k_i^T k_t)
$$

Let's substitute this back into $u_t$.

$$
u_t = \beta_t (v_t -
S_0^T k_t) - \beta_t \sum_{i = 1}^{t - 1} (k_i^T k_t) u_i
$$

We still have the problem of computing $u_i$ for $i = 1 \dots t - 1$ but at least we have removed the explicit presence of $S_i$. We only require $S_0$, the keys, and the past $u$ values.

## Secretly, Matrix Multiply

We want to compute the $u$ values all at once in a matrix multiply. As before, $u_t$ was written as a column, so we transpose. So we set:

$$
U = \hat{\beta} \odot \left ( V - K S_0 \right ) - \hat{\beta} \odot \left [ \sum_{i = 1}^r k_i^T k_r u_i \right ]
$$

Since $\hat{\beta}$ is just a vector of all the $\beta_t$'s we can re-write it as a diagonal matrix $B$. Call $A = \text{tril}(KK^T, -1)$. Then,

$$
U = B (V - K S_0) - B A U
$$

$$
(BA + I)U = B (V - K S_0)
$$
Call $T = (I + BA)^{-1} B$. Then,

$$
U = T (V - K S_0) = TV - TK S_0
$$

All components except for $S_0$ are local to the chunk. Once we have $U_C$ (the first chunk's $U$'s), we can compute:

$$S_C = S_0 + K^T U_C$$


Thus, the algorithm:

In parallel over chunks i:

- compute $V, K$
- compute $A = \text{tril}(KK^T, -1)$
- compute $T = (I + BA)^{-1} B$
- multiply $TV, TK$

Sequentially, given $S_{i - 1}$, compute:

- $U_i = TV - TK @ S_{i - 1}$
- $O_i = Q S_{i - 1} + (QK^T \odot M) U_i$
- $S_i = S_{i - 1} + K^T U_i$

## Recap

The trick was to avoid accumulating erasure matrices and instead compute everything in terms of the corrected values $U$. This lets us re-formulate GDN like vanilla linear attention which is very parallelizable.