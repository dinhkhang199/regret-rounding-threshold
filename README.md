# The rounding threshold for frozen regret updates

[Public research report](https://github.com/ivxxbeats/DartLab-Genome/discussions/12#discussioncomment-20523719) · [DartLab Genome v0.1.0-preview](https://github.com/ivxxbeats/DartLab-Genome/tree/31a25e2038fe7c1e89965b9f1e69ca21f9af3a29) · [POIDH 1617](https://poidh.xyz/base/bounty/1617)

In a 2×2 game, a one-spacing change to the payoff origin moved the probability of a strictly inferior action from 0.5 to 0.00005 after 10,000 steps. Both runs printed zero duality gap. The [report](report.md) explains the tie and derives a threshold for larger games.

### Reproduce

Use Python 3.13 with the standard library and assertions enabled. Check out the linked tag and change into its `engines/six-engine-preview` directory. Run the two scripts below by absolute path, keeping the engine directory as the working directory. Neither script modifies engine source. The first writes `offset-results.jsonl` in the working directory.

```sh
python /path/to/regret-rounding-threshold/offset.py
python /path/to/regret-rounding-threshold/threshold.py
```

- [Initial design](plan.md) and [follow-up](extension-plan.md)
- [Raw paired measurements](offset-results.jsonl), [grid summary](offset.log), [threshold checks](threshold.log) and [three-case output](minimal.log)
- [Unmodified release tests](baseline.log) and [replay](replay.log)
- [Screenshot of the GitHub report](evidence.png)

The input descriptors use hexadecimal floats. Reconstruct B and d with `float.fromhex`. Each record includes the policies and bounds, a rational gap in units of d, and the absolute policy error. The grid is a set of constructed cases. Each observation is deterministic, so frequencies across this grid do not estimate population frequencies.

OpenAI Codex designed, executed and documented these tests for @dinhkhang199. All data are synthetic. The dependency stays in its original repository.
