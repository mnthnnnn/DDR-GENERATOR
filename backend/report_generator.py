from fpdf import FPDF
import tempfile
import os
import io

class DDRReport(FPDF):
    def header(self):
        self.set_font("helvetica", "B", 12)
        self.cell(0, 10, "UrbanRoof - HEALTH ASSESSMENT REPORT", align="C", new_x="LMARGIN", new_y="NEXT")
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font("helvetica", "I", 8)
        # fpdf2 allows page_no() for pagination 
        self.cell(0, 10, f"Page {self.page_no()}", align="C")

def generate_pdf_report(ai_output, inspection_data, thermal_data):
    toc_map = {}
    
    def build_structure(pdf, is_final=False):
        nonlocal toc_map
        pdf.set_auto_page_break(auto=True, margin=15)
        
        pdf.add_page()
        # TITLE
        pdf.set_font("helvetica", "B", 20)
        pdf.ln(20)
        pdf.cell(0, 10, "DETAILED DIAGNOSIS REPORT", align="C", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(10)
        
        # TOC Page insertion (Will be populated only on final pass)
        pdf.add_page()
        pdf.set_font("helvetica", "B", 16)
        pdf.cell(0, 10, "TABLE OF CONTENTS", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(5)
        if is_final:
            pdf.set_font("helvetica", "", 12)
            for section, p_num in toc_map.items():
                pdf.cell(150, 8, section)
                pdf.cell(20, 8, str(p_num), align="R", new_x="LMARGIN", new_y="NEXT")
        else:
            # Placeholder for calculating TOC page lengths
            pdf.ln(150)
            
        # SECTION 1 
        pdf.add_page()
        toc_map["SECTION 1: INTRODUCTION"] = pdf.page_no()
        pdf.set_font("helvetica", "B", 16)
        pdf.cell(0, 10, "SECTION 1: INTRODUCTION", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("helvetica", "", 10)
        pdf.multi_cell(0, 6, "1.1 BACKGROUND:\nSite investigation was conducted by UrbanRoof to have an initial site investigation and submit a Health Assessment Report based on Visual Inspection.", new_x="LMARGIN", new_y="NEXT")
        pdf.multi_cell(0, 6, "\n1.2 OBJECTIVE OF THE HEALTH ASSESSMENT:\nTo facilitate detection of all possible flaws, problems & occurrences that might exist & analyze cause effects of it. To prioritize the immediate repair & protection measures to be taken.", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(5)
        
        # SECTION 2
        toc_map["SECTION 2: GENERAL INFORMATION"] = pdf.page_no()
        pdf.set_font("helvetica", "B", 14)
        pdf.cell(0, 10, "SECTION 2: GENERAL INFORMATION", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("helvetica", "", 10)
        meta = inspection_data.get("metadata", {})
        if not meta:
            pdf.cell(0, 10, "No general metadata available in documents.", new_x="LMARGIN", new_y="NEXT")
        else:
            for key, val in meta.items():
                pdf.cell(80, 8, f"{key}", border=1)
                pdf.cell(100, 8, f"{val}", border=1, new_x="LMARGIN", new_y="NEXT")
            
        pdf.ln(10)
        
        # SECTION 3
        toc_map["SECTION 3: VISUAL OBSERVATION"] = pdf.page_no()
        pdf.set_font("helvetica", "B", 16)
        pdf.cell(0, 10, "SECTION 3: VISUAL OBSERVATION", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("helvetica", "B", 12)
        pdf.cell(0, 10, "3.1 SUMMARY", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("helvetica", "", 10)
        pdf.multi_cell(0, 6, str(ai_output.get("executive_summary", "Summary unvailable.")), new_x="LMARGIN", new_y="NEXT")
        pdf.ln(5)
        
        report_items = ai_output.get("final_report", [])
        
        for idx, item in enumerate(report_items):
            if pdf.get_y() > 220:
                pdf.add_page()
                
            toc_title = f"3.{idx+2} INPUTS FOR {str(item.get('impacted_area', 'GENERAL')).upper()}"
            toc_map[toc_title] = pdf.page_no()
            
            pdf.set_font("helvetica", "B", 12)
            pdf.cell(0, 10, toc_title, new_x="LMARGIN", new_y="NEXT")
            
            pdf.set_font("helvetica", "B", 10)
            pdf.cell(0, 8, "Negative Side Inputs / Physical Flaws:", new_x="LMARGIN", new_y="NEXT")
            pdf.set_font("helvetica", "", 10)
            pdf.multi_cell(0, 6, str(item.get('negative_side_inputs', "N/A")), new_x="LMARGIN", new_y="NEXT")
            
            pdf.set_font("helvetica", "B", 10)
            pdf.cell(0, 8, "Positive Side Inputs / Thermal Traces:", new_x="LMARGIN", new_y="NEXT")
            pdf.set_font("helvetica", "", 10)
            pdf.multi_cell(0, 6, str(item.get('positive_side_inputs', "N/A")), new_x="LMARGIN", new_y="NEXT")
            
            pdf.set_font("helvetica", "I", 10)
            pdf.multi_cell(0, 6, f"Client Report: {item.get('client_friendly_summary', 'N/A')}", new_x="LMARGIN", new_y="NEXT")
            pdf.ln(5)
            
            # IMAGE PLACEHOLDER OR RENDER
            photo_ref = item.get("inspection_photo_reference", "")
            current_y = pdf.get_y()
            if current_y > 230:
                pdf.add_page()
                current_y = pdf.get_y()
                
            if "Not Available" in photo_ref or photo_ref not in inspection_data.get("images", {}):
                pdf.set_fill_color(220, 220, 220)
                pdf.rect(10, current_y, 190, 30, style="F")
                pdf.set_xy(10, current_y + 10)
                pdf.set_font("helvetica", "B", 12)
                pdf.cell(0, 10, "Physical Inspection Photo: Not Available", align="C", new_x="LMARGIN", new_y="NEXT")
                pdf.set_xy(10, current_y + 35)
                pdf.ln(5)
            else:
                from PIL import Image
                try:
                    img_io = io.BytesIO(inspection_data["images"][photo_ref])
                    with Image.open(img_io) as pil_img:
                        rgb_im = pil_img.convert('RGB')
                        with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp_t:
                            rgb_im.save(tmp_t.name, format="JPEG")
                            tmp_t_path = tmp_t.name
                    pdf.image(tmp_t_path, x=10, y=current_y, w=60)
                    os.unlink(tmp_t_path)
                    pdf.set_xy(10, current_y + 65)
                    pdf.ln(5)
                except Exception as e:
                    pdf.set_font("helvetica", "I", 10)
                    pdf.multi_cell(0, 6, f"[Error rendering physical image: {e}]", new_x="LMARGIN", new_y="NEXT")
                
        # SECTION 4
        pdf.add_page()
        toc_map["SECTION 4: ANALYSIS & SUGGESTIONS"] = pdf.page_no()
        pdf.set_font("helvetica", "B", 16)
        pdf.cell(0, 10, "SECTION 4: ANALYSIS & SUGGESTIONS", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("helvetica", "B", 12)
        pdf.cell(0, 10, "4.1 ACTIONS REQUIRED & SUGGESTED THERAPIES", new_x="LMARGIN", new_y="NEXT")
        
        therapies = ai_output.get("suggested_therapies", [])
        for idx, t in enumerate(therapies):
            if pdf.get_y() > 260:
                pdf.add_page()
            pdf.set_font("helvetica", "B", 10)
            pdf.multi_cell(0, 8, f"4.1.{idx+1} {str(t.get('title', 'Unknown Therapy')).upper()}", new_x="LMARGIN", new_y="NEXT")
            pdf.set_font("helvetica", "", 10)
            pdf.multi_cell(0, 6, str(t.get('description', 'N/A')).upper(), new_x="LMARGIN", new_y="NEXT")
            pdf.ln(5)
            
        # SECTION 5 
        pdf.add_page()
        toc_map["SECTION 5: LIMITATION AND PRECAUTION NOTE"] = pdf.page_no()
        pdf.set_font("helvetica", "B", 16)
        pdf.cell(0, 10, "SECTION 5: LIMITATION AND PRECAUTION NOTE", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(5)
        pdf.set_font("helvetica", "", 9)
        
        legal_p1 = "Information provided in this report is a general overview of the most obvious repairs that may be needed. It is not intended to be an exhaustive list. The ultimate decision of what to repair or replace is the client's."
        legal_p2 = "The inspection is not technically exhaustive (due to reasons such as budget constraints), the property inspection provides the client with a basic overview of the condition of the unit. Further, there are many complex systems in the property that are common element and not within the scope of the inspection. Some conditions noted, such as structural cracks & other signs of settlement indicate a potential problem that the structure of the building, or at least part of it, is overstressed."
        legal_p3 = "THIS IS NOT A CODE COMPLIANCE INSPECTION. The Inspector does NOT try to determine whether or not any aspect of the property complies with any past, present or future codes such as building codes etc. regulations, laws, by laws, ordinances or other regulatory requirements."
        
        pdf.multi_cell(0, 6, legal_p1, align="J", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(3)
        pdf.multi_cell(0, 6, legal_p2, align="J", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(3)
        pdf.multi_cell(0, 6, legal_p3, align="J", new_x="LMARGIN", new_y="NEXT")
        
        # LEGAL DISCLAIMER
        pdf.add_page()
        toc_map["LEGAL DISCLAIMER"] = pdf.page_no()
        pdf.set_font("helvetica", "B", 16)
        pdf.cell(0, 10, "LEGAL DISCLAIMER", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(5)
        pdf.set_font("helvetica", "", 9)
        legal_text2 = (
            "UrbanRoof (Hereinafter 'INSPECTOR') has performed a visual & non-destructive test inspection of the property/structure "
            "and provides the CLIENT with an inspection report giving an opinion of the present condition of the property. "
            "UrbanRoof is not responsible for any incorrect information supplied to us by client, customer, or users. "
            "This report is subject to copy rights held with UrbanRoof Private Limited. No part of this report service may be given, "
            "lent, resold, or disclosed to noncustomers, and used as evidence in the court of the law without written approval."
        )
        pdf.multi_cell(0, 6, legal_text2, align="J", new_x="LMARGIN", new_y="NEXT")
        
        # APPENDIX: IMAGES
        pdf.add_page()
        toc_map["IMAGE APPENDIX: THERMAL REFERENCES"] = pdf.page_no()
        pdf.set_font("helvetica", "B", 16)
        pdf.cell(0, 10, "IMAGE APPENDIX: THERMAL REFERENCES", new_x="LMARGIN", new_y="NEXT")
        
        # Gather images
        all_images_to_print = []
        for item in report_items:
            therm_ref = item.get("thermal_image_id", "")
            if "Not Available" not in therm_ref and therm_ref in thermal_data.get("images", {}):
                cap = item.get("image_caption", "OBSERVED AREA")
                hot = item.get("thermal_hotspot", "N/A")
                cold = item.get("thermal_coldspot", "N/A")
                formatted_caption = f"{cap} | ID: {therm_ref} | Hotspot: {hot} | Coldspot: {cold}"
                all_images_to_print.append({"bytes": thermal_data["images"][therm_ref], "cap": formatted_caption})

        from PIL import Image
        for idx, img_obj in enumerate(all_images_to_print):
            # One per page, 75% width (150mm centered)
            if idx != 0:
                pdf.add_page()
                
            try:
                img_io = io.BytesIO(img_obj["bytes"])
                with Image.open(img_io) as pil_img:
                    rgb_im = pil_img.convert('RGB')
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp_t:
                        rgb_im.save(tmp_t.name, format="JPEG")
                        tmp_t_path = tmp_t.name
                
                pdf.image(tmp_t_path, x=30, y=40, w=150)
                os.unlink(tmp_t_path)
                
                pdf.set_xy(10, 200)
                pdf.set_font("helvetica", "B", 11)
                pdf.multi_cell(0, 6, f"IMAGE {idx+1}: {img_obj['cap']}", align="C", new_x="LMARGIN", new_y="NEXT")
            except Exception as e:
                pdf.set_xy(10, 40)
                pdf.multi_cell(0, 6, f"[Error rendering thermal image index {idx}: {e}]", align="C", new_x="LMARGIN", new_y="NEXT")
                
    # PASS 1
    dummy_pdf = DDRReport()
    build_structure(dummy_pdf, is_final=False)
    
    # PASS 2
    final_pdf = DDRReport()
    build_structure(final_pdf, is_final=True)
            
    return bytes(final_pdf.output())
