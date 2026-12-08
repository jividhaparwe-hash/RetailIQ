
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from io import BytesIO
from datetime import datetime


def generate_invoice_pdf(invoice):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "InvoiceTitle",
        parent=styles["Title"],
        fontSize=22,
        textColor=colors.HexColor("#17365D"),
        spaceAfter=8
    )

    normal_style = styles["Normal"]

    elements = []

    # Shop heading
    elements.append(
        Paragraph("RETAILIQ", title_style)
    )

    elements.append(
        Paragraph("SALES INVOICE", styles["Heading2"])
    )

    elements.append(Spacer(1, 15))

    # Invoice information
    elements.append(
        Paragraph(
            f"<b>Invoice Number:</b> {invoice['invoice_id']}<br/>"
            f"<b>Date:</b> {invoice.get('date', datetime.now().strftime('%d-%m-%Y %H:%M'))}<br/>"
            f"<b>Customer:</b> {invoice['customer_name']}<br/>"
            f"<b>Phone:</b> {invoice.get('customer_phone', '')}",
            normal_style
        )
    )

    elements.append(Spacer(1, 20))

    # Product table
    table_data = [
        ["Product", "Category", "Qty", "Price", "Total"]
    ]

    for item in invoice.get("items", []):

        table_data.append([
            item["product_name"],
            f'{item["category"]} / {item["subcategory"]}',
            str(item["quantity"]),
            f'Rs. {item["unit_price"]:.2f}',
            f'Rs. {item["quantity"] * item["unit_price"]:.2f}'
        ])

    product_table = Table(
        table_data,
        colWidths=[45*mm, 40*mm, 15*mm, 30*mm, 35*mm]
    )

    product_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("ALIGN", (2, 1), (-1, -1), "RIGHT"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
            ("TOPPADDING", (0, 0), (-1, -1), 9),
        ])
    )

    elements.append(product_table)
    elements.append(Spacer(1, 20))

    # Grand total
    elements.append(
        Paragraph(
            f"<b>GRAND TOTAL: Rs. {invoice['total']:,.2f}</b>",
            styles["Heading2"]
        )
    )

    elements.append(Spacer(1, 30))

    elements.append(
        Paragraph(
            "Thank you for shopping with us!",
            normal_style
        )
    )

    document.build(elements)

    buffer.seek(0)

    return buffer.getvalue()
