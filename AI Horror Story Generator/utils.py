"""
╔══════════════════════════════════════════════════════════════╗
║     AI HORROR STORY GENERATOR - Final Year CSE Project       ║
║     utils.py - Utility Functions Module                      ║
╚══════════════════════════════════════════════════════════════╝

This module contains utility functions for:
  - PDF export of stories
  - Image processing
  - Audio generation
  - Other helper functions

Usage:
  from utils import export_story_to_pdf, generate_audio
"""

import os
from fpdf import FPDF
from gtts import gTTS
import time


class HorrorPDF(FPDF):
    """Custom PDF class with horror-themed styling."""

    def header(self):
        """Add a horror-themed header."""
        self.set_font('Arial', 'B', 16)
        self.set_text_color(139, 0, 0)  # Dark red
        self.cell(0, 10, 'HORROR STORY', 0, 1, 'C')
        self.ln(10)

    def footer(self):
        """Add a footer with page number."""
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')


def export_story_to_pdf(title: str, story: str, filename: str = None) -> str:
    """
    Export a horror story to a formatted PDF file.

    Args:
        title: Story title
        story: Full story text
        filename: Optional filename, defaults to timestamp

    Returns:
        Path to the generated PDF file
    """
    if not filename:
        timestamp = int(time.time())
        filename = f"horror_story_{timestamp}.pdf"

    # Ensure assets directory exists
    assets_dir = "assets"
    if not os.path.exists(assets_dir):
        os.makedirs(assets_dir)

    filepath = os.path.join(assets_dir, filename)

    # Create PDF
    pdf = HorrorPDF()
    pdf.add_page()
    pdf.set_font('Arial', '', 12)
    pdf.set_text_color(0, 0, 0)  # Black text

    # Clean the title and story text to handle Unicode characters
    title = (title.replace('–', '-')
                  .replace('—', '--')
                  .replace('"', '"')
                  .replace('"', '"')
                  .replace(''', "'")
                  .replace(''', "'")
                  .replace('…', '...')
                  .replace('•', '-')
                  .replace('™', '(TM)')
                  .replace('®', '(R)'))

    story = (story.replace('–', '-')
                  .replace('—', '--')
                  .replace('"', '"')
                  .replace('"', '"')
                  .replace(''', "'")
                  .replace(''', "'")
                  .replace('…', '...')
                  .replace('•', '-')
                  .replace('™', '(TM)')
                  .replace('®', '(R)'))

    # Add title
    pdf.set_font('Arial', 'B', 14)
    pdf.cell(0, 10, title, 0, 1, 'C')
    pdf.ln(10)

    # Add story text
    pdf.set_font('Arial', '', 11)
    pdf.set_text_color(50, 50, 50)  # Dark gray

    # Split story into lines and add to PDF
    lines = story.split('\n')
    for line in lines:
        if line.strip():  # Skip empty lines
            pdf.multi_cell(0, 6, line)
        else:
            pdf.ln(4)  # Add some space for paragraphs

    # Save PDF
    pdf.output(filepath)

    return filepath


def get_paragraph_word_freq(paragraph: str, top_n: int = 5) -> dict:
    """
    Get word frequency for a paragraph, excluding stopwords.

    Args:
        paragraph: Text paragraph
        top_n: Number of top words to return

    Returns:
        Dict of word: frequency
    """
    import nltk
    from nltk.corpus import stopwords
    from nltk.tokenize import word_tokenize
    from collections import Counter

    # Ensure NLTK data is available
    try:
        stop_words = set(stopwords.words('english'))
    except:
        stop_words = set()

    # Tokenize and clean
    words = word_tokenize(paragraph.lower())
    words = [w for w in words if w.isalpha() and w not in stop_words and len(w) > 2]

    # Get frequency
    freq = Counter(words)
    return dict(freq.most_common(top_n))


def generate_audio(text: str, filename: str = None, slow: bool = True) -> str:
    """
    Generate audio from text using Google Text-to-Speech.

    Args:
        text: Text to convert to speech
        filename: Optional filename, defaults to timestamp
        slow: Whether to use slow, creepy voice

    Returns:
        Path to the generated audio file
    """
    if not filename:
        timestamp = int(time.time())
        filename = f"horror_audio_{timestamp}.mp3"

    # Ensure assets directory exists
    assets_dir = "assets"
    if not os.path.exists(assets_dir):
        os.makedirs(assets_dir)

    filepath = os.path.join(assets_dir, filename)

    # Generate TTS
    tts = gTTS(text=text, lang='en', slow=slow)
    tts.save(filepath)

    return filepath


def clean_assets_directory(max_age_hours: int = 24):
    """
    Clean up old generated files from assets directory.

    Args:
        max_age_hours: Delete files older than this many hours
    """
    assets_dir = "assets"
    if not os.path.exists(assets_dir):
        return

    current_time = time.time()
    max_age_seconds = max_age_hours * 3600

    for filename in os.listdir(assets_dir):
        filepath = os.path.join(assets_dir, filename)
        if os.path.isfile(filepath):
            file_age = current_time - os.path.getmtime(filepath)
            if file_age > max_age_seconds:
                try:
                    os.remove(filepath)
                except OSError:
                    pass  # Ignore errors if file is in use