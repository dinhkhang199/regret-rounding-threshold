# Offset invariance in a game with two strictly dominant choices

Written before generating test data. Target v0.1.0-preview at 31a25e2038fe7c1e89965b9f1e69ca21f9af3a29. No modifications. Windows / CPython 3.13. Standard library. All inputs synthetic and deterministic.

Question: If each cell is exactly representable, can the origin of utility change which policies are learned? Can an apparent zero gap hide a nontrivial loss relative to the payoff spread?

Family: A = [[B+d,B+2d],[B,B+d]] with d>0. For any opponent, action 0 improves either player's outcome by d. In exact arithmetic, the first iteration is uniform and the first cumulative regrets for both players are (+d/2,-d/2). All subsequent choices are pure action 0, since its regret increment is zero and the other's is -d. Reported mean best-action probabilities should be 1-1/(2T). The exact gap for the averaged policies is d/T.

Binary64 hypothesis: if B is odd on its local ulp grid and d is one ulp, each midpoint rounds to B+d. The engine may repeat the initial uniform policies indefinitely and print a zero gap. Even B should avoid this trap. Larger increments may rescue the trajectory before they rescue the rounded diagnostic. Subtracting the same B from all four payoffs before running the unchanged engine should restore the exact trajectory within ordinary roundoff. This is a paired numerical control, not a comparison of AI performance.

Grid fixed before execution: B = sign * 1.5 * 2^e + offset * u, u = 2^(e-52), e in {-20,0,10,20,29}, sign in {-1,+1}, offset in {8,9}, d/u in {1,2,3,4,16,256,4096,65536}, T in {1,2,10,100,10000}. Each pair also runs on the translated matrix with zero minimum. 800 raw, 800 translated. Exact rational check on all four input cells. Re-score returned policies with exact rationals after normalizing the two binary64 probabilities to sum to one. Compare the returned gap and independently scored gap in units d. A printed zero when the rescore is positive is a diagnostic discrepancy, not by itself evidence of a bad policy. Use a policy error threshold of 1e-12; no hypothesis testing or external data. No extrapolation to typical games.
