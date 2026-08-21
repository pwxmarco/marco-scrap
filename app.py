from flask import Flask, jsonify, request
import requests
import re

app = Flask(__name__)

# Aapki cookies aur headers ek jagah set kar diye hain
COOKIES = {
    "session_expiry": "1787327106669",
    "session": ".eJwFwVFzQzAAAOD_kuftjlNU35igZNNVNseLcxZkJSKJtLbbf9_3_YKGEzG3jDAFTkps5AkI2UgiJV0YOAH9qjG8wEP8s0bFoVuKbVmqDyPV9udgWr2VJHvpO7IalyAu0DrNKPR62tmcp3VZFf04G_mRNsS6tKvKEF-dlzezqesK0vZ5k0EooZ-c3RziTXGCWcSDaIjxLhCit8HR-orwHhqTZ9-_O4HG0bhrN048812tikVmZiU2Kx5-1gmcR2nbf8EdXm-T2ss2HR8u-PsH6-lOGw.aoe3aw.rIDHkfxWfGleBK0cNNX0Rl7Kj2A"
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36",
    "Referer": "https://rarestudy.in/schedule-details"
}

# Root route - check karne ke liye ki server zinda hai ya nahi
@app.route('/')
def home():
    return jsonify({"status": "Active", "message": "API is running!"})

# Aapka custom Marco API Route
@app.route('/scrap/marco/<batch_id>/<subject_id>/<schedule_id>/master.mdp', methods=['GET'])
def get_master_url(batch_id, subject_id, schedule_id):
    main_url = f"https://rarestudy.in/schedule-details?batchId={batch_id}&subjectId={subject_id}&scheduleId={schedule_id}&tap=video"

    try:
        # Step 1: Fetch MEDIA_TOKEN
        res_main = requests.get(main_url, headers=HEADERS, cookies=COOKIES)
        res_main.raise_for_status()

        token_pattern = r'const\s+MEDIA_TOKEN\s*=\s*["\']([^"\']+)["\']'
        match = re.search(token_pattern, res_main.text)

        if not match:
            return jsonify({"status": "error", "message": "MEDIA_TOKEN not found. Cookies might be expired."}), 404

        token = match.group(1)
        
        # Step 2: Fetch Video Data
        api_url = f"https://rarestudy.in/v1/videos/video-url-details?mediaToken={token}&videoContainerType=DASH"
        res_api = requests.get(api_url, headers=HEADERS, cookies=COOKIES)
        res_api.raise_for_status()
        
        json_data = res_api.json()
        
        if "data" in json_data and "url" in json_data["data"]:
            final_url = json_data["data"]["url"]
            keys = json_data["data"].get("keys") or json_data["data"].get("clearKeys")
            
            # Response me JSON output
            return jsonify({
                "status": "success",
                "stream_url": final_url,
                "drm_keys": keys
            })
        else:
            return jsonify({"status": "error", "message": "URL not found in API response"}), 400

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    # Ye line local testing ke liye hai
    app.run(host='0.0.0.0', port=5000, debug=True)
