# Question

So far we've only been looking at $\Sigma$-Protocols with one round, where there is a large enough challenge space that the probability of randomly sampling a specific $e$ is negligible in the security parameter. While this works well for $\Sigma$-Protocols like Schnorrs, there are other classes of relations we wish to prove witnesses of where this pattern isn't so convenient.

In this challenge we are going to look at an example of a $\Sigma$-Protocol which uses a one bit challenge, giving the Prover a 50% chance of "guessing" the challenge correctly. While this gives a Soundness error of $1/2$, we can then repeat the protocol $t$ number of times, to bootstrap this soundness error to $2^{-t}$ until it is negligible in the security parameter.

These types of protocols are generally based around making the prover commit to some information, then being asked to do one of two actions based on what he committed to, where a prover who can answer both challenges must know the witness. While the previous $\Sigma$-Protocols we looked at were only easily realisable for problems with certain types of structure, this new technique lets us start doing zero knowledge for a huge range of types of relations. 

The $\Sigma$-Protocol we are going to look at now is a $\Sigma$-Protocol for proving that a given graph includes a Hamiltonian cycle. A Hamiltonian cycle is a path through a graph which visits each node exactly once, ending at the same node which it started at. 

The reason this specific protocol is interesting is because the problem of finding if a graph has a Hamiltonian cycle is part of a class of decision problems called NP-Complete. To handwave some complexity theory, this implies that any problem in NP can be embedded into an instance of the Hamiltonian cycle problem.
This is a very important result, because it means that if we have a $\Sigma$-Protocol for proving knowledge of a Hamiltonian cycle in a graph, we by extension have a $\Sigma$-Protocol for ANY relation in NP! 

The protocol runs as follows, for Prover P and Verifier V, with public input graph $G$ with $N$ nodes, and private input $w$ being a Hamiltonian cycle in $G$.

 P encodes $G$ as a $N \times N$ matrix, where $1$ at index $(i,j)$ signifies that $G$ has an edge going from node $i$ to node $j$, while $0$ signifies no such edge. P commits to each entry in $G$ using an information theoretically hiding commitment, we call this $G'$ P samples a random permutation $\texttt{perm}$ and applies this permutation to each row and column of the$G'$ P sends $a = G'$ to V V samples a challenge random bit $e'$, and sends it to P If $e = 1$:   P computes the cycle in $G'$, denoted $\texttt{cycle}'$ by applying $\texttt{perm}$ to the cycle $w$ P sets $\texttt{openings}$ to the randomness needed to open only the commitments on this cycle P sets $z = (\texttt{cycle}', \texttt{openings})$   If $e = 0$:  P sets $\texttt{openings}$ to the randomness needed to open every entry in $G'$ P sets $z = (\texttt{perm}, \texttt{openings})$   P sends $z$ to V If $e = 1$:  V checks that $\texttt{cycle}'$ is a Hamiltonian path in $G'$ V uses $\texttt{openings}$ to verify that all edges in the cycle are commitments to $1$ If both satisfy, V returns \top, otherwise \bot  If $e = 0$:  V applies $\texttt{perm}$ to $G$ to get $G''$ V uses $\texttt{openings}$ to open every entry in $G'$  If $G' = G''$, V returns \top, otherwise \bot  

Here is an (informal) argument for why this is a $\Sigma$-Protocol. For a more formal treatment, see Lecture notes by Damgård.

 3 move form: The protocol has the $(a,e,z)$ form, where $e$ is a random (1) bit string Correctness: By inspection of the protocol, if P knows $w$ and follows the protocol, an honest V should always accept Special Soundness: Given accepting transcripts $(a,0,z),(a,1,z')$: Note $z'$ gives us $w$ which is a Hamiltonian cycle in $G'$, and $z$ gives us the permutation $G -> G'$. We can simply invert the permutation to get a $w'$ which is a Hamiltonian cycle in $G$  SHVZK: Basic simulator idea is: given $(G,[e_{0}, e_{1}....e_{t}])$ for $i$ in range($t$)  Sample random bit $e'$ if $e' = 0$: commit to a random permutation of G and set this as $a$ if $e' = 1$: commit to a random graph $G_2$ which you know a Hamiltonian cycle in as $a$ if $e = e'$, generate a satisfying $z$ (either open to $G$, or open only the cycle you know in $G_2$), $(a,e,z)$ is a satisfying transcript Otherwise if $e \neq e'$, rewind to step 1  

This challenge is about a Fiat-Shamir'd implementation of this protocol. To get the flag you need to convince the server that you know a Hamiltonian cycle in graph $G$, despite $G$ NOT having such a cycle. (Thereby breaking special soundness, and therefore soundness.)

 Hint: Look at how the fiat shamir is implemented, something seems fishy...

 As this protocol is somewhat complicated, we have included the script `example.py`, which uses the `pwntools process()` function to locally run the challenge.

This script will run the Prover side protocol honestly, to give you a starting point. And it will successfully solve the challenge when $G$ is set to a graph which has a Hamiltonian, which the prover knows!

Such a graph has been included in the challenge file, but will only be used by the verifier if the "LocalTest" boolean is set to True, so to locally test out the protocol you can set this to True, and run example.py to get the local flag! 

This challenge is hosted on the CTF archive. Find the corresponding challenge in that category, solve it, then enter the flag here.

Challenge contributed by killerdog
