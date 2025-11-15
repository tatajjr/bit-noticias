import feedparser
from newspaper import Article
import random
import os
from dotenv import load_dotenv
import openai
from datetime import date

# Cargar variables de entorno
load_dotenv("token.env")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
openai.api_key = OPENAI_API_KEY

# Temas de interés
topics = ["inteligencia artificial", "programación", "ciberseguridad", "machine learning", "tecnología","python","criptomonedas","blockchain","desarrollo web","big data","bitcoin con inteligencia artificial"]

# Obtener noticias de Google News RSS
def get_news(topic):
    url = f"https://news.google.com/rss/search?q={topic.replace(' ', '+')}&hl=es&gl=ES&ceid=ES:es"
    feed = feedparser.parse(url)
    return feed.entries[:3]  # 3 noticias por tema

# Extraer contenido completo de una noticia
def extract_content(url):
    try:
        article = Article(url)
        article.download()
        article.parse()
        return {
            "title": article.title,
            "text": article.text,
            "image": article.top_image
        }
    except:
        return {"title": "", "text": "", "image": ""}

# Generar resumen y hashtags usando OpenAI
def generate_summary_and_hashtags(title, text):
    prompt = f"""
    Resume esta noticia para un post profesional de LinkedIn (3-4 líneas) y genera hashtags relevantes: 
    Título: {title}
    Contenido: {text}
    
    Devuélvelo en el formato:
    RESUMEN:
    {{}}
    HASHTAGS:
    {{}}
    """
    try:
        response = openai.Completion.create(
            model="text-davinci-003",
            prompt=prompt,
            temperature=0.7,
            max_tokens=150
        )
        output = response.choices[0].text.strip()
        # Separar resumen y hashtags
        resumen = ""
        hashtags = ""
        if "RESUMEN:" in output and "HASHTAGS:" in output:
            partes = output.split("HASHTAGS:")
            resumen = partes[0].replace("RESUMEN:", "").strip()
            hashtags = partes[1].strip()
        return resumen, hashtags
    except Exception as e:
        print("Error generando resumen:", e)
        return "", ""

# Reunir todas las noticias
all_news = []
for topic in topics:
    all_news.extend(get_news(topic))

# Elegir 3 noticias aleatorias
selected_news = random.sample(all_news, min(3, len(all_news)))

# Generar posts
for idx, news in enumerate(selected_news, start=1):
    content = extract_content(news.link)
    resumen, hashtags = generate_summary_and_hashtags(content["title"], content["text"])
    
    post_text = f"""💡 {resumen}

🔗 Fuente: {news.link}
🖼 Imagen sugerida: {content['image']}

{hashtags}
📅 Generado automáticamente el {date.today()}
"""
    filename = f"post_{idx}.txt"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(post_text)
    print(f"✅ Post {idx} generado en '{filename}'")
