
from io import BytesIO
from xml.sax.saxutils import escape
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable
)


def safe_text(value):
    """Safely format dynamic values for ReportLab paragraphs."""
    if value is None or value == "":
        return "Not available"

    return escape(str(value))


def create_audit_pdf(results):
    """Generate a PDF report containing SEO audit information."""

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=45,
        bottomMargin=45
    )

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="ReportTitle",
        parent=styles["Title"],
        fontSize=22,
        textColor=colors.HexColor("#1e3a8a"),
        alignment=TA_CENTER,
        spaceAfter=10
    ))

    styles.add(ParagraphStyle(
        name="SectionHeading",
        parent=styles["Heading2"],
        fontSize=14,
        textColor=colors.HexColor("#1d4ed8"),
        spaceBefore=14,
        spaceAfter=8
    ))

    styles.add(ParagraphStyle(
        name="SmallText",
        parent=styles["BodyText"],
        fontSize=8,
        leading=11,
        wordWrap="CJK"
    ))

    story = []

    audit = results.get("audit", {})
    seo = results.get("seo_analysis", {})

    website = results.get(
        "website",
        audit.get("url", "Unknown website")
    )

    broken_links = audit.get("broken_internal_links", [])

    # Report title
    story.append(Paragraph(
        "AI MARKETING INTELLIGENCE",
        styles["ReportTitle"]
    ))

    story.append(Paragraph(
        "Website SEO Audit Report",
        styles["Heading1"]
    ))

    story.append(Paragraph(
        f"<b>Website:</b> {safe_text(website)}",
        styles["BodyText"]
    ))

    story.append(Paragraph(
        f"<b>Generated:</b> {datetime.now().strftime('%d-%m-%Y %H:%M')}",
        styles["BodyText"]
    ))

    story.append(Spacer(1, 15))
    story.append(HRFlowable(width="100%", color=colors.lightgrey))
    story.append(Spacer(1, 12))

    # SEO score
    story.append(Paragraph("1. SEO Score", styles["SectionHeading"]))

    score_data = [
        ["SEO Score", "Maximum Score", "HTTP Status"],
        [
            str(seo.get("seo_score", 0)),
            str(seo.get("max_score", 100)),
            str(audit.get("http_status", "N/A"))
        ]
    ]

    score_table = Table(
        score_data,
        colWidths=[170, 170, 170]
    )

    score_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e40af")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#eff6ff")),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 9)
    ]))

    story.append(score_table)

    # Website overview
    story.append(Paragraph(
        "2. Website Audit Overview",
        styles["SectionHeading"]
    ))

    overview_data = [
        ["SEO Metric", "Result"],
        ["Page Title", safe_text(audit.get("title"))],
        ["Title Length", str(audit.get("title_length", 0))],
        ["Meta Description", safe_text(audit.get("meta_description"))],
        ["Meta Description Length", str(audit.get("meta_description_length", 0))],
        ["H1 Headings", str(len(audit.get("h1_headings", [])))],
        ["Internal Links", str(len(audit.get("internal_links", [])))],
        ["External Links", str(len(audit.get("external_links", [])))],
        ["Total Images", str(len(audit.get("images", [])))],
        ["Images Without Alt Text", str(sum(
            1 for image in audit.get("images", [])
            if not image.get("has_alt")
        ))]
    ]

    overview_table = Table(
        overview_data,
        colWidths=[190, 320]
    )

    overview_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e40af")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 7)
    ]))

    story.append(overview_table)

    # H1 headings
    story.append(Paragraph(
        "3. Detected H1 Headings",
        styles["SectionHeading"]
    ))

    headings = audit.get("h1_headings", [])

    if headings:
        for index, heading in enumerate(headings, start=1):
            story.append(Paragraph(
                f"{index}. {safe_text(heading)}",
                styles["BodyText"]
            ))
    else:
        story.append(Paragraph(
            "No H1 headings detected.",
            styles["BodyText"]
        ))

    # Broken internal links
    story.append(Paragraph(
        "4. Broken Internal Link Analysis",
        styles["SectionHeading"]
    ))

    story.append(Paragraph(
        f"<b>Total Broken Internal Links:</b> {len(broken_links)}",
        styles["BodyText"]
    ))

    if broken_links:
        broken_data = [[
            "Broken URL",
            "HTTP Status",
            "Found On"
        ]]

        for item in broken_links:
            status = item.get("status_code")
            error = item.get("error")

            status_text = (
                str(status) if status is not None
                else safe_text(error or "Unavailable")
            )

            broken_data.append([
                Paragraph(
                    safe_text(item.get("url")),
                    styles["SmallText"]
                ),
                Paragraph(
                    safe_text(status_text),
                    styles["SmallText"]
                ),
                Paragraph(
                    safe_text(item.get("found_on")),
                    styles["SmallText"]
                )
            ])

        broken_table = Table(
            broken_data,
            colWidths=[220, 85, 205],
            repeatRows=1
        )

        broken_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#b91c1c")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("PADDING", (0, 0), (-1, -1), 6)
        ]))

        story.append(broken_table)

    else:
        story.append(Paragraph(
            "No broken internal links were detected.",
            styles["BodyText"]
        ))

    # SEO recommendations
    story.append(Paragraph(
        "5. SEO Recommendations",
        styles["SectionHeading"]
    ))

    recommendations = seo.get("recommendations", [])

    if recommendations:
        for index, recommendation in enumerate(recommendations, start=1):
            story.append(Paragraph(
                f"{index}. {safe_text(recommendation)}",
                styles["BodyText"]
            ))
            story.append(Spacer(1, 5))
    else:
        story.append(Paragraph(
            "No scoring recommendations available.",
            styles["BodyText"]
        ))

    # Gemini AI recommendations
    story.append(Paragraph(
        "6. Gemini AI Recommendations",
        styles["SectionHeading"]
    ))

    ai_recommendations = results.get(
        "ai_recommendations",
        "No AI recommendations available."
    )

    for line in str(ai_recommendations).splitlines():
        line = line.strip()

        if line:
            story.append(Paragraph(
                safe_text(line),
                styles["SmallText"]
            ))
            story.append(Spacer(1, 4))

    # Footer
    def add_footer(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.grey)
        canvas.drawString(
            40,
            25,
            "AI Marketing Intelligence Assistant"
        )
        canvas.drawRightString(
            A4[0] - 40,
            25,
            f"Page {doc.page}"
        )
        canvas.restoreState()

    document.build(
        story,
        onFirstPage=add_footer,
        onLaterPages=add_footer
    )

    buffer.seek(0)
    return buffer
