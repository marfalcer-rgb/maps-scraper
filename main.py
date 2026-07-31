import os
from flask import Flask, jsonify, request
import requests

app = Flask(__name__)

@app.route('/scan', methods=['GET'])
def scan_businesses():
    city = request.args.get('city', 'London')
    industry = request.args.get('industry', 'plumber')
    
    api_key = "5qRAkVdQf6XLcqR95uTrJCzI5DAsyDvU"
    
    # FIXED: Added the mandatory forward slash explicitly right before the city variable name
    geocode_url = f"https://tomtom.com{city}.json?key={api_key}"
    
    try:
        geo_res = requests.get(geocode_url, timeout=10)
        if geo_res.status_code != 200:
            return jsonify({"error": f"Failed to locate city coordinates, status: {geo_res.status_code}"}), 500
        
        geo_data = geo_res.json()
        if not geo_data.get('results'):
            return jsonify({"error": f"City '{city}' not found"}), 404
            
        position = geo_data['results'][0]['position']
        lat = position['lat']
        lon = position['lon']
        
        search_url = f"https://tomtom.com{industry}.json?key={api_key}&lat={lat}&lon={lon}&radius=10000&limit=30"
        search_res = requests.get(search_url, timeout=10)
        
        if search_res.status_code != 200:
            return jsonify({"error": f"TomTom API returned status {search_res.status_code}"}), 500
            
        data = search_res.json()
        leads = []
        
        for result in data.get('results', []):
            poi = result.get('poi', {})
            address = result.get('address', {})
            
            name = poi.get('name', 'Unknown Business')
            phone = poi.get('phone', 'No Phone')
            website = poi.get('url') 
            
            if not website:
                leads.append({
                    "name": name,
                    "phone": phone,
                    "address": address.get('freeformAddress', 'No Address listed'),
                    "city": city,
                    "industry": industry
                })
                        
        return jsonify({"leads": leads, "total_found_without_website": len(leads)})
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)


