from datetime import datetime
from io import BytesIO
from xml.sax.saxutils import escape
from zoneinfo import ZoneInfo
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from config import REPORTS, REPORT_TITLE, TIMEZONE


def generate_pdf(result, period, output=None):
    now = datetime.now(ZoneInfo(TIMEZONE))
    path = output or REPORTS / f'report_{period}_{now:%Y%m%d_%H%M%S_%f}.pdf'
    path = __import__('pathlib').Path(path)
    tmp = path.with_suffix('.tmp')
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='SmallCell', parent=styles['BodyText'], fontSize=8, leading=10))
    styles.add(ParagraphStyle(name='ReportTitle', parent=styles['Title'], textColor=colors.HexColor('#183153')))
    def p(value):
        return Paragraph(escape(str(value)), styles['SmallCell'])
    def table(rows, widths=None):
        t = Table([[p(c) for c in row] for row in rows], colWidths=widths, repeatRows=1, hAlign='LEFT')
        t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#dce8f4')),
                               ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f3f6fa')]),
                               ('VALIGN',(0,0),(-1,-1),'TOP'),('BOTTOMPADDING',(0,0),(-1,-1),7),
                               ('TOPPADDING',(0,0),(-1,-1),7)]))
        return t
    cats = result['categories']
    chart = BytesIO()
    fig, ax = plt.subplots(figsize=(6.2, 2.8))
    try:
        top = cats.head(10).iloc[::-1]
        ax.barh(top['category'].astype(str), top['amount'], color='#326ba8')
        ax.set_xlabel('Amount (INR)'); ax.set_title('Top categories by amount')
        fig.tight_layout(); fig.savefig(chart, format='png', dpi=150)
    finally:
        plt.close(fig)
    chart.seek(0)
    story = [Paragraph(escape(REPORT_TITLE), styles['ReportTitle']),
             p(f"{period.title()} | {result['start']} to {result['end']} (end exclusive)"),
             p(f'Generated: {now:%Y-%m-%d %H:%M %Z}'), Spacer(1, 14),
             Paragraph('Executive summary', styles['Heading2']), p(result['insight']),
             Paragraph('Key performance indicators', styles['Heading2']),
             table([['Total (INR)', 'Average (INR)', 'Records'],
                    [f"{result['total']:,.2f}", f"{result['average']:,.2f}", result['count']]], [170,170,130]),
             Paragraph('Category analysis', styles['Heading2'])]
    rows = [['Category','Amount (INR)','Share']]
    rows += [[r.category, f'{r.amount:,.2f}', f'{r.share:.1f}%'] for r in cats.itertuples()]
    story += [table(rows, [210,150,110]), Spacer(1,12), Image(chart, width=440, height=199),
              Paragraph('Detailed records', styles['Heading2'])]
    rows = [['Date','Category','Amount (INR)']]
    rows += [[r.date.strftime('%Y-%m-%d'),r.category,f'{r.amount:,.2f}'] for r in result['records'].itertuples()]
    story += [table(rows, [120,210,140]), Paragraph('Conclusion', styles['Heading2']), p(result['insight'])]
    def footer(canvas, doc):
        canvas.setFont('Helvetica', 8)
        canvas.drawRightString(540, 28, f'Page {doc.page}')
    try:
        SimpleDocTemplate(str(tmp), rightMargin=48, leftMargin=48, topMargin=42, bottomMargin=42).build(story, onFirstPage=footer, onLaterPages=footer)
        tmp.replace(path)
    except Exception:
        tmp.unlink(missing_ok=True)
        raise
    return path
