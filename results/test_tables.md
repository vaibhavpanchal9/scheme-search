# Test

## test: passages of at most 300 words, with the title

70 questions, 282 documents, 894 passages. In brackets: the 95% range.

| Method | Recall@1 | Recall@5 | Recall@10 | MRR@10 |
|---|---|---|---|---|
| Title-only search | 0.000 (0.000 to 0.000) | 0.057 (0.014 to 0.115) | 0.071 (0.014 to 0.143) | 0.021 (0.004 to 0.044) |
| BM25 | 0.400 (0.285 to 0.515) | 0.585 (0.471 to 0.700) | 0.614 (0.500 to 0.729) | 0.472 (0.367 to 0.579) |
| Meaning search | 0.442 (0.328 to 0.558) | 0.671 (0.557 to 0.772) | 0.800 (0.700 to 0.886) | 0.547 (0.445 to 0.646) |
| Hybrid search | 0.471 (0.357 to 0.586) | 0.685 (0.571 to 0.786) | 0.742 (0.642 to 0.843) | 0.553 (0.450 to 0.657) |

| Difference in MRR@10 | Value and range | Claim |
|---|---|---|
| Meaning search minus BM25 | 0.074 (-0.031 to 0.180) | Meaning search and BM25: this test cannot tell them apart. |
| Hybrid search minus BM25 | 0.081 (0.005 to 0.156) | Hybrid search is better than BM25. |
| Hybrid search minus Meaning search | 0.006 (-0.074 to 0.085) | Hybrid search and Meaning search: this test cannot tell them apart. |

### Only wikipedia documents: 56 questions

| Method | Recall@1 | Recall@5 | Recall@10 | MRR@10 |
|---|---|---|---|---|
| Title-only search | 0.000 (0.000 to 0.000) | 0.071 (0.017 to 0.143) | 0.107 (0.035 to 0.197) | 0.032 (0.007 to 0.063) |
| BM25 | 0.339 (0.214 to 0.465) | 0.625 (0.500 to 0.750) | 0.732 (0.607 to 0.840) | 0.455 (0.347 to 0.566) |
| Meaning search | 0.392 (0.267 to 0.518) | 0.678 (0.553 to 0.804) | 0.767 (0.660 to 0.875) | 0.504 (0.395 to 0.615) |
| Hybrid search | 0.428 (0.303 to 0.554) | 0.696 (0.571 to 0.822) | 0.714 (0.589 to 0.822) | 0.533 (0.419 to 0.646) |

### Only official documents: 14 questions

| Method | Recall@1 | Recall@5 | Recall@10 | MRR@10 |
|---|---|---|---|---|
| Title-only search | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) |
| BM25 | 0.642 (0.357 to 0.858) | 0.857 (0.642 to 1.000) | 1.000 (1.000 to 1.000) | 0.744 (0.552 to 0.917) |
| Meaning search | 0.857 (0.642 to 1.000) | 1.000 (1.000 to 1.000) | 1.000 (1.000 to 1.000) | 0.907 (0.771 to 1.000) |
| Hybrid search | 0.857 (0.642 to 1.000) | 1.000 (1.000 to 1.000) | 1.000 (1.000 to 1.000) | 0.907 (0.771 to 1.000) |

### Language: en: 47 questions

| Method | Recall@1 | Recall@5 | Recall@10 | MRR@10 |
|---|---|---|---|---|
| Title-only search | 0.000 (0.000 to 0.000) | 0.063 (0.000 to 0.149) | 0.063 (0.000 to 0.149) | 0.024 (0.000 to 0.057) |
| BM25 | 0.446 (0.297 to 0.596) | 0.680 (0.553 to 0.809) | 0.723 (0.595 to 0.852) | 0.537 (0.413 to 0.662) |
| Meaning search | 0.553 (0.404 to 0.703) | 0.787 (0.659 to 0.894) | 0.936 (0.851 to 1.000) | 0.659 (0.544 to 0.770) |
| Hybrid search | 0.531 (0.382 to 0.681) | 0.808 (0.680 to 0.915) | 0.872 (0.765 to 0.958) | 0.641 (0.524 to 0.754) |

### Language: hinglish: 23 questions

| Method | Recall@1 | Recall@5 | Recall@10 | MRR@10 |
|---|---|---|---|---|
| Title-only search | 0.000 (0.000 to 0.000) | 0.043 (0.000 to 0.131) | 0.086 (0.000 to 0.218) | 0.014 (0.000 to 0.037) |
| BM25 | 0.304 (0.130 to 0.479) | 0.391 (0.217 to 0.609) | 0.391 (0.217 to 0.609) | 0.340 (0.166 to 0.529) |
| Meaning search | 0.217 (0.043 to 0.392) | 0.434 (0.260 to 0.653) | 0.521 (0.304 to 0.740) | 0.317 (0.165 to 0.486) |
| Hybrid search | 0.347 (0.173 to 0.566) | 0.434 (0.217 to 0.653) | 0.478 (0.260 to 0.696) | 0.375 (0.190 to 0.572) |

### Where the first right document comes from

| Method | Wikipedia | Official page | Not in the top 10 |
|---|---|---|---|
| Title-only search | 0.071 (0.014 to 0.143) | 0.000 (0.000 to 0.000) | 0.928 (0.857 to 0.986) |
| BM25 | 0.442 (0.328 to 0.558) | 0.171 (0.085 to 0.258) | 0.385 (0.271 to 0.500) |
| Meaning search | 0.600 (0.485 to 0.715) | 0.200 (0.114 to 0.300) | 0.200 (0.114 to 0.300) |
| Hybrid search | 0.542 (0.428 to 0.658) | 0.200 (0.114 to 0.300) | 0.257 (0.157 to 0.358) |
