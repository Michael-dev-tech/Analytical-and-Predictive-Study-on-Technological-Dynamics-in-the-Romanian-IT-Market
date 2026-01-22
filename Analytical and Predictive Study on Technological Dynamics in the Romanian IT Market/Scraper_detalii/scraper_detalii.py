import pandas as pd
import time
import random
import os
from selenium import webdriver
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.common.by import By
from webdriver_manager.firefox import GeckoDriverManager

def get_descriptions():
    input_file = "ejobs_rezultate.csv"
    output_file = "ejobs_complet.csv"

    # 1. LOGICA DE RELUARE (RESUME)
    # Dacă există deja fișierul final parțial, îl încărcăm pe acela ca să nu o luăm de la zero
    if os.path.exists(output_file):
        print(f"Am găsit un fișier existent '{output_file}'. Continuăm de acolo...")
        df = pd.read_csv(output_file)
    elif os.path.exists(input_file):
        print(f"Începem de la zero folosind '{input_file}'...")
        df = pd.read_csv(input_file)
        df['Description'] = "" # Creăm coloana goală
    else:
        print("Nu găsesc niciun fișier de input.")
        return

    # 2. Pornim Browserul
    options = webdriver.FirefoxOptions()
    # options.add_argument("--headless") 
    driver = webdriver.Firefox(service=Service(GeckoDriverManager().install()), options=options)
    
    print(f"Începem procesarea a {len(df)} joburi...")
    
    try:
        for index, row in df.iterrows():
            # Sărim peste joburile care au deja descriere (dacă am reluat scriptul)
            if pd.notna(row['Description']) and len(str(row['Description'])) > 50:
                continue

            link = row['Link']
            title = row['Title']
            
            print(f"({index+1}/{len(df)}) Descarc: {title[:40]}...")
            
            try:
                driver.get(link)
                # Pauză random între 2 și 4 secunde (comportament uman)
                time.sleep(random.uniform(2, 4)) 
                
                # --- STRATEGIA DE EXTRAGERE ---
                text = ""
                try:
                    # Varianta 1: JobDetail
                    text = driver.find_element(By.CLASS_NAME, "JobDetail").text
                except:
                    try:
                        # Varianta 2: Main
                        text = driver.find_element(By.TAG_NAME, "main").text
                    except:
                        # Varianta 3: Body (Last resort)
                        text = driver.find_element(By.TAG_NAME, "body").text

                # Curățare
                clean_text = " ".join(text.split())
                
                # Scriem DIRECT în DataFrame
                df.at[index, 'Description'] = clean_text
                
            except Exception as e:
                print(f"   Eroare: {e}")
                df.at[index, 'Description'] = "Eroare extragere"
            
            # --- SALVARE PERIODICĂ (CHECKPOINT) ---
            # Salvăm la fiecare 10 joburi, ca să nu pierdem datele dacă se blochează
            if index % 10 == 0:
                df.to_csv(output_file, index=False)
                print("   [Autosave] Progres salvat.")

    except KeyboardInterrupt:
        print("\nScript oprit manual! Salvez ce am adunat până acum...")
    
    finally:
        # Salvare finală și închidere
        df.to_csv(output_file, index=False)
        driver.quit()
        print(f"\nGATA! Datele sunt salvate în '{output_file}'.")

if __name__ == "__main__":
    get_descriptions()
