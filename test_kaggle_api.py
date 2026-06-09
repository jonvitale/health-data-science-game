import os
import sys
import json

# Setup paths
workspace_dir = os.path.dirname(os.path.abspath(__file__))
token_path = os.path.join(workspace_dir, "access_token")
creds_path = os.path.join(workspace_dir, "kaggle.json")

# Try to load KAGGLE_API_TOKEN from the local access_token file
if os.path.exists(token_path):
    with open(token_path, "r") as f:
        token = f.read().strip()
    if token:
        os.environ['KAGGLE_API_TOKEN'] = token
        print(f"✔ Local 'access_token' found. Setting KAGGLE_API_TOKEN environment variable.")
elif os.path.exists(creds_path):
    os.environ['KAGGLE_CONFIG_DIR'] = workspace_dir
    print(f"✔ Local 'kaggle.json' credentials found.")

def main():
    print("=" * 60)
    print("KAGGLE OFFICIAL API INTEGRATION - TEST RUN (MODE B)")
    print("=" * 60)

    # Initialize Kaggle API
    print("Initializing Kaggle API client and authenticating...")
    try:
        from kaggle.api.kaggle_api_extended import KaggleApi
        api = KaggleApi()
        api.authenticate()
        print("✔ Authentication successful!")
    except Exception as e:
        print(f"❌ API Authentication failed: {e}")
        print("Please ensure your access_token file is correct or kaggle.json exists.")
        sys.exit(1)

    # 1. Search for competitions
    try:
        search_query = "health"
        print(f"\nListing competitions matching query: '{search_query}'...")
        comp_response = api.competitions_list(search=search_query)
        competitions = comp_response.competitions if hasattr(comp_response, 'competitions') else comp_response
        
        if not competitions:
            print("No matching competitions found.")
        else:
            print(f"Found {len(competitions)} competitions (Top 5):")
            for comp in competitions[:5]:
                print("-" * 50)
                print(f"Title: {comp.title}")
                print(f"URL: {comp.url}")
                print(f"Category: {comp.category}")
                print(f"Reward: {comp.reward}")
                print(f"Deadline: {comp.deadline}")
    except Exception as e:
        print(f"❌ Error listing competitions: {e}")

    # 2. Search for datasets
    try:
        print(f"\nListing datasets matching query: 'medical'...")
        datasets = api.dataset_list(search="medical")
        if not datasets:
            print("No matching datasets found.")
        else:
            print(f"Found {len(datasets)} datasets (Top 3):")
            for ds in datasets[:3]:
                print("-" * 50)
                print(f"Title: {ds.title}")
                print(f"Ref: {ds.ref}")
                print(f"Downloads: {ds.download_count if hasattr(ds, 'download_count') else 'N/A'}")
                print(f"Size (Bytes): {ds.total_bytes if hasattr(ds, 'total_bytes') else 'N/A'}")
    except Exception as e:
        print(f"❌ Error listing datasets: {e}")

    print("\n" + "=" * 60)
    print("TEST RUN COMPLETE!")
    print("=" * 60)

if __name__ == "__main__":
    main()
