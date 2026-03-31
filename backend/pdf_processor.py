import fitz
import re
import io

def extract_inspection_data(file_bytes):
    data = {
        "metadata": {},
        "impacted_areas": [],
        "images": {}
    }
    
    seen_xrefs = set()
    try:
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        if len(doc) > 0:
            page1_text = doc[0].get_text()
            if page1_text:
                for line in page1_text.split('\n'):
                    if ':' in line:
                        parts = line.split(':', 1)
                        if len(parts) == 2:
                            data["metadata"][parts[0].strip()] = parts[1].strip()

        for page_num in range(1, len(doc)):
            page = doc[page_num]
            text = page.get_text()
            if text: data["impacted_areas"].append({"raw_text": text})
            
            image_list = page.get_images(full=True)
            for img_index, img in enumerate(image_list):
                xref = img[0]
                if xref in seen_xrefs:
                    continue
                seen_xrefs.add(xref)
                
                base_image = doc.extract_image(xref)
                
                # EXTREMELY IMPORTANT: Filter out vector icons, logos, and UI masks.
                # Only real camera photographs will exceed a 350x300 pixel resolution boundary in typical documents.
                if base_image["width"] < 350 or base_image["height"] < 300:
                    continue
                    
                image_bytes = base_image["image"]
                ext = base_image["ext"]
                key = f"inspection_p{page_num}_img{img_index}.{ext}"
                data["images"][key] = image_bytes
                
                # We log the ID into the LLM context so it knows what physical photos exist
                data["impacted_areas"].append({"physical_photo_available": key})
    except Exception as e:
        print(f"Failed extracting inspection data natively: {e}")
    finally:
        if 'doc' in locals():
            doc.close()
        
    return data
def extract_thermal_data(file_bytes):
    thermal_data = {"images": {}, "metadata": []}
    seen_xrefs = set()
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    
    try:
        for page_num in range(len(doc)):
            page = doc[page_num]
            text = page.get_text()
            
            img_id_match = re.search(r"(RB\d{5}X\.JPG)", text, re.IGNORECASE)
            hotspot_match = re.search(r"Hotspot\s*:\s*([0-9.]+\s*°[CF])", text, re.IGNORECASE)
            coldspot_match = re.search(r"Coldspot\s*:\s*([0-9.]+\s*°[CF])", text, re.IGNORECASE)
            
            img_id = img_id_match.group(1).strip() if img_id_match else f"unknown_image_p{page_num}"
            hotspot = hotspot_match.group(1).strip() if hotspot_match else "N/A"
            coldspot = coldspot_match.group(1).strip() if coldspot_match else "N/A"
            
            thermal_data["metadata"].append({
                "image_id": img_id,
                "hotspot": hotspot,
                "coldspot": coldspot,
                "page_num": page_num
            })
            
            image_list = page.get_images(full=True)
            for img_index, img in enumerate(image_list):
                xref = img[0]
                if xref in seen_xrefs:
                    continue
                seen_xrefs.add(xref)
                
                base_image = doc.extract_image(xref)
                
                # Filter standard logos
                if base_image["width"] < 350 or base_image["height"] < 300:
                    continue
                    
                image_bytes = base_image["image"]
                ext = base_image["ext"]
                key = img_id if img_id_match else f"page_{page_num}_img_{img_index}.{ext}"
                thermal_data["images"][key] = image_bytes

    finally:
        if 'doc' in locals():
            doc.close()

    return thermal_data
