# Research OS Utility for PDF Generation
# Path: academics/utils.py

from io import BytesIO
from django.template.loader import get_template
from xhtml2pdf import pisa 

def render_to_pdf(template_src, context_dict={}):
    """
    HTML template-ke purnango PDF bytes-e convert korar jonno ei logic bebohar kora hoy.
    """
    template = get_template(template_src)
    html  = template.render(context_dict)
    result = BytesIO()
    
    # PDF generation logic
    pdf = pisa.pisaDocument(BytesIO(html.encode("ISO-8859-1")), result)
    
    if not pdf.err:
        return result.getvalue()
    return None