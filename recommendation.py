
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from database import Product


FACE_SHAPE_CATEGORIES = {
    "accessories",
    "eyewear",
    "glasses",
    "sunglasses",
    "earrings"
}


def matches_value(product_value, selected_value):

    values = [
        value.strip().lower()
        for value in (product_value or "all").replace(",", "|").split("|")
    ]

    selected = (selected_value or "all").strip().lower()

    return "all" in values or selected in values


def recommend_products(
    category,
    face_shape="unknown",
    preferences=None,
    audience="unisex",
    age_group="all",
    size="all",
    occasion="all",
    max_price=None
):

    preferences = preferences or []

    products = Product.query.filter_by(category=category).all()

    filtered_products = []

    for product in products:

        product_audience = (product.audience or "unisex").lower()

        if product_audience not in {audience.lower(), "unisex"}:
            continue

        if not matches_value(product.age_groups, age_group):
            continue

        if size != "all" and not matches_value(product.sizes, size):
            continue

        if occasion != "all" and not matches_value(product.occasion, occasion):
            continue

        if max_price is not None and (product.price or 0) > max_price:
            continue

        filtered_products.append(product)

    if not filtered_products:
        return []

    product_text = []

    for product in filtered_products:
        product_text.append(" ".join([
            product.name or "",
            product.description or "",
            product.tags or "",
            product.category or "",
            product.occasion or "",
            product.face_shapes or ""
        ]))

    preference_text = " ".join(preferences).strip()

    if preference_text:
        vectorizer = TfidfVectorizer(stop_words="english")

        try:
            matrix = vectorizer.fit_transform(
                product_text + [preference_text]
            )

            scores = cosine_similarity(
                matrix[-1],
                matrix[:-1]
            ).flatten()

        except ValueError:
            scores = [0.0] * len(filtered_products)
    else:
        scores = [0.0] * len(filtered_products)

    recommendations = []

    for product, score in zip(filtered_products, scores):

        final_score = float(score)

        if (
            face_shape != "unknown"
            and category.lower() in FACE_SHAPE_CATEGORIES
            and matches_value(product.face_shapes, face_shape)
        ):
            final_score += 0.25

        recommendations.append({
            **product.to_dict(),
            "match_score": round(final_score, 3)
        })

    recommendations.sort(
        key=lambda item: item["match_score"],
        reverse=True
    )

    return recommendations[:12]
