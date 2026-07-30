"""
Generates sample_complaint_zenith.pdf - a realistic customer complaint intake
report used to demonstrate the AIVOA Copilot document-extraction tool.

Run with:  python generate_sample_pdf.py
"""
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

OUT_PATH = Path(__file__).parent / "sample_complaint_zenith.pdf"

styles = getSampleStyleSheet()
navy = colors.HexColor("#1E2A4A")
grey = colors.HexColor("#5B6472")

title_style = ParagraphStyle(
    "TitleCustom", parent=styles["Heading1"], textColor=navy, fontSize=17, spaceAfter=2
)
subtitle_style = ParagraphStyle(
    "SubtitleCustom", parent=styles["Normal"], textColor=grey, fontSize=9, spaceAfter=10
)
section_style = ParagraphStyle(
    "SectionCustom",
    parent=styles["Heading3"],
    textColor=navy,
    fontSize=11,
    spaceBefore=14,
    spaceAfter=6,
)
body_style = ParagraphStyle("BodyCustom", parent=styles["Normal"], fontSize=10, leading=14)
label_style = ParagraphStyle("LabelCustom", parent=styles["Normal"], fontSize=9, textColor=grey)

doc = SimpleDocTemplate(
    str(OUT_PATH),
    pagesize=A4,
    topMargin=20 * mm,
    bottomMargin=20 * mm,
    leftMargin=20 * mm,
    rightMargin=20 * mm,
)

story = []

story.append(Paragraph("ZENITH LIFE SCIENCES PVT. LTD.", title_style))
story.append(Paragraph("Quality Assurance Department &nbsp;|&nbsp; Customer Complaint Intake Report", subtitle_style))
story.append(HRFlowable(width="100%", thickness=1, color=navy))
story.append(Spacer(1, 10))

meta_table = Table(
    [
        ["Complaint Reference", "CC-2026-00154", "Date Received", "24-Jul-2026"],
        ["Received Via", "Email", "Logged By", "QA Duty Officer"],
    ],
    colWidths=[95, 140, 85, 140],
)
meta_table.setStyle(
    TableStyle(
        [
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("TEXTCOLOR", (0, 0), (0, -1), grey),
            ("TEXTCOLOR", (2, 0), (2, -1), grey),
            ("FONTNAME", (1, 0), (1, -1), "Helvetica-Bold"),
            ("FONTNAME", (3, 0), (3, -1), "Helvetica-Bold"),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 2),
        ]
    )
)
story.append(meta_table)

story.append(Paragraph("1. Complainant Details", section_style))
story.append(
    Paragraph(
        "<b>Company:</b> ABC Formulations Ltd.<br/>"
        "<b>Contact Person:</b> Mr. Ravi Menon, Manager - Incoming Quality Control<br/>"
        "<b>Contact Email:</b> [email protected]<br/>"
        "<b>Address:</b> Plot 14, Industrial Estate Phase II, Baddi, Himachal Pradesh, India",
        body_style,
    )
)

story.append(Paragraph("2. Product &amp; Batch Details", section_style))
product_table = Table(
    [
        ["Product Name", "Metformin Hydrochloride API"],
        ["Product Strength / Grade", "IP/BP"],
        ["Batch / Lot Number (as per COA)", "MFH260712A"],
        ["Manufacturing Date", "25 June 2026"],
        ["Expiry Date", "Not stated on Certificate of Analysis"],
        ["Quantity Supplied", "50 kg (2 HDPE Drums, 25 kg each)"],
    ],
    colWidths=[200, 260],
)
product_table.setStyle(
    TableStyle(
        [
            ("FONTSIZE", (0, 0), (-1, -1), 9.5),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("TEXTCOLOR", (0, 0), (0, -1), grey),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("LINEBELOW", (0, 0), (-1, -2), 0.5, colors.HexColor("#E5E7EB")),
        ]
    )
)
story.append(product_table)

story.append(Paragraph("3. Nature of Complaint", section_style))
story.append(
    Paragraph(
        "During incoming quality control inspection at ABC Formulations Ltd., dark brown particulate "
        "foreign matter was observed floating on the surface of the material after opening the first of two "
        "HDPE drums (Drum 1 of 2) received under the above batch. The second drum was not yet opened at the "
        "time of reporting. The customer has quarantined both drums and is requesting an immediate "
        "investigation into the root cause, along with replacement of the affected batch.",
        body_style,
    )
)

story.append(Paragraph("4. Additional Notes from Customer Email", section_style))
story.append(
    Paragraph(
        "\u201cWe are placing this batch on hold at our warehouse. Please treat this as urgent since our "
        "production schedule for the finished Metformin tablets is dependent on this API. Kindly confirm the "
        "corrective action and expected timeline for a replacement batch.\u201d \u2014 R. Menon, ABC Formulations Ltd.",
        body_style,
    )
)

story.append(Spacer(1, 16))
story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#E5E7EB")))
story.append(Spacer(1, 6))
story.append(
    Paragraph(
        "This document was generated for demonstration purposes as part of the AIVOA Copilot "
        "document-extraction workflow.",
        label_style,
    )
)

doc.build(story)
print(f"Wrote {OUT_PATH}")
