import feedparser
import google.generativeai as genai
import os
from datetime import datetime

# Configuration de l'API Gemini
genai.configure(api_key=os.environ.get("GEMINI_API_KEY"))
model = genai.GenerativeModel('gemini-1.5-flash')

# Intégration des sources primaires institutionnelles, jurisprudentielles et doctrinales
FEEDS = {
    "1. Sources institutionnelles & Lois": [
        "https://www.legifrance.gouv.fr/rss/actualites.xml", # Légifrance
        "https://www.conseil-constitutionnel.fr/actualites.rss" # Conseil constitutionnel
    ],
    "2. Jurisprudence Suprême": [
        "https://www.conseil-etat.fr/actualites/rss", # Conseil d'État
        "https://www.courdecassation.fr/rss/communiques.rss" # Cour de cassation
    ],
    "3. Doctrine Fiscale Officielle (BOFIP)": [
        "https://bofip.impots.gouv.fr/bofip/1-PGP.html/identifiant=RSS" # Mises à jour du BOFIP
    ],
    "4. Veille Doctrinale & Éditeurs (Lextenso / LexisNexis)": [
        "https://www.actu-juridique.fr/feed/", # Portail public de Lextenso
        "https://www.lexisveille.fr/rss.xml"   # Veille d'actualité LexisNexis
    ],
    "5. Numérique & Plateformes": [
        "https://www.legalis.net/feed", # Toujours essentiel pour le droit de l'internet
        "https://www.cnil.fr/fr/rss.xml"
    ]
}

def summarize(text, category_name):
    """
    Analyse de l'article par l'IA sous le prisme de ton plan de mémoire.
    """
    prompt = f"""
    Tu es un avocat expert en droit fiscal et numérique. Voici une actualité juridique (Catégorie : {category_name}).
    Mon mémoire de recherche porte sur : "La qualification juridique et la fiscalité des créateurs de contenu, influenceurs et digital nomads (frontière pro/perso, BIC/BNC/TS, TVA, plateformes, international)."
    
    1. Résume cet article en 2 phrases claires.
    2. Ajoute une phrase courte commençant par "💡 Lien avec le mémoire :" qui indique dans quelle partie de mon mémoire cette actualité s'insère (ex: Cadrage, Business models, Qualification fiscale, TVA, Contrôle fiscal...) et pourquoi. Si le lien est inexistant, écris "💡 Lien avec le mémoire : Aucun impact direct (Culture juridique)."
    
    Texte de l'actualité : {text}
    """
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Pas de résumé disponible. (Erreur : {str(e)})"

# Initialisation du fichier HTML avec un style épuré
html = """<!DOCTYPE html>
<html lang='fr'>
<head>
  <meta charset='utf-8'>
  <meta name='viewport' content='width=device-width, initial-scale=1'>
  <title>Veille Mémoire : Fiscalité des Influenceurs</title>
  <link rel='stylesheet' href='https://cdn.simplecss.org/simple.min.css'>
  <style>
    body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }
    h1 { color: #2c3e50; }
    h2 { border-bottom: 2px solid #34495e; padding-bottom: 5px; color: #34495e; }
    .summary-box { background-color: #f8f9fa; padding: 15px; border-left: 4px solid #2980b9; margin-top: 10px; border-radius: 0 5px 5px 0;}
    details { margin-bottom: 1.5rem; background: #fff; padding: 10px; border: 1px solid #e1e4e8; border-radius: 6px; }
    summary { font-weight: 600; cursor: pointer; color: #0366d6; }
    .source-tag { font-size: 0.85em; background: #e1e4e8; padding: 2px 8px; border-radius: 12px; margin-left: 10px; color: #586069; }
  </style>
</head>
<body>"""

html += "<h1>Veille Juridique Automatisée (Mémoire de Recherche)</h1>"
html += f"<p><em>Mise à jour du : {datetime.now().strftime('%d/%m/%Y à %H:%M')}</em></p>"
html += "<p><strong>Sources intégrées :</strong> BOFIP, Légifrance, Conseil d'État, Cour de cassation, Lextenso, LexisNexis.</p>"

# Parcours des flux et génération du contenu
for category, urls in FEEDS.items():
    html += f"<h2>{category}</h2>"
    found = False
    
    for url in urls:
        try:
            feed = feedparser.parse(url)
            
            # Limite fixée à 4 articles par flux pour garder la veille digeste
            for entry in feed.entries[:4]:
                found = True
                
                # Récupération sécurisée du contenu
                title = entry.get('title', 'Titre indisponible')
                link = entry.get('link', '#')
                description = getattr(entry, 'summary', '')
                source_name = feed.feed.get('title', 'Source inconnue')
                
                content_to_summarize = f"{title}. {description}"
                
                # Appel à l'IA
                summary = summarize(content_to_summarize, category)
                formatted_summary = summary.replace('\n', '<br>')
                
                html += f"""
                <details>
                  <summary>{title} <span class="source-tag">{source_name}</span></summary>
                  <div class="summary-box">
                      <p>{formatted_summary}</p>
                      <a href='{link}' target='_blank'>Lire la source originale ↗</a>
                  </div>
                </details>"""
        except Exception as e:
            print(f"Erreur lors de la lecture du flux {url} : {e}")
            
    if not found:
        html += "<p><em>Aucune actualité pertinente remontée par ces institutions aujourd'hui.</em></p>"

html += "</body></html>"

# Écriture du fichier final
with open('veille_memoire_officielle.html', 'w', encoding='utf-8') as f:
    f.write(html)

print("La veille juridique a été générée : veille_memoire_officielle.html")
