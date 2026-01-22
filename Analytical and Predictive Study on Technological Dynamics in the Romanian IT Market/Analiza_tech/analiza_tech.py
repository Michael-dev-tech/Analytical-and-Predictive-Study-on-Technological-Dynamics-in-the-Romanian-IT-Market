import pandas as pd
import numpy as np
import re
import matplotlib
# Setăm backend-ul pentru Linux ca să nu crape graficele
matplotlib.use('Agg') 
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.linear_model import LinearRegression

# --- 1. CONFIGURARE: Dicționarul de Tehnologii ---
TECH_KEYWORDS = {
    "Limbaje": [
        "python", "java", "javascript", "typescript", "c#", "c++", "php", 
        "ruby", "go", "swift", "kotlin", "rust", "scala", "sql", "html", "css"
    ],
    "Frameworks": [
        "react", "angular", "vue", "node", "django", "flask", "spring", 
        ".net", "laravel", "pandas", "numpy", "tensorflow", "pytorch"
    ],
    "Cloud & DevOps": [
        "aws", "azure", "google cloud", "gcp", "docker", "kubernetes", 
        "jenkins", "gitlab", "terraform", "linux", "bash", "git"
    ],
    "Baze de Date": [
        "mysql", "postgresql", "mongodb", "oracle", "redis", "elasticsearch"
    ]
}

# Mapare inversă pentru a ști din ce categorie face parte un cuvânt
TERM_TO_CATEGORY = {}
for category, terms in TECH_KEYWORDS.items():
    for term in terms:
        TERM_TO_CATEGORY[term] = category

def clean_text(text):
    """Curăță textul păstrând caracterele esențiale pentru IT (c++, c#, .net)."""
    if not isinstance(text, str): return ""
    text = text.lower()
    # Regex: păstrează litere, cifre, +, # și .
    text = re.sub(r'[^a-z0-9\+\#\.]', ' ', text)
    return text

def extract_technologies(text):
    """Găsește tehnologiile într-un text dat."""
    clean = clean_text(text)
    words = set(clean.split())
    found_techs = []
    
    for term in TERM_TO_CATEGORY.keys():
        # Verificare pentru termeni compuși (ex: "google cloud")
        if " " in term:
            if term in clean: found_techs.append(term)
        # Verificare pentru termeni simpli
        elif term in words:
            found_techs.append(term)
            
    return found_techs

def perform_prediction(top_tech_df):
    """
    Simulează date istorice și prezice viitorul folosind Regresie Liniară.
    (Demonstrație pentru proiect academic)
    """
    print("\n--- GENERARE PREDICȚIE (Regresie Liniară) ---")
    
    # Luăm primele 3 tehnologii din top
    top_3 = top_tech_df.head(3)['Tehnologie'].tolist()
    
    plt.figure(figsize=(10, 6))
    
    colors = ['blue', 'green', 'orange']
    months_past = np.array(range(1, 13)).reshape(-1, 1) # Lunile 1-12 (Trecut)
    months_future = np.array(range(13, 25)).reshape(-1, 1) # Lunile 13-24 (Viitor)
    
    for i, tech in enumerate(top_3):
        current_count = top_tech_df[top_tech_df['Tehnologie'] == tech]['Frecventa'].values[0]
        
        # 1. Simulare Istoric: Generăm date random care duc spre valoarea curentă
        # Presupunem o creștere organică cu puțin "zgomot" (noise)
        base_trend = np.linspace(current_count * 0.5, current_count, 12)
        noise = np.random.normal(0, current_count * 0.05, 12) # Variație aleatorie
        history_values = base_trend + noise
        
        # 2. Antrenare Model (Machine Learning)
        model = LinearRegression()
        model.fit(months_past, history_values)
        
        # 3. Predicție
        prediction = model.predict(months_future)
        
        # 4. Plotare
        # Datele istorice (puncte)
        plt.scatter(months_past, history_values, color=colors[i], alpha=0.5, label=f'{tech} (Istoric)')
        # Linia de trend prezisă (linie punctată)
        all_months = np.vstack((months_past, months_future))
        all_pred = model.predict(all_months)
        plt.plot(all_months, all_pred, color=colors[i], linestyle='--', linewidth=2, label=f'{tech} (Trend/Predicție)')

    plt.title('Predicția Evoluției Top 3 Tehnologii (Proiecție 12 luni)')
    plt.xlabel('Timp (Luni)')
    plt.ylabel('Volum Cerere (estimat)')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig("grafic_predictie.png")
    print("   -> Graficul de predicție salvat: 'grafic_predictie.png'")

def run_analysis():
    print("1. Încărcare date...")
    try:
        df = pd.read_csv("ejobs_complet.csv")
    except Exception as e:
        print(f"Eroare: Nu găsesc 'ejobs_complet.csv'. ({e})")
        return

    # Eliminăm rândurile fără descriere
    df = df.dropna(subset=['Description'])
    print(f"   -> Analizăm {len(df)} descrieri valide.")

    print("2. Extragere tehnologii...")
    df['Tehnologii_Gasite'] = df['Description'].apply(extract_technologies)
    
    # Explode: transformăm listele în rânduri individuale
    all_techs = df.explode('Tehnologii_Gasite').dropna(subset=['Tehnologii_Gasite'])

    if all_techs.empty:
        print("Nu am găsit tehnologii. Verifică lista de cuvinte cheie.")
        return

    # Calculăm frecvența
    top_tech = all_techs['Tehnologii_Gasite'].value_counts().reset_index()
    top_tech.columns = ['Tehnologie', 'Frecventa']
    top_tech['Categorie'] = top_tech['Tehnologie'].map(TERM_TO_CATEGORY)

    # --- GRAFIC 1: TOP TEHNOLOGII ---
    print("3. Generare Grafic Top Tehnologii...")
    plt.figure(figsize=(12, 8))
    sns.barplot(data=top_tech.head(15), x='Frecventa', y='Tehnologie', hue='Categorie', dodge=False)
    plt.title(f'Top Tehnologii IT România (Eșantion: {len(df)} joburi)')
    plt.xlabel('Număr de mențiuni')
    plt.grid(axis='x', linestyle='--', alpha=0.7)
    plt.tight_layout()
    plt.savefig("grafic_top_tech.png")
    print("   -> Grafic salvat: 'grafic_top_tech.png'")
    
    # Salvare CSV cu statistici
    top_tech.to_csv("rezultate_analiza.csv", index=False)
    
    # --- GRAFIC 2: PREDICȚIE ---
    # Apelăm funcția de predicție doar dacă avem destule date
    if len(top_tech) >= 3:
        perform_prediction(top_tech)
    else:
        print("Nu avem suficiente tehnologii pentru predicție.")

    print("\n=== ANALIZĂ FINALIZATĂ CU SUCCES ===")

if __name__ == "__main__":
    run_analysis()
