from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from io import BytesIO
from datetime import datetime
import models

def generate_itinerary_pdf(trip: models.Trip) -> BytesIO:
    """Generate a PDF for the trip itinerary"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.5*inch, bottomMargin=0.5*inch)
    
    # Container for PDF elements
    elements = []
    
    # Styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1a1a1a'),
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=colors.HexColor('#2d3748'),
        spaceAfter=12,
        spaceBefore=12,
        fontName='Helvetica-Bold'
    )
    
    subheading_style = ParagraphStyle(
        'CustomSubHeading',
        parent=styles['Heading3'],
        fontSize=12,
        textColor=colors.HexColor('#4a5568'),
        spaceAfter=6,
        fontName='Helvetica-Bold'
    )
    
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#2d3748'),
        spaceAfter=6
    )
    
    # Title
    title = Paragraph(f"Trip to {trip.destination}", title_style)
    elements.append(title)
    
    # Trip summary
    summary_data = [
        ['Duration:', f'{trip.num_days} days'],
        ['Budget:', f'${trip.budget:,.2f}'],
        ['Interests:', ', '.join(trip.interests)],
        ['Created:', trip.created_at.strftime('%B %d, %Y')]
    ]
    
    summary_table = Table(summary_data, colWidths=[1.5*inch, 4*inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f7fafc')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#2d3748')),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0'))
    ]))
    
    elements.append(summary_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Hotels section
    if trip.hotels:
        elements.append(Paragraph("Recommended Accommodations", heading_style))
        
        for hotel in trip.hotels:
            hotel_name = Paragraph(f"<b>{hotel.name}</b> - {hotel.location}", subheading_style)
            elements.append(hotel_name)
            
            hotel_info = f"""
            {hotel.description}<br/>
            <b>Price:</b> ${hotel.price_per_night:.2f} per night<br/>
            <b>Rating:</b> {hotel.rating if hotel.rating else 'N/A'} ⭐<br/>
            <b>Amenities:</b> {', '.join(hotel.amenities) if hotel.amenities else 'N/A'}
            """
            elements.append(Paragraph(hotel_info, normal_style))
            elements.append(Spacer(1, 0.15*inch))
        
        elements.append(Spacer(1, 0.2*inch))
    
    # Itinerary section
    elements.append(Paragraph("Daily Itinerary", heading_style))
    
    for itinerary in sorted(trip.itineraries, key=lambda x: x.day_number):
        # Day title
        day_title = Paragraph(itinerary.title, subheading_style)
        elements.append(day_title)
        
        if itinerary.description:
            day_desc = Paragraph(itinerary.description, normal_style)
            elements.append(day_desc)
        
        # Activities table
        if itinerary.activities:
            activity_data = [['Time', 'Activity', 'Location', 'Cost']]
            
            for activity in itinerary.activities:
                activity_data.append([
                    activity.time,
                    f"{activity.name}\n{activity.description[:100] if activity.description else ''}",
                    activity.location or '-',
                    f'${activity.cost:.2f}'
                ])
            
            activity_table = Table(activity_data, colWidths=[1.2*inch, 3*inch, 1.5*inch, 0.8*inch])
            activity_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4299e1')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('ALIGN', (3, 0), (3, -1), 'RIGHT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e0')),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ]))
            
            elements.append(activity_table)
            
            # Day total
            day_total = sum(activity.cost for activity in itinerary.activities)
            total_para = Paragraph(f"<b>Day {itinerary.day_number} Total: ${day_total:.2f}</b>", 
                                  ParagraphStyle('DayTotal', parent=normal_style, alignment=TA_RIGHT))
            elements.append(total_para)
        
        elements.append(Spacer(1, 0.25*inch))
    
    # Grand total
    total_activities = sum(
        sum(activity.cost for activity in itinerary.activities)
        for itinerary in trip.itineraries
    )
    total_hotels = sum(hotel.price_per_night * trip.num_days for hotel in trip.hotels[:1])  # First hotel
    grand_total = total_activities + total_hotels
    
    elements.append(Spacer(1, 0.2*inch))
    total_table_data = [
        ['Activities Total:', f'${total_activities:.2f}'],
        ['Accommodation Total:', f'${total_hotels:.2f}'],
        ['Grand Total:', f'${grand_total:.2f}'],
        ['Budget:', f'${trip.budget:.2f}'],
        ['Remaining:', f'${trip.budget - grand_total:.2f}']
    ]
    
    total_table = Table(total_table_data, colWidths=[4.5*inch, 1.5*inch])
    total_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#2d3748')),
        ('LINEABOVE', (0, 2), (-1, 2), 2, colors.HexColor('#2d3748')),
        ('LINEABOVE', (0, 3), (-1, 3), 1, colors.HexColor('#cbd5e0')),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
    ]))
    
    elements.append(total_table)
    
    # Travel Tips section
    if trip.travel_tips:
        elements.append(PageBreak())
        elements.append(Paragraph("Travel Tips & General Instructions", heading_style))
        
        # Clean markdown-style text slightly for PDF
        tips_text = trip.travel_tips.replace('\n', '<br/>')
        # Simple bold formatting for markdown headers
        import re
        tips_text = re.sub(r'#{1,6}\s*(.*)', r'<b>\1</b>', tips_text)
        tips_text = re.sub(r'\*\*(.*)\*\*', r'<b>\1</b>', tips_text)
        
        elements.append(Paragraph(tips_text, normal_style))
    
    # Build PDF
    doc.build(elements)
    buffer.seek(0)
    return buffer
