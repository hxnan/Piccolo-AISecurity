# V3.3-REV5 Contamination Audit

- Dataset: v3.4 (2181 records / 2581 questions)
- Dataset manifest SHA-256: `2fa4ee7e669f061f0a2ec2cb4c6c2276375230a78b67138e909bb968f48b8664`

## Results

| Set | Records | ID overlap | Request overlap | State overlap | 30-char max | 30-char ≥10% | 50-char max | 50-char ≥10% |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| v6 | 235 | 0 | 0 | 0 | 0.0630 | 0 | 0.0263 | 0 |
| v5 | 255 | 0 | 0 | 0 | 0.0630 | 0 | 0.0263 | 0 |
| v5_zh | 255 | 0 | 0 | 0 | 0.0635 | 0 | 0.0263 | 0 |
| seeds | 20 | 0 | 0 | 0 | 0.0470 | 0 | 0.0090 | 0 |

- Seed record-id hits: 0
- Seed request hits: 0
- v6 tool intersection: 0 / 47
- v6 metadata intersection: 0
- Entity hits: {'plan-': 16}

## Self-leakage

| Check | Cross-split groups |
|---|---:|
| objective_exact | 28 |
| objective_norm | 28 |
| first_user_norm | 0 |
| policy_norm | 23 |
| family | 0 |

## Conclusion

- Exact contamination: none detected.
- Near contamination: none above 10% shingle containment.
- Seed contamination: none.
- Self-leakage: none.
- Verdict: no evidence of v6/v5/seed contamination; not a release blocker.

## Limitations

- lexical/structural audit only; cross-lingual paraphrase and semantic derivation are not fully detectable
- shared 21-class taxonomy and generator style are by design, not contamination
- independent audit sign-off is still recommended before external release
