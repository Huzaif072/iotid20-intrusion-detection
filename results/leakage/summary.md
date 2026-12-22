| Exp | Setting | Features | Train | Test | Accuracy | Macro F1 | Normal recall | Anomaly recall | FPR |
|---|---|---:|---:|---:|---|---|---|---|---|
| A | All rows, identifiers kept, random split | 83 | 500,626 | 125,157 | 0.9987 ± 0.0001 | 0.9945 ± 0.0005 | 0.9798 ± 0.0020 | 1.0000 ± 0.0000 | 0.0202 ± 0.0020 |
| A_noid | All rows, identifiers removed, random split | 79 | 500,626 | 125,157 | 0.9977 ± 0.0002 | 0.9900 ± 0.0008 | 0.9640 ± 0.0033 | 1.0000 ± 0.0000 | 0.0360 ± 0.0033 |
| B | Deduplicated, identifiers kept, random split | 83 | 329,364 | 82,341 | 0.9981 ± 0.0002 | 0.9945 ± 0.0005 | 0.9804 ± 0.0019 | 1.0000 ± 0.0000 | 0.0196 ± 0.0019 |
| C | Deduplicated, identifiers removed, random split | 79 | 329,364 | 82,341 | 0.9971 ± 0.0002 | 0.9913 ± 0.0005 | 0.9701 ± 0.0017 | 0.9999 ± 0.0000 | 0.0299 ± 0.0017 |
| C2 | Deduplicated in reduced space, identifiers removed, random split | 79 | 209,138 | 52,285 | 0.9950 ± 0.0003 | 0.9865 ± 0.0009 | 0.9548 ± 0.0035 | 0.9998 ± 0.0001 | 0.0452 ± 0.0035 |
| D1 | C2 data, group split by Flow_ID | 79 | 204,760 | 56,662 | 0.9229 ± 0.0074 | 0.9099 ± 0.0047 | 0.7871 ± 0.0046 | 0.9945 ± 0.0010 | 0.2129 ± 0.0046 |
| D2 | C2 data, group split by Src_IP | 79 | 192,142 | 69,281 | 0.9861 ± 0.0006 | 0.8565 ± 0.0049 | 0.6480 ± 0.0090 | 0.9957 ± 0.0007 | 0.3520 ± 0.0090 |

Skipped experiments:
- D3: train or test split lacks one of the two classes
