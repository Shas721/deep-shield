import os
import json
from datetime import datetime
import pandas as pd

# ReportLab imports
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def export_history_to_pdf(df, output_path):
    """
    Exports a pandas DataFrame of prediction history into a professional ReportLab PDF report.
    """
    doc = SimpleDocTemplate(
        output_path, 
        pagesize=letter,
        rightMargin=40, 
        leftMargin=40, 
        topMargin=54, 
        bottomMargin=36
    )
    story = []
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=colors.HexColor('#0F172A'),
        spaceAfter=10
    )
    
    meta_style = ParagraphStyle(
        'DocMeta',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=12,
        textColor=colors.HexColor('#64748B'),
        spaceAfter=20
    )
    
    header_style = ParagraphStyle(
        'DocHeader',
        parent=styles['Heading3'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=colors.HexColor('#1E3A8A'),
        spaceAfter=8
    )
    
    cell_header_style = ParagraphStyle(
        'CellHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9,
        leading=11,
        textColor=colors.white
    )
    
    cell_body_style = ParagraphStyle(
        'CellBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8,
        leading=10,
        textColor=colors.HexColor('#334155')
    )

    story.append(Paragraph("DEEPSHIELD AI - ACTIVITY FORENSIC AUDIT", title_style))
    curr_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    story.append(Paragraph(f"<b>Audit Date:</b> {curr_time}  |  <b>Scope:</b> Local Machine Screen Logs", meta_style))
    story.append(Spacer(1, 10))
    
    total_scans = len(df)
    total_fake = len(df[df['verdict'].str.lower() == 'fake'])
    total_real = len(df[df['verdict'].str.lower() == 'real'])
    fake_ratio = (total_fake / total_scans * 100) if total_scans > 0 else 0
    
    stats_data = [
        [
            Paragraph(f"<b>Total Screen Frames Analyzed:</b> {total_scans}", cell_body_style),
            Paragraph(f"<b>Authentic Faces Detected:</b> {total_real}", cell_body_style)
        ],
        [
            Paragraph(f"<b>AI/Deepfake Manipulations Logged:</b> {total_fake}", cell_body_style),
            Paragraph(f"<b>Deepfake Ratio:</b> {fake_ratio:.2f}%", cell_body_style)
        ]
    ]
    
    stats_table = Table(stats_data, colWidths=[260, 260])
    stats_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F8FAFC')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#E2E8F0')),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 10),
    ]))
    
    story.append(Paragraph("Summary Diagnostics", header_style))
    story.append(stats_table)
    story.append(Spacer(1, 20))
    
    story.append(Paragraph("Recent Detection Event Logs", header_style))
    
    table_data = [
        [
            Paragraph("Case ID", cell_header_style),
            Paragraph("Timestamp", cell_header_style),
            Paragraph("Application", cell_header_style),
            Paragraph("Verdict", cell_header_style),
            Paragraph("Confidence", cell_header_style),
            Paragraph("Trust Score", cell_header_style)
        ]
    ]
    
    df_preview = df.head(50)
    for idx, row in df_preview.iterrows():
        verdict = str(row['verdict']).upper()
        verdict_color = '#EF4444' if verdict == 'FAKE' else '#10B981'
        
        row_verdict_style = ParagraphStyle(
            f'Verdict_{idx}',
            parent=cell_body_style,
            fontName='Helvetica-Bold',
            textColor=colors.HexColor(verdict_color)
        )
        
        table_data.append([
            Paragraph(str(row['case_id']), cell_body_style),
            Paragraph(str(row['timestamp']), cell_body_style),
            Paragraph(str(row['app_name']), cell_body_style),
            Paragraph(verdict, row_verdict_style),
            Paragraph(f"{row['confidence']:.1f}%", cell_body_style),
            Paragraph(f"{row['trust_score']}/100", cell_body_style)
        ])
        
    history_table = Table(table_data, colWidths=[90, 110, 150, 60, 65, 65])
    history_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1E3A8A')),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F8FAFC')]),
    ]))
    
    story.append(history_table)
    doc.build(story)

def export_case_to_pdf(row, output_path):
    """
    Exports a detailed individual Case Evidence File with side-by-side images.
    """
    doc = SimpleDocTemplate(
        output_path, 
        pagesize=letter,
        rightMargin=45, 
        leftMargin=45, 
        topMargin=45, 
        bottomMargin=36
    )
    story = []
    styles = getSampleStyleSheet()
    
    # Custom Styles
    title_style = ParagraphStyle(
        'CaseTitle',
        fontName='Helvetica-Bold',
        fontSize=22,
        leading=26,
        textColor=colors.HexColor('#991B1B') if str(row['verdict']).lower() == 'fake' else colors.HexColor('#065F46'),
        spaceAfter=5
    )
    
    meta_style = ParagraphStyle(
        'CaseMeta',
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=colors.HexColor('#475569'),
        spaceAfter=15
    )
    
    section_title_style = ParagraphStyle(
        'SectionTitle',
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=15,
        textColor=colors.HexColor('#0F172A'),
        spaceAfter=8,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'CaseBody',
        fontName='Helvetica',
        fontSize=9.5,
        leading=14,
        textColor=colors.HexColor('#334155'),
        spaceAfter=6
    )
    
    check_style = ParagraphStyle(
        'CheckText',
        fontName='Helvetica',
        fontSize=9.5,
        leading=14,
        textColor=colors.HexColor('#1E293B')
    )

    # 1. Header Block
    story.append(Paragraph(f"🛡️ DEEPSHIELD AI - CASE EVIDENCE REPORT", ParagraphStyle('Sub', fontName='Helvetica-Bold', fontSize=10, textColor=colors.HexColor('#1E3A8A'), spaceAfter=5)))
    story.append(Paragraph(f"Evidence File: {row['case_id']}", title_style))
    story.append(Paragraph(f"<b>Timestamp:</b> {row['timestamp']}  |  <b>Logged App target:</b> {row['app_name']}", meta_style))
    
    # 2. Main Parameters Table
    story.append(Paragraph("Incident Specifications", section_title_style))
    
    verdict_desc = "AI-Generated Face Detected" if str(row['verdict']).lower() == 'fake' else "Authentic Face Detected"
    param_data = [
        [Paragraph("<b>Verdict Classification</b>", body_style), Paragraph(str(row['verdict']).upper(), body_style)],
        [Paragraph("<b>Deepfake Confidence</b>", body_style), Paragraph(f"{row['confidence']:.2f}%", body_style)],
        [Paragraph("<b>Overall Trust Score</b>", body_style), Paragraph(f"<b>{row['trust_score']}/100</b>", body_style)],
        [Paragraph("<b>Target Window Title</b>", body_style), Paragraph(str(row['window_title']), body_style)],
        [Paragraph("<b>Inference Processing Latency</b>", body_style), Paragraph(f"{row['processing_time']:.4f} seconds", body_style)]
    ]
    
    param_table = Table(param_data, colWidths=[180, 340])
    param_table.setStyle(TableStyle([
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#CBD5E1')),
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F8FAFC')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(param_table)
    story.append(Spacer(1, 15))
    
    # 3. Trust Score Checklist
    story.append(Paragraph("AI Forensic Checklist & Explanations", section_title_style))
    
    # Parse Checks JSON
    checks = {}
    try:
        checks = json.loads(row['checks_json'])
    except Exception:
        pass
        
    def get_symbol(val):
        return Paragraph("<font color='#10B981'><b>✔</b></font>", check_style) if val else Paragraph("<font color='#EF4444'><b>⚠</b></font>", check_style)
        
    checks_data = [
        [get_symbol(checks.get('natural_face', True)), Paragraph("Face appears structurally natural (low AI probability metrics)", check_style)],
        [get_symbol(checks.get('lighting_consistent', True)), Paragraph("Lighting vectors and shadows across face align consistently", check_style)],
        [get_symbol(checks.get('texture_natural', True)), Paragraph("Skin textures demonstrate fine granular resolution without GAN smoothing", check_style)],
        [get_symbol(checks.get('eye_consistent', True)), Paragraph("Eye alignment and corneal reflection vectors show optical symmetry", check_style)],
        [get_symbol(checks.get('blending_natural', True)), Paragraph("Hair and facial boundaries do not contain high-frequency blending artifacts", check_style)],
        [get_symbol(checks.get('compression_minimal', True)), Paragraph("JPEG blockiness and double-quantization compression anomalies are absent", check_style)]
    ]
    
    checks_table = Table(checks_data, colWidths=[25, 495])
    checks_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(checks_table)
    story.append(Spacer(1, 15))
    
    # 4. Evidence Images
    story.append(Paragraph("Facial Forensic Visual Evidence", section_title_style))
    
    # Locate face and heatmap paths
    scr_dir = row['screenshot_path']
    face_img_flow = None
    heat_img_flow = None
    
    if scr_dir:
        abs_scr_dir = os.path.join(BASE_DIR, scr_dir)
        face_path = os.path.join(abs_scr_dir, 'face.png')
        heat_path = os.path.join(abs_scr_dir, 'heatmap.png')
        
        # Verify they exist
        if os.path.exists(face_path):
            face_img_flow = RLImage(face_path, width=160, height=160)
        if os.path.exists(heat_path):
            heat_img_flow = RLImage(heat_path, width=160, height=160)
            
    if face_img_flow and heat_img_flow:
        img_table_data = [
            [face_img_flow, heat_img_flow],
            [Paragraph("<b>Original Cropped Face</b>", check_style), Paragraph("<b>Grad-CAM Explainability Heatmap</b>", check_style)]
        ]
        img_table = Table(img_table_data, colWidths=[260, 260])
        img_table.setStyle(TableStyle([
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ]))
        story.append(img_table)
    else:
        story.append(Paragraph("<i>Visual screenshot evidence not logged or deleted due to retention schedules.</i>", body_style))
        
    story.append(Spacer(1, 15))
    
    # 5. Case Notes/Recommendations
    story.append(Paragraph("Forensic Recommendation Notes", section_title_style))
    
    rec_text = ""
    if str(row['verdict']).lower() == 'fake':
        rec_text = ("The subject face has been flagged with significant frequency and spatial discrepancies, particularly highlighted "
                    "in red/yellow in the Grad-CAM heatmap. Asymmetry in corneal light vectors and soft boundaries in texture maps "
                    "suggest artificial image synthesis (GAN or Diffusion generation). Proceed with standard deepfake containment workflows.")
    else:
        rec_text = ("The subject face demonstrate normal biological geometric alignment, skin texture maps, and illumination gradients. "
                    "DeepShield recommends this face is likely authentic. No further forensic analysis is required at this time.")
                    
    story.append(Paragraph(rec_text, body_style))
    story.append(Spacer(1, 20))
    
    # Footer Disclaimer
    disclaimer_style = ParagraphStyle(
        'DocDisclaimer',
        fontName='Helvetica-Oblique',
        fontSize=8,
        leading=11,
        textColor=colors.HexColor('#94A3B8')
    )
    story.append(Paragraph(
        "<b>Disclaimer:</b> DeepShield AI logs screen-derived face profiles locally. "
        "All calculations occur on-device. Statistics and parameters logged reflect "
        "active window structures at sample intervals.", 
        disclaimer_style
    ))
    
    doc.build(story)
