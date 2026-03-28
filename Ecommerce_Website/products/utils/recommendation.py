import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from products.models import Product
from products.models import UserActivity

def get_product_dataframe():
    products = Product.objects.filter(available=True)

    data = []
    for p in products:
        data.append({
            'id': p.id,
            'name': p.name,
            'category': p.category.name if p.category else '',
            'description': p.description or '',
            'brand': p.brand or '',
            'tags': p.tags or ''
        })

    df = pd.DataFrame(data)

    # Combine all useful fields
    df['content'] = (
    (df['name'] + " ") * 2 +
    (df['category'] + " ") * 3 +
    df['brand'] + " " +
    df['tags']
)

    return df


def recommend(product_id, top_n=10):
    df = get_product_dataframe()

    if df.empty:
        return []

    # Convert text → vectors
    vectorizer = TfidfVectorizer(stop_words='english')
    vectors = vectorizer.fit_transform(df['content'])

    # Similarity
    similarity = cosine_similarity(vectors)

    # Get index of current product
    try:
        idx = df[df['id'] == product_id].index[0]
    except IndexError:
        return []

    # Get similarity scores
    scores = list(enumerate(similarity[idx]))

    # Sort (highest similarity first)
    scores = sorted(scores, key=lambda x: x[1], reverse=True)

    # Get top N similar products
    # product_ids = []
    # for i in scores[1:top_n+1]:
    #     product_ids.append(df.iloc[i[0]]['id'])

    # return product_ids
    product_ids = []

    current_product = df.iloc[idx]
    
    print("selected:",current_product['name'])

    for i in scores[1:]:
        similar_product = df.iloc[i[0]]
        
        # DEBUG print
        print(similar_product['name'], i[1])

    # ✅ FILTER (IMPORTANT)
        if similar_product['category'] == current_product['category']:
            product_ids.append(similar_product['id'])
            

        if len(product_ids) >= top_n:
           break

    return product_ids  


def recommend_by_user(user, top_n=10):
    activities = UserActivity.objects.filter(user=user).order_by('-timestamp')[:10]

    product_ids = [a.product.id for a in activities]

    if not product_ids:
        return []

    recommended = set()

    for pid in product_ids:
        similar = recommend(pid, top_n=5)
        recommended.update(similar)

    return list(recommended)[:top_n]


