import pandas as pd
import json
import requests
import csv
from io import StringIO
from pprint import pprint

def load_dataplatform(username, password, appkey):    
    RDP_version = "/v1"
    base_URL = "https://api.refinitiv.com"
    category_URL = "/auth/oauth2"
    endpoint_URL = "/token"
    news_category_URL = "/data/news/v1"
    newsmeta_endpoint_URL = "/metadata"
    CLIENT_SECRET = ""
    SCOPE = "trapi"
    concept_dict = {}
    TOKEN_ENDPOINT = base_URL + category_URL + RDP_version + endpoint_URL
    NEWS_METADATA_ENDPOINT = base_URL + news_category_URL + newsmeta_endpoint_URL
    tData = {
        "username": username,
        "password": password,
        "grant_type": "password",
        "scope": SCOPE,
        "client_id": appkey,
        "takeExclusiveSignOnControl": "true"
        };

    # Make a REST call to get latest access token
    response = requests.post(
        TOKEN_ENDPOINT,
        headers = {
            "Accept": "application/json"
        },
        data = tData,
        
    )
    
    if response.status_code != 200:
        raise Exception("Failed to get access token {0} - {1}".format(response.status_code, response.text));

    access_token =  json.loads(response.text)['access_token']

    response = requests.get(
        NEWS_METADATA_ENDPOINT,
        headers = {
            "Accept":"text/csv",
            "Authorization":"Bearer "+ access_token
        })
    
    reader = csv.DictReader(StringIO(response.content.decode("utf-8")))
    for row in reader:
        concept_dict.update({row['Id']: row['Label']})        
        
    return concept_dict

def load_excel(file_path):
    sheets = pd.read_excel(file_path, sheet_name=None, engine="openpyxl")
 
    # Initialize dictionary
    concept_dict = {}
    for sheet_name, df in sheets.items():
        # Ensure required columns exist
        if sheet_name in ['News Sources', 'Product Codes', 'News Topics']:
            if 'conceptId' in df.columns and 'name' in df.columns:
                # Drop rows with missing values (optional but recommended)
                tmp = df[['conceptId', 'name']].dropna()
        
                # Update dictionary
                concept_dict.update(dict(zip(tmp['conceptId'], tmp['name'])))
   
    return concept_dict

def load(file_path):
    with open(file_path, "r") as f:
        return json.load(f)



   
def save(newscodes_dict, file_path):
    # Save to a file
    with open(file_path, 'w') as f:
        json.dump(newscodes_dict, f, indent=4)
        
"""
def main():
    # Load the Excel file
    newscodes_excel_file = "409397.xlsx"
    newscodoes_json_file = "news_codes.json"

    newscodes_dict = load_newscodes_from_excel(newscodes_excel_file)
    pprint(newscodes_dict)
    save_newscode_to_file(newscodes_dict, newscodoes_json_file)
    
    newscodes_dict = load_newscodes_from_file(newscodoes_json_file)

    pprint(newscodes_dict)


if __name__ == "__main__":
    main()
"""
