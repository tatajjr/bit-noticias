import token
import feedparser, requests, random, os
from datetime import date
import os
from dotenv import load_dotenv

load_dotenv("token.env")  # Carga tu archivo token.env
ACCESS_TOKEN = os.getenv("LINKEDIN_ACCESS_TOKEN")


# Temas que te interesan
topics = ["inteligencia artificial", "programación", "ciberseguridad", "machine learning", "tecnología","python","criptomonedas","blockchain","desarrollo web","big data","bitcoin"]

# Función para obtener noticias de Google News RSS
def get_news(topic):
    url = f"https://news.google.com/rss/search?q={topic.replace(' ', '+')}&hl=es&gl=ES&ceid=ES:es"
    feed = feedparser.parse(url)
    return feed.entries[:3]  # 3 noticias por tema

# Reúne las noticias
all_news = []
for t in topics:
    all_news.extend(get_news(t))

# Elige una aleatoriamente
news = random.choice(all_news)
title = news.title
link = news.link

# Texto del post
hashtags = "#IA #MachineLearning #Programación #Ciberseguridad #Tech"
post_text = f"""💡 {title}

He visto esta noticia y me ha parecido interesante compartirla. 
Puedes leerla aquí 👉 {link}

{hashtags}
"""

# Publica en LinkedIn
url = "https://api.linkedin.com/v2/ugcPosts"
headers = {
    "Authorization": f"Bearer {ACCESS_TOKEN}",
    "Content-Type": "application/json",
    "X-Restli-Protocol-Version": "2.0.0"
}
data = {
    "author": "urn:li:person:a796a9303",  # cambia por tu ID LinkedIn
    "lifecycleState": "PUBLISHED",
    "specificContent": {
        "com.linkedin.ugc.ShareContent": {
            "shareCommentary": {"text": post_text},
            "shareMediaCategory": "NONE"
        }
    },
    "visibility": {"com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"}
}

response = requests.post(url, headers=headers, json=data)

if response.status_code == 201:
    print(f"✅ Post publicado correctamente ({date.today()})")
else:
    print("❌ Error al publicar:", response.text)
