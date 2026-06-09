import os
import re
import sys
import json
import time
import urllib.request
import urllib.parse

# Set up imports for Gemini
try:
    import google.generativeai as genai
    HAS_GEMINI_LIB = True
except ImportError:
    HAS_GEMINI_LIB = False

# SEED MEDICAL CHALLENGES FOR TESTING
TEST_CHALLENGES = [
    "rsna-pneumonia-detection-challenge",
    "histopathologic-cancer-detection",
    "aptos2019-blindness-detection"
]

def search_ddg_challenges(query_str):
    """
    Tries to dynamically search DuckDuckGo for matching Kaggle competition links.
    Returns a list of slugs if successful, or falls back to seed list on block/failure.
    """
    print(f"Searching DuckDuckGo for: '{query_str}'...")
    try:
        query = urllib.parse.quote(f"site:kaggle.com/c {query_str}")
        url = f"https://html.duckduckgo.com/html/?q={query}"
        
        req = urllib.request.Request(
            url, 
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}
        )
        with urllib.request.urlopen(req, timeout=10) as response:
            html = response.read().decode('utf-8')
            
        # Extract URLs matching kaggle.com/c/slug
        raw_urls = re.findall(r'href="([^"]*kaggle\.com/c/[^"]+)"', html)
        slugs = []
        for r_url in raw_urls:
            # Unquote redirect URLs if DDG wraps them
            if 'uddg=' in r_url:
                r_url = urllib.parse.unquote(r_url.split('uddg=')[1].split('&')[0])
            
            # Extract slug
            match = re.search(r'kaggle\.com/c/([^/?#\s]+)', r_url)
            if match:
                slugs.append(match.group(1))
                
        unique_slugs = list(set(slugs))
        if unique_slugs:
            print(f"Found {len(unique_slugs)} competition slugs via search: {unique_slugs}")
            return unique_slugs
            
    except Exception as e:
        print(f"DuckDuckGo search encountered anomaly check or error: {e}")
        
    print("Falling back to pre-defined seed list.")
    return TEST_CHALLENGES

def fetch_kaggle_metadata(slug):
    """
    Fetches the HTML of the Kaggle competition page and parses title & description from OG/SEO metadata.
    """
    url = f"https://www.kaggle.com/c/{slug}"
    print(f"\nFetching metadata for Kaggle competition: {slug}...")
    try:
        req = urllib.request.Request(
            url, 
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}
        )
        with urllib.request.urlopen(req, timeout=10) as response:
            html = response.read().decode('utf-8')
            
        # Parse title
        title_match = re.search(r'<title>(.*?)</title>', html, re.IGNORECASE)
        title = title_match.group(1).replace(' | Kaggle', '').strip() if title_match else slug
        
        # Parse description
        desc_match = re.search(r'<meta\s+property="og:description"\s+content="([^"]*)"', html, re.IGNORECASE)
        if not desc_match:
            desc_match = re.search(r'<meta\s+name="description"\s+content="([^"]*)"', html, re.IGNORECASE)
        description = desc_match.group(1).strip() if desc_match else ""
        
        # Parse image
        img_match = re.search(r'<meta\s+property="og:image"\s+content="([^"]*)"', html, re.IGNORECASE)
        image_url = img_match.group(1).strip() if img_match else ""
        
        return {
            "slug": slug,
            "title": title,
            "description": description,
            "url": url,
            "image_url": image_url,
            "status": "active"
        }
    except Exception as e:
        print(f"Error fetching metadata for {slug}: {e}")
        return None

def verify_github_solutions(slug):
    """
    Queries the GitHub Repositories search API to check for public solutions to this challenge.
    """
    print(f"Searching GitHub for solutions to: {slug}...")
    url = f"https://api.github.com/search/repositories?q={slug}"
    try:
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        )
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode('utf-8'))
            
        total_repos = data.get("total_count", 0)
        items = data.get("items", [])
        
        solution_repos = []
        for item in items[:3]:  # Grab top 3 repos
            solution_repos.append({
                "repo_name": item["full_name"],
                "html_url": item["html_url"],
                "description": item["description"],
                "stars": item["stargazers_count"]
            })
            
        print(f"  GitHub verification: Found {total_repos} solution repositories.")
        return {
            "solutions_available": total_repos > 0,
            "repos_count": total_repos,
            "top_solutions": solution_repos
        }
    except Exception as e:
        print(f"  Error querying GitHub Search API for {slug}: {e}")
        return {
            "solutions_available": False,
            "repos_count": 0,
            "top_solutions": []
        }

def mock_llm_catalog(metadata, github_info):
    """
    Generates structured mock catalog data if Gemini API Key is missing.
    """
    slug = metadata["slug"]
    
    # Pre-coded mock entries for our seed datasets
    mocks = {
        "rsna-pneumonia-detection-challenge": {
            "medical_domain": "Pulmonology & Radiology",
            "clinical_relevance": "Automated identification of lung opacities in chest X-rays to aid clinical decision support for pneumonia diagnosis, optimizing triage times in emergency care.",
            "skills_required": ["Object Detection (bounding boxes)", "DICOM Image Parsing", "CNN Architecture Tuning", "PyTorch/TensorFlow"],
            "solution_approaches": ["RetinaNet with ResNet50 backbone", "YOLOv5 for lung bounding boxes", "Mask R-CNN for localized segmentation"],
            "suggested_journey_steps": [
                "1. Load and parse DICOM metadata and pixel arrays.",
                "2. Perform exploratory data analysis on target bounding box labels.",
                "3. Set up albumentations pipeline for image resizing and scaling.",
                "4. Train a RetinaNet baseline model and evaluate IoU scores."
            ]
        },
        "histopathologic-cancer-detection": {
            "medical_domain": "Oncology & Pathology",
            "clinical_relevance": "Identification of metastatic cancer cells in clinical lymph node pathology scans, reducing screening workload and enhancing biopsy diagnostic precision.",
            "skills_required": ["Image Classification", "Digital Pathology (Whole Slide Images)", "Transfer Learning", "Inception/ResNet models"],
            "solution_approaches": ["DenseNet121 transfer learning baseline", "ResNet50 with custom classification head", "Ensemble model blending DenseNet and EfficientNet"],
            "suggested_journey_steps": [
                "1. Visualize positive and negative slide patches.",
                "2. Address class imbalance via weighted cross-entropy loss.",
                "3. Configure transfer learning with a pre-trained ResNet50.",
                "4. Assess performance using ROC AUC threshold grading."
            ]
        },
        "aptos2019-blindness-detection": {
            "medical_domain": "Ophthalmology",
            "clinical_relevance": "Detection of diabetic retinopathy severity from retina photograph scans, enabling early screening for preventable blindness in diabetic patients.",
            "skills_required": ["Ordinal Regression", "Multiclass Image Classification", "Retinal Vessel Segmentation Preprocessing", "EfficientNet architectures"],
            "solution_approaches": ["EfficientNet-B5 with Ben Graham preprocessing", "ResNet34 utilizing ordinal loss", "Multi-stage transfer learning fine-tuning"],
            "suggested_journey_steps": [
                "1. Clean fundus photos using Ben Graham's cropping & preprocessing technique.",
                "2. Explore kappa score metric optimization.",
                "3. Deploy EfficientNet baseline for multiclass regression.",
                "4. Optimize validation scores using validation data augmentation."
            ]
        }
    }
    
    # Fallback default mock if slug is not in seed list
    default_mock = {
        "medical_domain": "General Medicine / Healthcare Data Science",
        "clinical_relevance": "Applying predictive machine learning to validate and structure healthcare patient outcomes and diagnostic markers.",
        "skills_required": ["Machine Learning", "Data Cleaning", "Feature Engineering"],
        "solution_approaches": ["XGBoost Classifier", "Logistic Regression Baseline"],
        "suggested_journey_steps": [
            "1. Format and clean dirty clinical tabular columns.",
            "2. Execute feature engineering to extract health risk metrics.",
            "3. Train XGBoost model and validate via Cross-Validation.",
            "4. Calculate target metric performance."
        ]
    }
    
    return mocks.get(slug, default_mock)

def catalog_with_gemini(api_key, metadata, github_info):
    """
    Uses Gemini to analyze the scraped challenge details and output cataloged metadata.
    """
    if not HAS_GEMINI_LIB:
        print("google-generativeai library not available. Using mock mode.")
        return mock_llm_catalog(metadata, github_info)
        
    print(f"Querying Gemini API for challenge analysis: {metadata['title']}...")
    try:
        genai.configure(api_key=api_key)
        # Always use the recommended model
        model = genai.GenerativeModel("gemini-2.5-flash")
        
        prompt = f"""
Analyze the following Kaggle medical data science competition details:
Title: {metadata['title']}
Description: {metadata['description']}
Kaggle Slug: {metadata['slug']}
GitHub solutions count: {github_info['repos_count']}

You must output a JSON object containing the cataloged information for this learning challenge.
Format your output exactly as a raw JSON block (do NOT put ```json wrap or any markdown wrapper, just pure JSON).

Schema:
{{
  "medical_domain": "Main medical discipline or organ system (e.g. Radiology, Oncology, Cardiology)",
  "clinical_relevance": "Brief, compelling explanation of why solving this matters in a hospital or clinical setting",
  "skills_required": ["Skill 1", "Skill 2", "Skill 3"],
  "solution_approaches": ["Standard ML/DL architecture or model 1", "Standard approach 2"],
  "suggested_journey_steps": [
    "Step 1 (Preprocessing)",
    "Step 2 (Baseline)",
    "Step 3 (Modeling)",
    "Step 4 (Validation/Score optimization)"
  ]
}}
"""
        response = model.generate_content(prompt)
        text = response.text.strip()
        
        # Clean any markdown if the model outputted it despite instructions
        if text.startswith("```json"):
            text = text[7:]
        if text.endswith("```"):
            text = text[:-3]
        text = text.strip()
        
        return json.loads(text)
    except Exception as e:
        print(f"Gemini API cataloging failed ({e}). Falling back to mock catalog.")
        return mock_llm_catalog(metadata, github_info)

def main():
    print("="*60)
    print("HEALTH DATA SCIENCE GAME - CHALLENGE SCRAPER PROTOTYPE TEST RUN")
    print("="*60)
    
    # 1. Look for API Key
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        api_key = os.environ.get("GOOGLE_API_KEY")
        
    if api_key:
        print("✔ Found Gemini API Key in environment.")
    else:
        print("⚠ Gemini API Key not found in environment variables.")
        print("  Running in MOCK mode for LLM cataloging. (Scraping and GitHub check are still LIVE)")
        print("  To run with real Gemini, set GEMINI_API_KEY in your shell.")
        print("-" * 60)
        
    # 2. Discover/Search for health challenges
    slugs = search_ddg_challenges("medical")
    
    # Slice to first 3 to prevent rate limits
    slugs_to_test = slugs[:3]
    print(f"\nProcessing first {len(slugs_to_test)} challenges for cataloging...")
    
    catalog = []
    
    for slug in slugs_to_test:
        # Fetch Kaggle Info
        meta = fetch_kaggle_metadata(slug)
        if not meta:
            continue
            
        # Verify Github Solutions
        git_verify = verify_github_solutions(slug)
        
        # Catalog domain, skills, and steps
        if api_key:
            analysis = catalog_with_gemini(api_key, meta, git_verify)
        else:
            analysis = mock_llm_catalog(meta, git_verify)
            
        # Merge all data
        challenge_entry = {
            "metadata": meta,
            "solutions_verification": git_verify,
            "catalog_details": analysis
        }
        
        catalog.append(challenge_entry)
        
        # Sleep to respect rate limits
        time.sleep(2)
        
    # 3. Output results
    output_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scraped_challenges_catalog.json")
    with open(output_file, "w") as f:
        json.dump(catalog, f, indent=2)
        
    print("\n" + "="*60)
    print("PROTOTYPE RUN COMPLETE!")
    print(f"Catalog saved to local file: {output_file}")
    print("="*60)
    
    # Print sample of first entry
    if catalog:
        sample = catalog[0]
        print(f"\nSAMPLE CHALLENGE ENTRY:")
        print(f"Title: {sample['metadata']['title']}")
        print(f"URL: {sample['metadata']['url']}")
        print(f"GitHub Solutions Found: {sample['solutions_verification']['repos_count']}")
        print(f"Medical Domain: {sample['catalog_details']['medical_domain']}")
        print(f"Clinical Relevance: {sample['catalog_details']['clinical_relevance']}")
        print(f"Required Skills: {sample['catalog_details']['skills_required']}")
        print(f"Journey Steps:")
        for step in sample['catalog_details']['suggested_journey_steps']:
            print(f"  - {step}")

if __name__ == "__main__":
    main()
