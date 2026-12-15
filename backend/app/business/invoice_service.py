"""
Company Workspace and Professional Invoice Generation Service with ReportLab PDF rendering.
Uses accurate decimal arithmetic for tax, discount, and subtotal calculations.
"""
import os
from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session

from app.database.models import CompanyProfile, Customer, Invoice, InvoiceItem
from app.database.storage import BASE_DATA_DIR

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, KeepTogether
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT

def quantize_money(amount: float | Decimal) -> Decimal:
    """Rounds money accurately to 2 decimal places."""
    return Decimal(str(amount)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

class InvoiceService:
    @staticmethod
    def calculate_invoice_totals(items_data: List[Dict[str, Any]], tax_rate: float, discount_amount: float = 0.0) -> Dict[str, float]:
        """Calculates subtotal, taxes, and grand total using exact decimal arithmetic."""
        subtotal = Decimal("0.00")
        calculated_items = []

        for item in items_data:
            qty = Decimal(str(item.get("quantity", 1.0)))
            price = Decimal(str(item.get("unit_price", 0.0)))
            disc_pct = Decimal(str(item.get("discount_percent", 0.0)))
            
            line_raw = qty * price
            line_disc = (line_raw * (disc_pct / Decimal("100.0"))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            line_net = line_raw - line_disc
            
            subtotal += line_net
            calculated_items.append({
                "description": item.get("description", ""),
                "quantity": float(qty),
                "unit_price": float(price),
                "discount_percent": float(disc_pct),
                "amount": float(quantize_money(line_net))
            })

        dec_discount = Decimal(str(discount_amount))
        net_after_global_discount = max(Decimal("0.00"), subtotal - dec_discount)
        
        dec_tax_rate = Decimal(str(tax_rate))
        tax_amount = (net_after_global_discount * (dec_tax_rate / Decimal("100.0"))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        grand_total = (net_after_global_discount + tax_amount).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

        return {
            "subtotal": float(quantize_money(subtotal)),
            "discount_amount": float(quantize_money(dec_discount)),
            "tax_rate": float(dec_tax_rate),
            "tax_amount": float(tax_amount),
            "grand_total": float(grand_total),
            "items": calculated_items
        }

    @staticmethod
    def generate_invoice_pdf(
        invoice: Invoice,
        customer: Customer,
        company: CompanyProfile,
        items: List[InvoiceItem]
    ) -> str:
        """
        Generates an executive, beautifully styled PDF invoice using ReportLab.
        Returns the absolute filepath of the generated PDF.
        """
        invoices_dir = BASE_DATA_DIR / "company" / "invoices"
        invoices_dir.mkdir(parents=True, exist_ok=True)
        pdf_path = invoices_dir / f"{invoice.invoice_number}.pdf"

        doc = SimpleDocTemplate(
            str(pdf_path),
            pagesize=letter,
            rightMargin=36,
            leftMargin=36,
            topMargin=36,
            bottomMargin=36
        )

        styles = getSampleStyleSheet()

        # Custom styles
        primary_color = colors.HexColor("#0891b2") # Cyan
        dark_color = colors.HexColor("#0f172a") # Midnight Navy
        slate_gray = colors.HexColor("#475569")
        light_bg = colors.HexColor("#f8fafc")

        title_style = ParagraphStyle(
            "DocTitle",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=26,
            leading=30,
            textColor=primary_color
        )
        subtitle_style = ParagraphStyle(
            "DocSubtitle",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=11,
            leading=14,
            textColor=dark_color
        )
        company_text = ParagraphStyle(
            "CompanyText",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=9,
            leading=13,
            textColor=slate_gray
        )
        header_meta = ParagraphStyle(
            "HeaderMeta",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=9,
            leading=13,
            alignment=TA_RIGHT,
            textColor=slate_gray
        )
        table_hdr = ParagraphStyle(
            "TableHdr",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=9,
            textColor=colors.white
        )
        table_cell = ParagraphStyle(
            "TableCell",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=9,
            leading=12,
            textColor=dark_color
        )
        table_cell_right = ParagraphStyle(
            "TableCellRight",
            parent=table_cell,
            alignment=TA_RIGHT
        )
        terms_style = ParagraphStyle(
            "TermsStyle",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=8,
            leading=11,
            textColor=slate_gray
        )

        story = []

        # 1. Header Grid: Company Info (Left) vs Invoice Details (Right)
        comp_details = f"<b>{company.name}</b><br/>{company.address or ''}<br/>Phone: {company.phone or 'N/A'}<br/>Email: {company.email or 'N/A'}<br/>GSTIN / Tax ID: {company.gstin or 'N/A'}"
        inv_details = f"<font size=18 color='#0891b2'><b>INVOICE</b></font><br/><b>Invoice No:</b> {invoice.invoice_number}<br/><b>Date:</b> {invoice.date}<br/><b>Due Date:</b> {invoice.due_date}<br/><b>Status:</b> {invoice.status.upper()}"

        hdr_table_data = [
            [Paragraph(comp_details, company_text), Paragraph(inv_details, header_meta)]
        ]
        hdr_table = Table(hdr_table_data, colWidths=[3.5 * inch, 3.8 * inch])
        hdr_table.setStyle(TableStyle([
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ('BOTTOMPADDING', (0,0), (-1,-1), 10),
        ]))
        story.append(hdr_table)
        story.append(HRFlowable(width="100%", thickness=1.5, color=primary_color, spaceAfter=14))

        # 2. Bill To / Customer Box
        cust_details = f"<b>BILL TO:</b><br/><b>{customer.name}</b><br/>{customer.address or 'Address on file'}<br/>Email: {customer.email or 'N/A'}<br/>Phone: {customer.phone or 'N/A'}<br/>GSTIN / Tax ID: {customer.gstin or 'N/A'}"
        cust_table = Table([[Paragraph(cust_details, company_text)]], colWidths=[7.3 * inch])
        cust_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), light_bg),
            ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
            ('PADDING', (0,0), (-1,-1), 8),
            ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ]))
        story.append(cust_table)
        story.append(Spacer(1, 14))

        # 3. Itemized Table
        items_header = [
            Paragraph("Item & Description", table_hdr),
            Paragraph("Qty", table_hdr),
            Paragraph("Unit Price", table_hdr),
            Paragraph("Disc %", table_hdr),
            Paragraph("Amount ($)", table_hdr),
        ]
        items_rows = [items_header]

        for it in items:
            items_rows.append([
                Paragraph(it.description, table_cell),
                Paragraph(f"{it.quantity:g}", table_cell_right),
                Paragraph(f"${it.unit_price:,.2f}", table_cell_right),
                Paragraph(f"{it.discount_percent:g}%", table_cell_right),
                Paragraph(f"${it.amount:,.2f}", table_cell_right),
            ])

        table_items = Table(items_rows, colWidths=[3.3 * inch, 0.8 * inch, 1.1 * inch, 0.8 * inch, 1.3 * inch])
        table_items.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), primary_color),
            ('ALIGN', (1,0), (-1,-1), 'RIGHT'),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
            ('PADDING', (0,0), (-1,-1), 6),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, light_bg]),
        ]))
        story.append(table_items)
        story.append(Spacer(1, 10))

        # 4. Summary & Bank Details Section
        bank_info = (
            f"<b>Payment Information:</b><br/>"
            f"Bank Name: {company.bank_name or 'N/A'}<br/>"
            f"Account No: {company.account_number or 'N/A'}<br/>"
            f"IFSC / SWIFT: {company.ifsc_swift or 'N/A'}<br/><br/>"
            f"<i>{company.payment_terms or 'Thank you for your business!'}</i>"
        )
        
        summary_rows = [
            [Paragraph("Subtotal:", table_cell_right), Paragraph(f"${invoice.subtotal:,.2f}", table_cell_right)],
            [Paragraph("Discount:", table_cell_right), Paragraph(f"-${invoice.discount_amount:,.2f}", table_cell_right)],
            [Paragraph(f"Tax ({invoice.tax_rate:g}%):", table_cell_right), Paragraph(f"${invoice.tax_amount:,.2f}", table_cell_right)],
            [Paragraph("<b>TOTAL AMOUNT:</b>", table_cell_right), Paragraph(f"<b><font size=12 color='#0891b2'>${invoice.grand_total:,.2f}</font></b>", table_cell_right)],
        ]
        summary_table = Table(summary_rows, colWidths=[1.8 * inch, 1.4 * inch])
        summary_table.setStyle(TableStyle([
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('BOTTOMPADDING', (0,0), (-1,-1), 4),
            ('LINEBELOW', (0,-1), (-1,-1), 1.5, primary_color),
        ]))

        footer_table = Table(
            [[Paragraph(bank_info, terms_style), summary_table]],
            colWidths=[4.1 * inch, 3.2 * inch]
        )
        footer_table.setStyle(TableStyle([
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ]))
        story.append(footer_table)
        story.append(Spacer(1, 14))

        # 5. Notes & Signature
        if invoice.notes:
            notes_text = f"<b>Notes:</b> {invoice.notes}"
            story.append(Paragraph(notes_text, terms_style))
            story.append(Spacer(1, 10))

        sig_block = Table(
            [[Paragraph("Authorized Signature & Seal", header_meta)]],
            colWidths=[7.3 * inch]
        )
        story.append(KeepTogether([
            Spacer(1, 20),
            sig_block
        ]))

        doc.build(story)
        return str(pdf_path)

