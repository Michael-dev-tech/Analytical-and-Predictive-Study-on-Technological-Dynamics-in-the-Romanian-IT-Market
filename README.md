# 📈 Romanian IT Market Analysis & Prediction Tool

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Selenium](https://img.shields.io/badge/Selenium-Web%20Scraping-green)
![Data Science](https://img.shields.io/badge/Data%20Science-Analytics-orange)

ResearchGate: https://www.researchgate.net/publication/399987524_Analytical_and_Predictive_Study_on_Technological_Dynamics_in_the_Romanian_IT_Market



## 📖 Overview

This project is a comprehensive **Data Science & Web Scraping** solution designed to analyze the current state of the Romanian IT labor market. By automatically harvesting job data from major recruitment platforms (eJobs.ro), the tool identifies the most in-demand technologies (Hard Skills) and uses **Machine Learning (Linear Regression)** to forecast demand trends for the upcoming 12 months.

The goal is to provide data-driven insights for students, developers, and recruiters regarding the "hottest" tech stacks (e.g., Python vs. Java, Cloud adoption).

## 🚀 Key Features

* **Advanced Web Scraping:** Uses `Selenium` to navigate dynamic Single Page Applications (SPAs), handling pagination, cookies, and "lazy loading" via auto-scroll.
* **Resilient Data Collection:** Implements checkpointing (auto-save) and random delays to mimic human behavior and prevent data loss.
* **NLP & Keyword Extraction:** Cleans unstructured job descriptions and matches them against a dictionary of 50+ technical terms (Languages, Frameworks, Cloud, Databases).
* **Predictive Analytics:** Uses `Scikit-Learn` to generate trend forecasts based on historical data simulation.
* **Data Visualization:** Automatically generates bar charts and regression plots.

## 🛠️ Tech Stack

* **Language:** Python 3.x
* **Scraping:** Selenium WebDriver (GeckoDriver/Firefox)
* **Data Manipulation:** Pandas, NumPy
* **Visualization:** Matplotlib, Seaborn
* **Machine Learning:** Scikit-Learn

## 📂 Project Structure

```text
├── scraper_v2.py          # Step 1: Crawls job listings and extracts links
├── scraper_detalii.py     # Step 2: Visits each link and extracts full descriptions
├── analiza_tech.py        # Step 3: Analyzes text, generates stats & predictions
├── ejobs_rezultate.csv    # Output from Step 1 (Links)
├── ejobs_complet.csv      # Output from Step 2 (Full Data)
├── rezultate_analiza.csv  # Final Statistics
├── grafic_top_tech.png    # Visualization: Most popular technologies
├── grafic_predictie.png   # Visualization: Future trends forecast
└── README.md              # Project Documentation
