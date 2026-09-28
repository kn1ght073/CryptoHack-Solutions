# Question

Now we're going to jump in and decrypt a message that's hidden in the high bits of a toy LWE system.

Parameters:

 vector space dimension $n$ ciphertext modulus $q$ plaintext modulus $p$ (can only encrypt messages $m < p$) scaling factor $\Delta = \text{round}(q / p)$ 

Key-gen:

 The secret key $S$ is a random element of the vector space $\mathbb{Z}_q^n$. 

Ciphertext format:

 Ciphertexts consist of a pair $A, b$, where $A$ is an element of the vector space $\mathbb{Z}_q^n$, and $b$ is an element of $\mathbb{Z}_q$. 

Encryption given message $m$:

 Sample $A$, a random element of the vector space $\mathbb{Z}_q^n$ Sample the error-term $e$, an integer in the range $[-\Delta / 2, \Delta / 2]$. (Note: often the error is sampled from a discrete Gaussian distribution, but uniform sampling is fine) Compute $b = \langle A,S \rangle + \Delta \cdot m + e$ Return the pair $(A, b)$ 

Decryption given ciphertext $(A, b)$:

 Compute $x = b - \langle A,S \rangle \mod q$ and then interpret $x$ as an integer (not modulo $q$) Compute $m = \text{round}(x / \Delta)$, where the division and rounding happens over the integers return m 

In this system, decryption works because after the mask $\langle A,S \rangle$ has been removed, the remaining equation for the noisy message $\Delta \cdot m + e$ holds over the integers, so there is no modular wraparound due to $q$. As such, removing the error term $e$ can be done by rounding integer-division. This requires the parameters to be chosen so that $\Delta \cdot m + e < q/2$ holds.

Challenge files:
  - lwe-high-bits.sage
  - output.txt

Challenge contributed by ireland
