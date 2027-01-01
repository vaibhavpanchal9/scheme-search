# Dev

For choosing the settings. Nothing is claimed from dev.

| Setting | BM25 | Meaning search | Average MRR@10 |
|---|---|---|---|
| passages_150 | 0.386 | 0.320 | 0.353 |
| passages_150_title | 0.365 | 0.318 | 0.342 |
| passages_300 | 0.371 | 0.362 | 0.367 |
| passages_300_title | 0.336 | 0.461 | 0.398 |

Chosen: `passages_300_title`, by this rule: the highest average MRR@10 of BM25 and meaning search on dev; on a tie the shorter passages, then no title.

## dev: passages of at most 150 words, without the title

30 questions, 282 documents, 1715 passages. In brackets: the 95% range.

| Method | Recall@1 | Recall@5 | Recall@10 | MRR@10 |
|---|---|---|---|---|
| Title-only search | 0.000 (0.000 to 0.000) | 0.033 (0.000 to 0.100) | 0.033 (0.000 to 0.100) | 0.008 (0.000 to 0.025) |
| BM25 | 0.300 (0.133 to 0.467) | 0.533 (0.366 to 0.700) | 0.633 (0.466 to 0.800) | 0.386 (0.240 to 0.539) |
| Meaning search | 0.233 (0.100 to 0.400) | 0.433 (0.266 to 0.600) | 0.600 (0.433 to 0.767) | 0.320 (0.185 to 0.469) |
| Hybrid search | 0.366 (0.200 to 0.534) | 0.533 (0.366 to 0.700) | 0.700 (0.533 to 0.867) | 0.441 (0.287 to 0.600) |

| Difference in MRR@10 | Value and range |
|---|---|
| Meaning search minus BM25 | -0.065 (-0.233 to 0.096) |
| Hybrid search minus BM25 | 0.054 (-0.057 to 0.164) |
| Hybrid search minus Meaning search | 0.120 (-0.006 to 0.251) |

### Only wikipedia documents: 21 questions

| Method | Recall@1 | Recall@5 | Recall@10 | MRR@10 |
|---|---|---|---|---|
| Title-only search | 0.000 (0.000 to 0.000) | 0.047 (0.000 to 0.143) | 0.047 (0.000 to 0.143) | 0.015 (0.000 to 0.048) |
| BM25 | 0.238 (0.095 to 0.429) | 0.428 (0.238 to 0.621) | 0.619 (0.380 to 0.810) | 0.343 (0.181 to 0.523) |
| Meaning search | 0.285 (0.095 to 0.477) | 0.476 (0.285 to 0.667) | 0.666 (0.476 to 0.858) | 0.387 (0.216 to 0.568) |
| Hybrid search | 0.333 (0.142 to 0.524) | 0.571 (0.380 to 0.762) | 0.714 (0.523 to 0.905) | 0.449 (0.268 to 0.629) |

### Only official documents: 9 questions

| Method | Recall@1 | Recall@5 | Recall@10 | MRR@10 |
|---|---|---|---|---|
| Title-only search | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.111 (0.000 to 0.334) | 0.015 (0.000 to 0.048) |
| BM25 | 0.555 (0.222 to 0.889) | 0.777 (0.444 to 1.000) | 0.888 (0.666 to 1.000) | 0.660 (0.388 to 0.902) |
| Meaning search | 0.333 (0.111 to 0.667) | 0.666 (0.333 to 0.889) | 0.777 (0.444 to 1.000) | 0.476 (0.217 to 0.741) |
| Hybrid search | 0.333 (0.000 to 0.667) | 0.777 (0.444 to 1.000) | 0.888 (0.666 to 1.000) | 0.527 (0.296 to 0.760) |

### Language: en: 20 questions

| Method | Recall@1 | Recall@5 | Recall@10 | MRR@10 |
|---|---|---|---|---|
| Title-only search | 0.000 (0.000 to 0.000) | 0.050 (0.000 to 0.150) | 0.050 (0.000 to 0.150) | 0.012 (0.000 to 0.038) |
| BM25 | 0.300 (0.100 to 0.500) | 0.500 (0.300 to 0.700) | 0.550 (0.350 to 0.750) | 0.361 (0.185 to 0.557) |
| Meaning search | 0.250 (0.100 to 0.450) | 0.500 (0.300 to 0.700) | 0.650 (0.450 to 0.850) | 0.342 (0.180 to 0.524) |
| Hybrid search | 0.350 (0.150 to 0.550) | 0.550 (0.350 to 0.750) | 0.650 (0.450 to 0.850) | 0.416 (0.233 to 0.614) |

### Language: hinglish: 10 questions

| Method | Recall@1 | Recall@5 | Recall@10 | MRR@10 |
|---|---|---|---|---|
| Title-only search | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) |
| BM25 | 0.300 (0.000 to 0.600) | 0.600 (0.300 to 0.900) | 0.800 (0.500 to 1.000) | 0.436 (0.200 to 0.684) |
| Meaning search | 0.200 (0.000 to 0.500) | 0.300 (0.000 to 0.600) | 0.500 (0.200 to 0.800) | 0.277 (0.055 to 0.528) |
| Hybrid search | 0.400 (0.100 to 0.700) | 0.500 (0.200 to 0.800) | 0.800 (0.500 to 1.000) | 0.490 (0.226 to 0.763) |

### Where the first right document comes from

| Method | Wikipedia | Official page | Not in the top 10 |
|---|---|---|---|
| Title-only search | 0.033 (0.000 to 0.100) | 0.000 (0.000 to 0.000) | 0.966 (0.900 to 1.000) |
| BM25 | 0.400 (0.233 to 0.567) | 0.233 (0.100 to 0.400) | 0.366 (0.200 to 0.534) |
| Meaning search | 0.400 (0.233 to 0.567) | 0.200 (0.066 to 0.367) | 0.400 (0.233 to 0.567) |
| Hybrid search | 0.433 (0.266 to 0.600) | 0.266 (0.133 to 0.434) | 0.300 (0.133 to 0.467) |

## dev: passages of at most 150 words, with the title

30 questions, 282 documents, 1715 passages. In brackets: the 95% range.

| Method | Recall@1 | Recall@5 | Recall@10 | MRR@10 |
|---|---|---|---|---|
| Title-only search | 0.000 (0.000 to 0.000) | 0.033 (0.000 to 0.100) | 0.033 (0.000 to 0.100) | 0.008 (0.000 to 0.025) |
| BM25 | 0.266 (0.100 to 0.434) | 0.533 (0.366 to 0.700) | 0.633 (0.466 to 0.800) | 0.365 (0.224 to 0.515) |
| Meaning search | 0.200 (0.066 to 0.367) | 0.466 (0.300 to 0.634) | 0.600 (0.433 to 0.767) | 0.318 (0.187 to 0.462) |
| Hybrid search | 0.300 (0.133 to 0.467) | 0.600 (0.433 to 0.767) | 0.700 (0.533 to 0.867) | 0.426 (0.284 to 0.575) |

| Difference in MRR@10 | Value and range |
|---|---|
| Meaning search minus BM25 | -0.047 (-0.215 to 0.124) |
| Hybrid search minus BM25 | 0.060 (-0.060 to 0.170) |
| Hybrid search minus Meaning search | 0.108 (-0.030 to 0.243) |

### Only wikipedia documents: 21 questions

| Method | Recall@1 | Recall@5 | Recall@10 | MRR@10 |
|---|---|---|---|---|
| Title-only search | 0.000 (0.000 to 0.000) | 0.047 (0.000 to 0.143) | 0.047 (0.000 to 0.143) | 0.015 (0.000 to 0.048) |
| BM25 | 0.238 (0.095 to 0.429) | 0.428 (0.238 to 0.621) | 0.619 (0.380 to 0.810) | 0.343 (0.181 to 0.523) |
| Meaning search | 0.285 (0.095 to 0.477) | 0.523 (0.333 to 0.715) | 0.714 (0.523 to 0.905) | 0.402 (0.235 to 0.582) |
| Hybrid search | 0.428 (0.238 to 0.620) | 0.571 (0.380 to 0.762) | 0.714 (0.523 to 0.905) | 0.496 (0.307 to 0.691) |

### Only official documents: 9 questions

| Method | Recall@1 | Recall@5 | Recall@10 | MRR@10 |
|---|---|---|---|---|
| Title-only search | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.111 (0.000 to 0.334) | 0.015 (0.000 to 0.048) |
| BM25 | 0.555 (0.222 to 0.889) | 0.777 (0.444 to 1.000) | 0.888 (0.666 to 1.000) | 0.659 (0.388 to 0.900) |
| Meaning search | 0.333 (0.000 to 0.667) | 0.666 (0.333 to 0.889) | 0.777 (0.444 to 1.000) | 0.451 (0.191 to 0.723) |
| Hybrid search | 0.333 (0.000 to 0.667) | 0.777 (0.444 to 1.000) | 0.888 (0.666 to 1.000) | 0.550 (0.324 to 0.778) |

### Language: en: 20 questions

| Method | Recall@1 | Recall@5 | Recall@10 | MRR@10 |
|---|---|---|---|---|
| Title-only search | 0.000 (0.000 to 0.000) | 0.050 (0.000 to 0.150) | 0.050 (0.000 to 0.150) | 0.012 (0.000 to 0.038) |
| BM25 | 0.300 (0.100 to 0.500) | 0.500 (0.300 to 0.700) | 0.550 (0.350 to 0.750) | 0.360 (0.183 to 0.555) |
| Meaning search | 0.300 (0.100 to 0.500) | 0.600 (0.400 to 0.800) | 0.650 (0.450 to 0.850) | 0.408 (0.235 to 0.596) |
| Hybrid search | 0.300 (0.100 to 0.500) | 0.550 (0.350 to 0.750) | 0.700 (0.500 to 0.900) | 0.412 (0.240 to 0.600) |

### Language: hinglish: 10 questions

| Method | Recall@1 | Recall@5 | Recall@10 | MRR@10 |
|---|---|---|---|---|
| Title-only search | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) |
| BM25 | 0.200 (0.000 to 0.500) | 0.600 (0.300 to 0.900) | 0.800 (0.500 to 1.000) | 0.376 (0.171 to 0.607) |
| Meaning search | 0.000 (0.000 to 0.000) | 0.200 (0.000 to 0.500) | 0.500 (0.200 to 0.800) | 0.136 (0.032 to 0.260) |
| Hybrid search | 0.300 (0.000 to 0.600) | 0.700 (0.400 to 1.000) | 0.700 (0.400 to 1.000) | 0.453 (0.216 to 0.700) |

### Where the first right document comes from

| Method | Wikipedia | Official page | Not in the top 10 |
|---|---|---|---|
| Title-only search | 0.033 (0.000 to 0.100) | 0.000 (0.000 to 0.000) | 0.966 (0.900 to 1.000) |
| BM25 | 0.400 (0.233 to 0.567) | 0.233 (0.100 to 0.400) | 0.366 (0.200 to 0.534) |
| Meaning search | 0.400 (0.233 to 0.567) | 0.200 (0.066 to 0.367) | 0.400 (0.233 to 0.567) |
| Hybrid search | 0.466 (0.300 to 0.634) | 0.233 (0.100 to 0.400) | 0.300 (0.133 to 0.467) |

## dev: passages of at most 300 words, without the title

30 questions, 282 documents, 894 passages. In brackets: the 95% range.

| Method | Recall@1 | Recall@5 | Recall@10 | MRR@10 |
|---|---|---|---|---|
| Title-only search | 0.000 (0.000 to 0.000) | 0.033 (0.000 to 0.100) | 0.033 (0.000 to 0.100) | 0.008 (0.000 to 0.025) |
| BM25 | 0.266 (0.100 to 0.434) | 0.500 (0.333 to 0.667) | 0.633 (0.466 to 0.800) | 0.371 (0.228 to 0.520) |
| Meaning search | 0.233 (0.100 to 0.400) | 0.533 (0.366 to 0.700) | 0.633 (0.466 to 0.800) | 0.362 (0.227 to 0.504) |
| Hybrid search | 0.333 (0.166 to 0.500) | 0.533 (0.366 to 0.700) | 0.733 (0.566 to 0.867) | 0.419 (0.269 to 0.575) |

| Difference in MRR@10 | Value and range |
|---|---|
| Meaning search minus BM25 | -0.009 (-0.158 to 0.134) |
| Hybrid search minus BM25 | 0.047 (-0.052 to 0.146) |
| Hybrid search minus Meaning search | 0.057 (-0.043 to 0.166) |

### Only wikipedia documents: 21 questions

| Method | Recall@1 | Recall@5 | Recall@10 | MRR@10 |
|---|---|---|---|---|
| Title-only search | 0.000 (0.000 to 0.000) | 0.047 (0.000 to 0.143) | 0.047 (0.000 to 0.143) | 0.015 (0.000 to 0.048) |
| BM25 | 0.285 (0.095 to 0.477) | 0.476 (0.238 to 0.715) | 0.523 (0.285 to 0.715) | 0.379 (0.204 to 0.571) |
| Meaning search | 0.285 (0.095 to 0.477) | 0.571 (0.380 to 0.762) | 0.619 (0.428 to 0.810) | 0.412 (0.242 to 0.593) |
| Hybrid search | 0.380 (0.190 to 0.572) | 0.571 (0.380 to 0.762) | 0.714 (0.523 to 0.905) | 0.446 (0.257 to 0.634) |

### Only official documents: 9 questions

| Method | Recall@1 | Recall@5 | Recall@10 | MRR@10 |
|---|---|---|---|---|
| Title-only search | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.111 (0.000 to 0.334) | 0.015 (0.000 to 0.048) |
| BM25 | 0.555 (0.222 to 0.889) | 0.888 (0.666 to 1.000) | 0.888 (0.666 to 1.000) | 0.675 (0.416 to 0.917) |
| Meaning search | 0.555 (0.222 to 0.889) | 0.666 (0.333 to 0.889) | 0.666 (0.333 to 0.889) | 0.611 (0.333 to 0.889) |
| Hybrid search | 0.444 (0.111 to 0.778) | 0.777 (0.444 to 1.000) | 0.888 (0.666 to 1.000) | 0.611 (0.370 to 0.852) |

### Language: en: 20 questions

| Method | Recall@1 | Recall@5 | Recall@10 | MRR@10 |
|---|---|---|---|---|
| Title-only search | 0.000 (0.000 to 0.000) | 0.050 (0.000 to 0.150) | 0.050 (0.000 to 0.150) | 0.012 (0.000 to 0.038) |
| BM25 | 0.250 (0.100 to 0.450) | 0.400 (0.200 to 0.600) | 0.600 (0.400 to 0.800) | 0.324 (0.157 to 0.511) |
| Meaning search | 0.200 (0.050 to 0.400) | 0.650 (0.450 to 0.850) | 0.700 (0.500 to 0.900) | 0.382 (0.232 to 0.542) |
| Hybrid search | 0.300 (0.100 to 0.500) | 0.500 (0.300 to 0.700) | 0.700 (0.500 to 0.900) | 0.397 (0.225 to 0.586) |

### Language: hinglish: 10 questions

| Method | Recall@1 | Recall@5 | Recall@10 | MRR@10 |
|---|---|---|---|---|
| Title-only search | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) |
| BM25 | 0.300 (0.000 to 0.600) | 0.700 (0.400 to 1.000) | 0.700 (0.400 to 1.000) | 0.466 (0.233 to 0.717) |
| Meaning search | 0.300 (0.000 to 0.600) | 0.300 (0.000 to 0.600) | 0.500 (0.200 to 0.800) | 0.322 (0.055 to 0.612) |
| Hybrid search | 0.400 (0.100 to 0.700) | 0.600 (0.300 to 0.900) | 0.800 (0.500 to 1.000) | 0.464 (0.194 to 0.740) |

### Where the first right document comes from

| Method | Wikipedia | Official page | Not in the top 10 |
|---|---|---|---|
| Title-only search | 0.033 (0.000 to 0.100) | 0.000 (0.000 to 0.000) | 0.966 (0.900 to 1.000) |
| BM25 | 0.366 (0.200 to 0.534) | 0.266 (0.133 to 0.434) | 0.366 (0.200 to 0.534) |
| Meaning search | 0.433 (0.266 to 0.600) | 0.200 (0.066 to 0.367) | 0.366 (0.200 to 0.534) |
| Hybrid search | 0.466 (0.300 to 0.634) | 0.266 (0.133 to 0.434) | 0.266 (0.133 to 0.434) |

## dev: passages of at most 300 words, with the title

30 questions, 282 documents, 894 passages. In brackets: the 95% range.

| Method | Recall@1 | Recall@5 | Recall@10 | MRR@10 |
|---|---|---|---|---|
| Title-only search | 0.000 (0.000 to 0.000) | 0.033 (0.000 to 0.100) | 0.033 (0.000 to 0.100) | 0.008 (0.000 to 0.025) |
| BM25 | 0.200 (0.066 to 0.367) | 0.500 (0.333 to 0.667) | 0.633 (0.466 to 0.800) | 0.336 (0.206 to 0.473) |
| Meaning search | 0.400 (0.233 to 0.567) | 0.600 (0.433 to 0.767) | 0.600 (0.433 to 0.767) | 0.461 (0.297 to 0.625) |
| Hybrid search | 0.333 (0.166 to 0.500) | 0.533 (0.366 to 0.700) | 0.633 (0.466 to 0.800) | 0.410 (0.256 to 0.570) |

| Difference in MRR@10 | Value and range |
|---|---|
| Meaning search minus BM25 | 0.124 (-0.027 to 0.289) |
| Hybrid search minus BM25 | 0.073 (-0.022 to 0.173) |
| Hybrid search minus Meaning search | -0.050 (-0.184 to 0.074) |

### Only wikipedia documents: 21 questions

| Method | Recall@1 | Recall@5 | Recall@10 | MRR@10 |
|---|---|---|---|---|
| Title-only search | 0.000 (0.000 to 0.000) | 0.047 (0.000 to 0.143) | 0.047 (0.000 to 0.143) | 0.015 (0.000 to 0.048) |
| BM25 | 0.238 (0.095 to 0.429) | 0.476 (0.238 to 0.715) | 0.571 (0.333 to 0.762) | 0.360 (0.192 to 0.545) |
| Meaning search | 0.476 (0.285 to 0.667) | 0.619 (0.428 to 0.810) | 0.619 (0.428 to 0.810) | 0.515 (0.317 to 0.715) |
| Hybrid search | 0.380 (0.190 to 0.572) | 0.571 (0.380 to 0.762) | 0.714 (0.523 to 0.905) | 0.463 (0.277 to 0.651) |

### Only official documents: 9 questions

| Method | Recall@1 | Recall@5 | Recall@10 | MRR@10 |
|---|---|---|---|---|
| Title-only search | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.111 (0.000 to 0.334) | 0.015 (0.000 to 0.048) |
| BM25 | 0.555 (0.222 to 0.889) | 0.888 (0.666 to 1.000) | 0.888 (0.666 to 1.000) | 0.675 (0.416 to 0.917) |
| Meaning search | 0.444 (0.111 to 0.778) | 0.666 (0.333 to 0.889) | 0.666 (0.333 to 0.889) | 0.537 (0.259 to 0.815) |
| Hybrid search | 0.444 (0.111 to 0.778) | 0.666 (0.333 to 0.889) | 0.888 (0.666 to 1.000) | 0.587 (0.328 to 0.834) |

### Language: en: 20 questions

| Method | Recall@1 | Recall@5 | Recall@10 | MRR@10 |
|---|---|---|---|---|
| Title-only search | 0.000 (0.000 to 0.000) | 0.050 (0.000 to 0.150) | 0.050 (0.000 to 0.150) | 0.012 (0.000 to 0.038) |
| BM25 | 0.250 (0.100 to 0.450) | 0.400 (0.200 to 0.600) | 0.600 (0.400 to 0.800) | 0.321 (0.153 to 0.508) |
| Meaning search | 0.450 (0.250 to 0.650) | 0.700 (0.500 to 0.900) | 0.700 (0.500 to 0.900) | 0.529 (0.333 to 0.730) |
| Hybrid search | 0.300 (0.100 to 0.500) | 0.550 (0.350 to 0.750) | 0.650 (0.450 to 0.850) | 0.397 (0.225 to 0.585) |

### Language: hinglish: 10 questions

| Method | Recall@1 | Recall@5 | Recall@10 | MRR@10 |
|---|---|---|---|---|
| Title-only search | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) |
| BM25 | 0.100 (0.000 to 0.300) | 0.700 (0.400 to 1.000) | 0.700 (0.400 to 1.000) | 0.366 (0.183 to 0.550) |
| Meaning search | 0.300 (0.000 to 0.600) | 0.400 (0.100 to 0.700) | 0.400 (0.100 to 0.700) | 0.325 (0.075 to 0.625) |
| Hybrid search | 0.400 (0.100 to 0.700) | 0.500 (0.200 to 0.800) | 0.600 (0.300 to 0.900) | 0.436 (0.153 to 0.720) |

### Where the first right document comes from

| Method | Wikipedia | Official page | Not in the top 10 |
|---|---|---|---|
| Title-only search | 0.033 (0.000 to 0.100) | 0.000 (0.000 to 0.000) | 0.966 (0.900 to 1.000) |
| BM25 | 0.366 (0.200 to 0.534) | 0.266 (0.133 to 0.434) | 0.366 (0.200 to 0.534) |
| Meaning search | 0.433 (0.266 to 0.600) | 0.166 (0.033 to 0.300) | 0.400 (0.233 to 0.567) |
| Hybrid search | 0.433 (0.266 to 0.600) | 0.200 (0.066 to 0.367) | 0.366 (0.200 to 0.534) |
