================================================
             OFFLINE PIPELINE
================================================

              DOCUMENT SOURCES
                     |
                     v
               LOAD DOCUMENTS
                     |
                     v
              NORMALIZATION
            /       |        \
       Deduplication Format  Metadata
                     |
                     v
                 CHUNKING
                     |
                     v
              CHUNK ENRICHMENT
                     |
                     v
             EMBEDDING GENERATION
                     |
             -------------------
             |                 |
             v                 v
        VECTOR DATABASE     BM25 INDEX
             |                 |
             v                 v
         ANN INDEX          KEYWORD INDEX
             |                 |
             -------------------
                     |
                     v
              KNOWLEDGE BASE


================================================
              ONLINE PIPELINE
================================================

                 USER QUERY
                     |
                     v
              QUERY PROCESSING
                     |
                     v
               QUERY EMBEDDING
                     |
                     v
              HYBRID RETRIEVAL
                /         \
               v           v
             BM25        VECTOR
               \           /
                \         /
                     |
                     v
                RESULT FUSION
                     |
                     v
                 RERANKING
                     |
                     v
              TOP-K DOCUMENTS
                     |
                     v
           SOURCE CONFIDENCE SCORING
             /       |        \
         Freshness  Trust    Overlap
                     |
                     v
             EVIDENCE VALIDATION
                     |
              ----------------
              |              |
              v              v
          SUFFICIENT     INSUFFICIENT
              |              |
              v              v
       CONSTRAINED       HALLUCINATION
       GENERATION          FALLBACK
              |
              v
       CITATION GENERATION
              |
              v
       CITATION VALIDATION
              |
              v
         FINAL RESPONSE
              |
              v
             USER


================================================
           CROSS-CUTTING SYSTEMS
================================================

       CONTINUOUS EVALUATION
       CACHING + MEMORY
       OBSERVABILITY