import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.firefox import GeckoDriverManager

def scrape_category(keyword, limit=50):
    print(f"\n--- CĂUTARE: '{keyword}' (Țintă: {limit}) ---")
    
    options = webdriver.FirefoxOptions()
    # options.add_argument("--headless") # Lăsăm vizibil să vezi scroll-ul
    driver = webdriver.Firefox(service=Service(GeckoDriverManager().install()), options=options)
    driver.set_window_size(1920, 1080) # Fereastră mare să încapă mai multe joburi
    
    found_jobs = []
    seen_links = set()
    page_number = 1
    
    try:
        while len(found_jobs) < limit:
            # URL Paginare
            search_term = keyword.replace(" ", "+")
            url = f"https://www.ejobs.ro/locuri-de-munca/pagina-{page_number}?cauta={search_term}"
            
            print(f" > Pagina {page_number}...")
            driver.get(url)
            
            # 1. Gestionare Cookies (doar prima dată)
            if page_number == 1:
                try:
                    time.sleep(2)
                    btns = driver.find_elements(By.TAG_NAME, "button")
                    for btn in btns:
                        if "accept" in btn.text.lower():
                            btn.click()
                            break
                except: pass

            # 2. TRUCUL MAGIC: SCROLL DOWN
            # Derulăm pagina în trepte ca să forțăm încărcarea joburilor
            for scroll in range(1, 4):
                driver.execute_script(f"window.scrollTo(0, {scroll * 800});")
                time.sleep(1)
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2) # Așteptăm să se încarce ultimele elemente

            # 3. Colectare
            # Căutăm titluri. eJobs are structura h2 > a
            job_cards = driver.find_elements(By.CSS_SELECTOR, "h2 a")
            
            if not job_cards:
                print("   [!] Nu am găsit niciun job pe pagina asta. Probabil final de listă.")
                break
            
            new_count = 0
            for card in job_cards:
                if len(found_jobs) >= limit: break
                
                try:
                    title = card.text.strip()
                    link = card.get_attribute("href")
                    
                    # Verificăm să fie un link valid de job
                    if title and link and "locuri-de-munca" in link and link not in seen_links:
                        found_jobs.append({
                            "Category": keyword,
                            "Title": title,
                            "Link": link
                        })
                        seen_links.add(link)
                        new_count += 1
                except:
                    continue
            
            print(f"   + Adăugat {new_count} joburi. Total curent: {len(found_jobs)}")
            
            if new_count == 0:
                print("   [!] Pagina pare goală sau toate joburile sunt duplicate.")
                break
                
            page_number += 1
            
    except Exception as e:
        print(f"Eroare: {e}")
    finally:
        driver.quit()
        
    return found_jobs

if __name__ == "__main__":
    all_results = []
    
    # Lista de termeni - Căutăm mai multe chestii ca să adunăm VOLUM
    keywords_to_search = [
        "Java Developer", 
        "Python", 
        "Data Engineer", 
        "DevOps", 
        "Frontend",
        "System Admin"
    ]
    
    # Câte joburi luăm din fiecare categorie?
    # 6 categorii x 40 joburi = ~240 joburi total (Suficient pentru proiect!)
    JOBS_PER_KEYWORD = 40 
    
    for term in keywords_to_search:
        data = scrape_category(term, limit=JOBS_PER_KEYWORD)
        all_results.extend(data)
        
    # Salvare Finală
    if all_results:
        # Eliminăm duplicatele finale (dacă un job apare și la Java și la DevOps)
        df = pd.DataFrame(all_results)
        df_clean = df.drop_duplicates(subset=['Link'])
        
        df_clean.to_csv("ejobs_rezultate.csv", index=False)
        print(f"\n==========================================")
        print(f"SUCCES! Avem {len(df_clean)} joburi unice salvate.")
        print(f"Fișier: ejobs_rezultate.csv")
        print(f"==========================================")
    else:
        print("Nu am reușit să colectăm date.")
