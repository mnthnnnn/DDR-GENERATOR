import google.generativeai as genai
import json

def generate_ai_summary(inspection_data, thermal_data, api_key):
    genai.configure(api_key=api_key)
    genai.configure(api_key=api_key)
    
    prompt = f"""
    You are an Expert Corporate AI Engineer for UrbanRoof. Given:
    
    RAW INSPECTION REPORT DATA:
    {json.dumps({k: v for k, v in inspection_data.items() if k != "images"})}
    
    THERMAL METADATA:
    {json.dumps(thermal_data.get("metadata", []))}
    
    Instructions:
    1. Logical / Fuzzy Merging: Pair the physical observations from the Inspection document with the corresponding thermal image metadata. If an exact match isn't found, look for keyword substrings. Both Thermal Images and Physical Inspection photos ("physical_photo_available") are provided in the data. Match them up logically to their areas.
    2. Executive Summary: Write a 2-3 paragraph professional "Section 3.1.1 Summary" covering the general health, major areas of leakage, and critical architectural flaws observed based on the data.
    3. Structural Matrix: For each area, summarize the positive side (interior) and negative side (exterior) inputs logically. 
    4. Transformation & Context Addition: Rewrite technical jargon into simple, client-friendly explanations (e.g., explaining exactly how 'Tile grout gaps' allows water to enter and cause dampness).  
    5. Actionable Therapies: Provide a list of recommended treatments (e.g., Grouting, Plumbing, Plaster rework) logically deduced from the flaws.
    6. Missing Data Rule: If absolutely no fuzzy keys link a scan or photo to the area, output exactly: "Not Available".
    7. CRITICAL SPEED RULE: Output JSON with ultra-concise text. Limit ALL sentences in descriptions, matrices, and summaries to a MAXIMUM of 1 sentence (15 words max). This brutally short constraint guarantees sub-10 second execution bandwidth.
    8. NO DUPLICATES: Every impacted area MUST represent a completely unique site component. Therefore, YOU MUST map a completely UNIQUE string for `inspection_photo_reference` and `thermal_image_id`. Do NOT copy-paste the exact same image into multiple areas!
    
    Respond in STRICT JSON formatted exactly as:
    {{
        "executive_summary": "Professional summary paragraph...",
        "suggested_therapies": [
            {{
                "title": "BATHROOM GROUTING",
                "description": "Clean the surface..."
            }}
        ],
        "final_report": [
            {{
                "impacted_area": "Area Name",
                "negative_side_inputs": "Description of exterior/source flaws...",
                "positive_side_inputs": "Description of interior damage...",
                "client_friendly_summary": "Simplified text...",
                "inspection_photo_reference": "inspection_p0_img0.png / Not Available",
                "thermal_image_id": "RB02380X.JPG / Not Available",
                "thermal_hotspot": "28.8C / N/A",
                "thermal_coldspot": "21.4C / N/A",
                "image_caption": "IMAGE: DAMPNESS OBSERVED AT [AREA]"
            }}
        ]
    }}
    """
    
    fallback_chain = [
        'gemini-2.5-flash-lite',
        'gemini-2.5-pro',
        'gemini-flash-lite-latest',
        'gemini-flash-latest',
        'gemini-2.5-flash'
    ]
    
    for model_name in fallback_chain:
        try:
            print(f"Attempting generation with {model_name}...")
            model = genai.GenerativeModel(model_name, generation_config={"response_mime_type": "application/json"})
            response = model.generate_content(prompt)
            raw_text = response.text.strip()
            return json.loads(raw_text)
        except Exception as e:
            err_msg = str(e)
            if "429" in err_msg or "403" in err_msg or "404" in err_msg or "Quota" in err_msg:
                print(f"Skipping {model_name} due to Quota/API limits...")
                continue
            print("JSON parse failed. Returning fallback.", e)
            return {"final_report": [{"impacted_area": "Error", "client_friendly_summary": "Parse failed", "inspection_photo_reference": "Image/Thermal Evidence: Not Available", "thermal_image_id": "Image/Thermal Evidence: Not Available", "conflicts_noted": "N/A"}]}
            
    # If all models fail
    raise Exception("All available Gemini AI models rejected the request due to rigorous Free Tier API Quota depletion. Please create a fresh Google API Key from Google AI Studio.")
