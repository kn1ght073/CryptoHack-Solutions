# Question

In the CSIDH key exchange, a private key is a list of integers as long as the number of odd primes dividing $(p+1)$. This data represents an exponent vector $[e_0, e_1, e_2, ..., e_k]$ which dictates the path of Alice and Bob's secret isogenies.

Before implementing CSIDH let us begin by computing an isogeny with the secret vector $[2,3,4]$ from the starting curve

$E_0 : y^{2} = x^{3} + x \mod 419$

The flag for this challenge is the Montgomery coefficient A of the codomain.

Essentially what this challenge is asking you to do is compute an isogeny of degree $n = 3^{2} \cdot 5^{3} \cdot 7^{4}$. You will need this code again throughout this section, think about how to write this efficiently so you can generalise it to other vectors and other characteristics!
