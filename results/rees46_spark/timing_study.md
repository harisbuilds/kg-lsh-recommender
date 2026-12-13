# Time and memory of every stage (LSH on Spark)

Split 0, paper target: 398,842 indexed shoppers, 3,000 query shoppers, signature 200, tokens 'paper', top 50 reranked to 10, Spark local[8].
python_peak_GB = peak of the Python process so far; spark_GB = Spark's Java process right after the stage.

| stage | runs_on | seconds | ms_per_shopper | python_peak_GB | spark_GB |
|---|---|---|---|---|---|
| load data (DuckDB) + KG catalog (Neo4j) | Python | 10.098 | nan | 1.557 | 0.070 |
| KG behaviour facts (popularity, COMPLEMENTS) | Python | 2.103 | nan | 1.557 | 0.024 |
| score matrix (shopper x product) | Python | 0.406 | nan | 1.557 | 0.024 |
| token sets of all indexed shoppers | Python | 0.073 | nan | 1.557 | 0.024 |
| MinHash, all shoppers | Spark | 18.893 | 0.045 | 1.557 | 0.448 |
| MinHash, query shoppers | Spark | 0.606 | 0.202 | 1.557 | 0.494 |
| LSH index build (bands of train shoppers) | Spark | 41.156 | 0.103 | 1.557 | 0.713 |
| neighbour search (all queries, one batch) | Spark | 13.347 | 4.449 | 1.557 | 0.701 |
| per query: LSH score from neighbours | Python | 0.565 | 0.188 | 1.557 | 0.081 |
| per query: KG score | Python | 1.142 | 0.381 | 1.557 | 0.081 |
| per query: combine + rank top 5 | Python | 0.812 | 0.271 | 1.557 | 0.081 |
