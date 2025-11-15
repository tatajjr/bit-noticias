import feedparser
from newspaper import Article
import random
import os
from dotenv import load_dotenv
from datetime import datetime
from openai import OpenAI
import requests
from bs4 import BeautifulSoup
from readability.readability import Document

# Cargar variables de entorno
load_dotenv("token.env")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")  # Tu API Key de Groq

# Inicializar cliente Groq
client = OpenAI(api_key=GROQ_API_KEY, base_url="https://api.groq.com/openai/v1")

# Temas de interés
topics = [
    "inteligencia artificial aplicada a procesos industriales",
    "IA en automatización industrial",
    "roboflow",
    "yolov11n",
    "modelos de detección de objetos",
    "deep learning en producción industrial",
    "IA en programación",
    "automatización con IA",
    "IA y criptomonedas",
    "machine learning en fintech",
    "tendencias IA 2025",
    "curiosidades inteligencia artificial",
    "IA generativa aplicada a industria",
    "optimización de procesos con IA",
    "modelos de visión artificial industrial"
]


# Crear carpeta de salida con fecha y hora
now = datetime.now()
folder_name = f"posts_{now.strftime('%Y-%m-%d_%H-%M-%S')}"
os.makedirs(folder_name, exist_ok=True)

# Obtener noticias de Google News RSS
def get_news(topic):
    url = f"https://news.google.com/rss/search?q={topic.replace(' ', '+')}&hl=es&gl=ES&ceid=ES:es"
    feed = feedparser.parse(url)
    return feed.entries[:3]

# Extraer contenido completo de una noticia o usar resumen del RSS
def extract_content(news_item):
    # Intentar con newspaper3k
    url = news_item.link
    try:
        article = Article(url)
        article.download()
        article.parse()
        if article.text.strip():
            return {"title": article.title, "text": article.text, "image": article.top_image}
    except:
        pass

    # Intentar con Readability
    try:
        resp = requests.get(url, timeout=10)
        if resp.status_code == 200:
            doc = Document(resp.text)
            soup = BeautifulSoup(doc.summary(), "html.parser")
            text = soup.get_text(separator="\n").strip()
            title = doc.title()
            if text:
                return {"title": title, "text": text, "image": ""}
    except:
        pass

    # Si todo falla, usar título + resumen del RSS
    text = getattr(news_item, "summary", "") or news_item.title
    return {"title": news_item.title, "text": text, "image": ""}

# Generar resumen y hashtags usando Groq
def generate_summary_and_hashtags(title, text):
    if not text:
        return "", ""
    
    text = text[:2000]  # recortar texto largo
    prompt = f"""
Redacta un post profesional para LinkedIn como si fuera mi opinión personal sobre la noticia. 
Debe ser informal-profesional, comentando curiosidades, implicaciones o cómo afecta a la industria, la programación o las criptomonedas según corresponda.
Incluye hashtags relevantes.
Título: {title}
Contenido: {text}

Devuélvelo en el formato:
RESUMEN:
{{}}
HASHTAGS:
{{}}
"""
    try:
        response = client.responses.create(
            model="openai/gpt-oss-20b",
            input=prompt
        )
        output = response.output_text
        resumen, hashtags = "", ""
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

# Generar posts y guardarlos en la carpeta con fecha-hora
for idx, news in enumerate(selected_news, start=1):
    content = extract_content(news)
    if not content["text"]:
        print(f"⚠️ La noticia '{news.title}' no tiene contenido válido. Saltando...")
        continue

    resumen, hashtags = generate_summary_and_hashtags(content["title"], content["text"])
    if not resumen:
        print(f"⚠️ No se pudo generar resumen para '{content['title']}'. Saltando...")
        continue
    
    post_text = f"""💡 {resumen}

🔗 Fuente: {news.link}
🖼 Imagen sugerida: {content['image']}

{hashtags}
📅 Generado automáticamente el {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
    filename = os.path.join(folder_name, f"post_{idx}.txt")
    with open(filename, "w", encoding="utf-8") as f:
        f.write(post_text)
    print(f"✅ Post {idx} generado en '{filename}'")
