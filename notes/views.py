from django.shortcuts import render, get_object_or_404
from django.db.models import Q
from django.http import HttpResponse

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    PageBreak,
    Image
)

from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

from django.conf import settings
import os
import markdown
import html

from .models import Subject, Note


# =========================
# HOME
# =========================
def home(request):
    subjects = Subject.objects.all()
    notes = Note.objects.all()

    return render(request, "home.html", {
        "subjects": subjects,
        "notes": notes
    })


# =========================
# SUBJECT LIST
# =========================
def subject_list(request):
    subjects = Subject.objects.all()

    return render(request, "subjects.html", {
        "subjects": subjects
    })


# =========================
# SUBJECT NOTES
# =========================
def subject_notes(request, id):
    subject = get_object_or_404(Subject, id=id)
    notes = Note.objects.filter(subject=subject)

    return render(request, "subject_notes.html", {
        "subject": subject,
        "notes": notes
    })


# =========================
# MARKDOWN ENGINE (FIXED + MDN LEVEL)
# =========================
def render_md(text):
    if not text:
        return ""

    return markdown.markdown(
        text,
        extensions=[
            "fenced_code",   # ```code blocks
            "codehilite",    # syntax highlighting
            "tables",
            "toc"
        ],
        extension_configs={
            "codehilite": {
                "guess_lang": False,   # IMPORTANT FIX
                "use_pygments": True
            }
        },
        output_format="html5"
    )


# =========================
# NOTE DETAIL
# =========================
def note_detail(request, id):
    note = get_object_or_404(Note, id=id)

    content_html = render_md(note.content)

    return render(request, "note_detail.html", {
        "note": note,
        "content": content_html
    })


# =========================
# SEARCH
# =========================
def search_notes(request):
    query = request.GET.get("q", "").strip()

    results = []

    if query:
        notes = Note.objects.filter(
            Q(title__icontains=query) |
            Q(content__icontains=query)
        )

        for note in notes:
            results.append({
                "id": note.id,
                "title": note.title,
                "preview": note.content[:200]
            })

    return render(request, "search.html", {
        "results": results,
        "query": query
    })


# =========================
# PDF DOWNLOAD
# =========================
def download_pdf(request, id):
    note = get_object_or_404(Note, id=id)

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{note.title}.pdf"'

    doc = SimpleDocTemplate(
        response,
        rightMargin=40,
        leftMargin=40,
        topMargin=60,
        bottomMargin=60
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        name='TitleStyle',
        parent=styles['Title'],
        spaceAfter=20
    )

    story = []

    logo_path = os.path.join(settings.BASE_DIR, "static/logo.png")
    if os.path.exists(logo_path):
        story.append(Image(logo_path, width=1.2 * inch, height=1.2 * inch))
        story.append(Spacer(1, 10))

    story.append(Paragraph("SwipeCode Documentation", title_style))
    story.append(Spacer(1, 10))

    story.append(Paragraph(f"<b>Subject:</b> {note.subject.name}", styles['Heading2']))
    story.append(Spacer(1, 10))

    story.append(Paragraph(f"<b>Title:</b> {note.title}", styles['Heading1']))
    story.append(PageBreak())

    story.append(Paragraph("Documentation", styles['Heading1']))
    story.append(Spacer(1, 10))

    # PDF SAFE VERSION
    md_html = render_md(note.content)
    clean_text = html.escape(md_html)

    for line in clean_text.split("\n"):
        if line.strip():
            story.append(Paragraph(line, styles['BodyText']))
            story.append(Spacer(1, 6))

    doc.build(story)

    return response