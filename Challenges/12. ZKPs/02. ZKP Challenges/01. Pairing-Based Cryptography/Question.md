# Question

Pairing-based cryptography refers to a branch of cryptography that focuses on constructions utilizing bilinear pairings or couplings. A pairing is a non-degenerate bilinear map (explained in Definition). 

Employing these tools allows for the development of cryptographic schemes that are not feasible with just a single group satisfying cryptographic properties, such as the Decisional Diffie-Hellman (DDH) assumption.

Recap:

The DDH assumption relates to the following problem:  Let values $p$, $q$, $r$ from $\mathbb{Z}$ Let values $G$, $P$, $Q$, $R$ from an (additive) abelian group, where $P = [p]G$, $Q = [q]G$, $R = [r]G$,  the pairing function allows us to verify $p \cdot q = r$ by checking if $\text{pairing}(P, Q) = R$.

Sometimes this definition is given with some multiplication group, and so $P = G^p$ would be written instead. However, for all practical pairing based protocols the underlying groups are elliptic curves and so in this section we use additive notation for the groups of which we pair elements.  

Definition

A pairing is a function $e: G_1 \times G_2 \to G_T$, which is bilinear, meaning it satisfies:

 For any integers $(a, b)$ and any group elements $(g, h)$ the equation $e([a]g, [b]h) = e(g, h)^{ab}$. The pairing must not be degenerate, meaning $e(g, h) = 0$ if and only if $g = 0$ or $h = 0$. Note: $0$ here means the identity element. For cryptographic usage, it's crucial that the pairing function $e$ can be computed in polynomial time. 

Categories of Pairings

Pairings are mainly categorized into two families: symmetric, when the two source groups are the same ($G_1 = G_2$), and asymmetric when they differ.

Cryptographers further distinguish between strong and weak asymmetric pairings. Strong asymmetric pairings are those where establishing a homomorphism between $G_1$ and $G_2$ is difficult, and weak if otherwise. This classification is summarized into three types:

 Type 1: Symmetric pairings, where $G_1 = G_2$. Type 2: Weak asymmetric pairings, when there exists a computable polynomial-time homomorphism $\phi: G_2 \to G_1$. Type 3: Strong asymmetric pairings, where no such homomorphism between $G_1$ and $G_2$ is known. 

Example of Applications in ZKP

The Boneh–Lynn–Shacham (BLS) digital signature is a cryptographic protocol enabling the verification of a signer's authenticity. This scheme employs bilinear pairing for the verification process, with signatures represented as elements of an elliptic curve group.

Key Generation

The process starts by choosing a random integer $x$ within the range $0 < x < r$ ($r$ the order of the generator point). This integer $x$ serves as the private key. The corresponding public key is published as $[x]g$, derived by multiplying a generator $g$ of the elliptic curve by $x$.

Signing

To sign a message $m$, the signer hashes the message bitstring $m$ to a hash $h = H(m)$. The signature $S$ is then generated as $S = [x]h$, effectively signing the hash with the private key $x$.

Verification

To verify a signature $S$ against a public key $[x]g$, one checks if the bilinear pairing of the signature and the generator $g$, $e(S, g)$, matches the pairing of the message hash and the public key, $e(H(m), [x]g)$. Successful verification indicates that the signature is authentic and was created using the corresponding private key.

This warmup challenge uses the Python module `py_ecc`, which utilizes an implementation of an optimized pairing algorithm.

$x$, $y$ are random, and the goal is to verify that $z = x \cdot y$.

Snippet for generating $[x]G$, $[y]G$, $[z]G$:

 from py_ecc.optimized_bn128 import G_1, G_2, multiply, pairing
 
 ...
 xG = multiply(G_1, x)
 yG = multiply(G_2, y)
 zG = pairing(yG, xG)
 ...
 

Each line in `output.txt` will represent a bit of the flag depending on whether the proof is correctly verified or not (1 if the proof is validated, 0 otherwise).

Challenge files:
  - generate.py
  - output.txt

Challenge contributed by Ectario
