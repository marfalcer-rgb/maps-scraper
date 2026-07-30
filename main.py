import os
from flask import Flask, jsonify, request
import requests

app = Flask(__name__)

@app.route('/scan', methods=['GET'])
def scan_businesses():
    city = request.args.get('city', 'Dallas')
    industry = request.args.get('industry', 'plumber')
    
    overpass_url = "https://overpass-api.de"
    
    # Cleaned query specifically optimized for public business tagging
    overpass_query = f"""
    [out:json][timeout:30];
    area[name="{city}"]->.searchArea;
    (
      node["amenity"](area.searchArea);
      way["amenity"](area.searchArea);
      node["shop"](area.searchArea);
      way["shop"](area.searchArea);
      node["craft"](area.searchArea);
      way["craft"](area.searchArea);
    );
    out body;
    """
    
    try:
        response = requests.post(overpass_url, data={'data': overpass_query}, timeout=25)
        if response.status_code != 200:
            return jsonify({"error": f"Map database replied with error code {response.status_code}"}), 500
            
        data = response.json()
        leads = []
        
        for element in data.get('elements', []):
            tags = element.get('tags', {})
            name = tags.get('name')
            
            # Match the industry type safely in lowercase
            amenity = tags.get('amenity', '').lower()
            shop = tags.get('shop', '').lower()
            craft = tags.get('craft', '').lower()
            
            if name and (industry.lower() in amenity or industry.lower() in shop or industry.lower() in craft):
                website = tags.get('website') or tags.get('contact:website')
                
                if not website:
                    leads.append({
                        "name": name,
                        "phone": tags.get('phone') or tags.get('contact:phone') or "No Phone Available",
                        "address": tags.get('addr:street', 'No Street listed'),
                        "city": city,
                        "industry": industry
                    })
                    
        return jsonify({"leads": leads, "total_found_without_website": len(leads)})
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)

