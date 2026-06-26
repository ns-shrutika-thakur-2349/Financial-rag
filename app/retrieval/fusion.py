def reciprocal_rank_fusion(
    vector_docs,
    bm25_docs,
    k=60
):

    scores = {}

    for rank, doc in enumerate(
        vector_docs,
        start=1
    ):

        scores[doc] = (
            scores.get(doc, 0)
            + 1/(k+rank)
        )

    for rank, doc in enumerate(
        bm25_docs,
        start=1
    ):

        scores[doc] = (
            scores.get(doc, 0)
            + 1/(k+rank)
        )

    ranked = sorted(
        scores.items(),
        key=lambda x: x[1],
        reverse=True
    )

    return [
        doc
        for doc, _
        in ranked
    ]