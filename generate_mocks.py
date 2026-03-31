from fpdf import FPDF
import io

def create_inspection():
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font('helvetica', 'B', 16)
    pdf.cell(0, 10, 'Inspection Report', align='C', new_x="LMARGIN", new_y="NEXT")
    pdf.set_font('helvetica', '', 12)
    pdf.cell(0, 10, 'Customer Name: John Doe', new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 10, 'Inspection Date: 27.09.2022', new_x="LMARGIN", new_y="NEXT")
    
    # Needs to be on page 3 or later based on our prompt condition `range(2, len(pdf.pages))`
    pdf.add_page()
    pdf.cell(0, 10, 'Filler Table Content - Page 2', new_x="LMARGIN", new_y="NEXT")
    
    pdf.add_page()
    pdf.set_font('helvetica', 'B', 11)
    
    # Create Table headers
    pdf.cell(60, 10, 'Impacted Area', border=1)
    pdf.cell(70, 10, 'Negative side Description', border=1)
    pdf.cell(60, 10, 'Negative side photographs', border=1, new_x="LMARGIN", new_y="NEXT")
    
    # Rows
    pdf.set_font('helvetica', '', 11)
    pdf.cell(60, 10, 'Hall, Bedroom', border=1)
    pdf.cell(70, 10, 'Hall Skirting level Dampness', border=1)
    pdf.cell(60, 10, 'Photo 1', border=1, new_x="LMARGIN", new_y="NEXT")
    
    pdf.output('mock_inspection_report.pdf')

def create_thermal():
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font('helvetica', '', 12)
    pdf.cell(0, 10, 'Thermal image: RB02380X.JPG', new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 10, 'Hotspot: 28.8C', new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 10, 'Coldspot: 23.4C', new_x="LMARGIN", new_y="NEXT")
    
    pdf.output('mock_thermal_images.pdf')

create_inspection()
create_thermal()
print('Generated mock testing templates successfully!')
