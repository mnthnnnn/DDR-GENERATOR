from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
import os
from dotenv import load_dotenv

from pdf_processor import extract_inspection_data, extract_thermal_data
from ai_logic import generate_ai_summary
from report_generator import generate_pdf_report

# Dotenv loaded dynamically in routes
app = FastAPI(title="DDR Generator SaaS API")

# Essential configuration allowing frontend port interactions
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Next.js client origin wildcard for dev iteration
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/api/generate-ddr")
async def generate_ddr(
    inspection_file: UploadFile = File(...),
    thermal_file: UploadFile = File(...)
):
    load_dotenv(override=True)
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key or api_key == "YOUR_GEMINI_API_KEY":
        raise HTTPException(
            status_code=500, 
            detail="Google API Key is not configured on the backend server .env file."
        )

    try:
        # Phase 1: Wait for raw buffered bytes from Network
        inspection_bytes = await inspection_file.read()
        thermal_bytes = await thermal_file.read()

        # Phase 2 & 3: Delegate bits to Extractors and Gemini Matrix Processors natively
        import json
        print("Starting inspection extraction...")
        inspection_data = extract_inspection_data(inspection_bytes)
        print(f"Extraction done. Found {len(inspection_data['impacted_areas'])} chunks and {len(inspection_data['images'])} images.")
        thermal_data = extract_thermal_data(thermal_bytes)
        
        print("Calling Gemini API (Flash 2.5)...")
        ai_output = generate_ai_summary(inspection_data, thermal_data, api_key)
        
        print(f"AI Generation returned with {len(ai_output.get('final_report', []))} observation items! Generating PDF...")
        pdf_bytes = generate_pdf_report(ai_output, inspection_data, thermal_data)
        print("PDF Generation complete! Stream ready.")

        # Stream strict direct filetype binary buffer to Next.js Client
        return Response(content=pdf_bytes, media_type="application/pdf")
        
    except Exception as e:
        print(f"Error inside processing pipeline endpoint: {e}")
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")
