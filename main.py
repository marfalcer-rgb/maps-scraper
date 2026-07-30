import os
from flask import Flask, jsonify, request
import requests

app = Flask(__name__)

@app.route('/scan', methods=['GET'])
def scan_businesses():
    city = request.args.get('city', 'Dallas')
    industry = request.args.get('industry', 'plumber')
    
    # Overpass API query to find businesses by industry and city
    overpass_url = "http://overpass-api.de"
    overpass_query = f"""
    [out:json][timeout:25];
    area[name="{city}"]->.searchArea;
    (
      node["craft"="{industry}"](area.searchArea);
      way["craft"="{industry}"](area.searchArea);
      node["amenity"="{industry}"](area.searchArea);
      way["amenity"="{industry}"](area.searchArea);
      node["shop"="{industry}"](area.searchArea);
      way["shop"="{industry}"](area.searchArea);
    );
    out body;
    """
    
    response = requests.post(overpass_url, data={'data': overpass_query})
    if response.status_code != 200:
        return jsonify({"error": "Failed to fetch data from OpenStreetMap"}), 500
        
    data = response.json()
    leads = []
    
    for element in data.get('elements', []):
        tags = element.get('tags', {})
        website = tags.get('website') or tags.get('contact:website')
        
        # Only collect businesses that do NOT have a website listed
        if not website:
            leads.append({
                "name": tags.get('name', 'Unknown Business'),
                "phone": tags.get('phone') or tags.get('contact:phone') or "No Phone",
                "address": tags.get('addr:street', '') + ' ' + tags.get('addr:housenumber', ''),
                "city": city,
                "industry": industry
            })
            
    return jsonify({"leads": leads, "total_found": len(leads)})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
