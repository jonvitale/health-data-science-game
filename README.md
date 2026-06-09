# Health Data Science Game Prototype

An interactive pair-programming educational simulator designed to teach clinical data science, diagnostic validation, Socratic learning, and progression modeling.

## 🚀 How to Run the Prototype Locally

The entire client application is encapsulated in `prototype.html`. You can run it locally using any static web server.

### Using Python (Recommended)
1. Open your terminal in this directory.
2. Run the HTTP server:
   ```bash
   python3 -m http.server 8085
   ```
3. Open your browser and navigate to:
   [http://localhost:8085/prototype.html](http://localhost:8085/prototype.html)

---

## 🛠️ Features Included

1. **📚 Socratic Learning Module**: Tabbed reference panels (Pathophysiology, Biomarkers, ECG Telemetry) with interactive SVG diagrams, paired with a Socratic AI chatbot to guide clinical reasoning.
2. **✍ Audited Exam Mode**: Disables reference materials and shifts inputs to multiple-choice / short-answer formats to test diagnostic knowledge. Passing updates user points, level, and title.
3. **🗺️ Journey Roadmap**: Sandbox canvas showing progressive modeling nodes (Ingestion, Exploration, Training, Validation). Changes levels dynamically based on user progress.
4. **💻 IDE & Workspace Console**: Code execution simulator enabling outlier analysis, standard scaling, and model tuning. Saves inline output visualizations to the user's gallery.
5. **💼 Clinical Portfolio Builder**: side-by-side technical abstract editor, outcome metrics recorder, visual gallery checklist, and AI review writing coach.
6. **👁️ Recruiter View Modal**: Generates a fullscreen, read-only blog-style website presenting candidate bio, achievements, interactive case studies, and selected visual galleries.

---

## 📂 File Structure

* `prototype.html` — The main interactive single-page application prototype.
* `baseline_model.py` — Python modeling script showing standard baseline vs robust classifier implementations.
* `download_game_data.py` — Script to pull clinical data from Kaggle sources.
* `scraped_challenges_catalog.json` — Scraped and cached database metadata for clinical challenges.
