# Question

Now we're going to jump in and decrypt a message that's hidden in the low bits of a toy LWE system. The noise is stored in the high bits.

Parameters:

 vector space dimension $n$ ciphertext modulus $q$ plaintext modulus $p$ (can only encrypt messages $m < p$) must have $q$, $p$ be coprime 

Key-gen:

 The secret key $S$ is a random element of the vector space $\mathbb{Z}_q^n$. 

Ciphertext format:

 Ciphertexts consist of a pair $A, b$, where $A$ is an element of the vector space $\mathbb{Z}_q^n$, and $b$ is an element of $\mathbb{Z}_q$. 

Encryption given message $m$:

 Sample $A$, a random element of the vector space $\mathbb{Z}_q^n$ Sample the error-term $e$, an integer in the range $[-(q/p)/2, (q/p)/2]$. Note: often the error is sampled from a discrete Gaussian distribution, but uniform sampling is fine Compute $b = \langle A, S \rangle + m + p \cdot e$ Return the pair $(A, b)$ 

Decryption given ciphertext $(A, b)$:

 Compute $x = b - \langle A, S \rangle$ centered modulo $q$ and then interpret $x$ as an integer (not modulo $q$). Note: this centered modular reduction must produce a result between $(-q/2, q/2]$ as opposed to usual modular reduction producing a result between $[0, q-1]$ Compute $m = x \mod p$, where the division and rounding happens over the integers return m 

In this system, decryption works because after the mask $\langle A, S \rangle$ has been removed, the remaining equation for the noisy message $m + p \cdot e$ holds over the integers, so there is no modular wraparound due to $q$. As such, removing the error term $e$ can be done by reducing modulo $p$. This requires the parameters to be chosen so that $m + p \cdot e < q/2$ holds.

Challenge files:
  - lwe-low-bits.sage
  - output.txt

Challenge contributed by ireland
