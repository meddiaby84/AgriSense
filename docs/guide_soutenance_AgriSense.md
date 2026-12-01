# 🎓 Guide Complet de Soutenance (15 min) — Projet AgriSense

**Équipe Projet (Trinôme) :** DIABY Mohamed • ELBAZ Youssef • BENLAHCEN Mohamed  
**Module :** Systèmes répartis et distribués — Master ADIA  
**Format imposé :** **15 minutes** (**10 min** de présentation + **5 min** de démonstration live)

---

## 1. Problématique Réelle & Justification de la Solution

### Problème métier terrain
1. **Stress hydrique & gaspillage d'eau :** Un arrosage empirique (sans capteurs d'humidité du sol ni suivi thermique) entraîne 30 à 40 % de perte d'eau ou un stress hydrique sévère par forte chaleur (`> 35 °C`).
2. **Fertilisation mal synchronisée :** Apporter un engrais sur sol sec (`< 25 %`) ou par canicule (`> 35 °C`) provoque des brûlures racinaires et la volatilisation de l'azote ; sur sol saturé (`> 78 %`), les nitrates sont lessivés.
3. **Aide à la décision immédiate :** L'exploitant a besoin d'une réponse claire et actionnable (*Faut-il arroser ? Quel volume ? Quel engrais NPK appliquer maintenant ou reporter ?*).

### Problématique technique (Systèmes Distribués)
> *Comment concevoir une plateforme distribuée, tolérante aux pannes et évolutive, capable de collecter en continu les mesures de capteurs multi-parcelles, de rejeter les données aberrantes, et de transformer ces mesures en décisions agronomiques claires en temps réel (arrosage et engrais via IA/LLM), sans jamais perdre de données si un service tombe en panne ?*

---

## 2. Architecture Microservices & IA Agricole (Visuels à l'appui)

![Architecture Microservices et IA Agricole AgriSense](./images/agrisense_architecture_visuel.jpg)

![Comparaison Monolithe vs Architecture Microservices AgriSense](./images/monolithe_vs_microservices.jpg)

---

## 3. Catalogue Complet des Problèmes et Solutions Exactes

| # | Problème identifié | Solution exacte dans AgriSense | Preuve technique |
|---|---|---|---|
| **P1** | Arrosage empirique (gaspillage ou sécheresse) | Moteur de décision par culture (`Blé Dur`, `Tomates`, `Agrumes`) produisant un verdict clair (`URGENT`, `MODÉRÉ`, `AUCUN`, `STOP EXCÈS`), volume en `L/m²` et créneau horaire optimal. | `processing-service/app/services/advisory.py` |
| **P2** | Risque de brûlure ou lessivage d'engrais | Recommandation NPK selon la culture et le stade + verrou de sécurité reportant l'épandage si `T > 35°C`, `Sol < 25%` ou `Sol > 78%`, plus diagnostic pH. | `POST /api/v1/advisory` + Page 2 Dashboard |
| **P3** | Données capteurs aberrantes ou capteur inactif | Validation Pydantic v2 (`[-40, 80]°C`, `[0, 100]%`) -> rejet **HTTP 422** ; capteur inconnu -> **HTTP 404** ; capteur en maintenance (`sensor-006`) -> **HTTP 400**. | `collection-service/app/schemas/measurement.py` |
| **P4** | Panne du microservice de traitement (`:8002`) | Persistance prioritaire dans PostgreSQL puis appel HTTP avec `timeout=5s`. En cas de panne -> **mode dégradé (`HTTP 201 accepted_degraded`)**, 0 perte de donnée. | `collection-service/app/services/collector.py` |
| **P5** | Coupure réseau capteurs -> collecteur | Politique de **retry avec backoff progressif** (`MAX_RETRIES=3`) et reprise automatique sans crash. | `simulator/app/main.py` |
| **P6** | Panne ou absence de clé API LLM | **IA Hybride avec Fallback** : interroge Gemini / OpenAI / Ollama (`timeout=8s`) si configuré, sinon bascule instantanément sur le Moteur Expert Agronomique local. | `processing-service/app/services/advisory.py` |
| **P7** | Couplage Frontend / Base de données | Zéro connexion SQL dans le dashboard Streamlit : 100 % des lectures et écritures transitent par les API REST (`8001` et `8002`). | `dashboard/app.py` |
| **P8** | Montée en charge multi-capteurs | Benchmark asynchrone validé sur 500 requêtes jusqu'à 50 clients simultanés : **`113,33 req/s`**, **`0,0 %` d'erreur**. | `tests/load_test.py` |

---

## 4. Scénario de Soutenance (15 minutes exactes)

### Présentation Orale (10 minutes)
- **DIABY Mohamed (3 min 20)** : Problématique réelle, Architecture 5 microservices Docker, Simulateur IoT & Service de Collecte (`8001`), Mode dégradé.
- **ELBAZ Youssef (3 min 20)** : Modèle PostgreSQL (4 tables), Service de Traitement (`8002`), Algorithme d'alertes & Moteur d'aide à la décision Arrosage/Engrais + IA/LLM.
- **BENLAHCEN Mohamed (3 min 20)** : Dashboard Agritech 100 % REST, Tests automatisés (`pytest`), Benchmark de charge (`113 req/s`, `0 %` erreur) & Perspectives.

### Démonstration Live (5 minutes)
1. **Page 1 (Cockpit)** : Santé des services + mesures temps réel sur les 3 parcelles.
2. **Page 2 (Assistant Agronome IA)** : Saisie manuelle / Scénario Canicule -> Verdict **Arrosage Urgent** + **Blocage sécurité Engrais** + **Synthèse IA/LLM**, puis Scénario Idéal -> **Pas d'arrosage, Fertilisation OK**.
3. **Page 5 (Console IoT)** : Rejet valeur aberrante (`HTTP 422`) et capteur maintenance (`HTTP 400`).
4. **Scénario de Panne** : Explication/démonstration de `accepted_degraded` lors de l'arrêt de `processing-service`.
