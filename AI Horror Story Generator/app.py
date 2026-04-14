


"""
╔══════════════════════════════════════════════════════════════╗
║     AI HORROR STORY GENERATOR - Final Year CSE Project       ║
║     app.py - Main Streamlit Web Application                  ║
╚══════════════════════════════════════════════════════════════╝
 
This is the main entry point for the AI Horror Story Generator.
It creates the web interface using Streamlit where users can:
  - Enter a story prompt
  - Choose number of characters
  - Select a location
  - Pick story length
  - Generate and read AI-powered horror stories
 
Run with: streamlit run app.py
"""
 
import streamlit as st
import time
import os
from urllib.parse import quote
from generator import HorrorStoryGenerator
from database import StoryDatabase
from utils import export_story_to_pdf, generate_audio, get_paragraph_word_freq
import pandas as pd
 
# ─────────────────────────────────────────────────────────────
# PAGE CONFIGURATION
# Must be the first Streamlit command called
# ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Horror Story Generator",
    page_icon="👻",
    layout="wide",
    initial_sidebar_state="expanded"
)
 
# ─────────────────────────────────────────────────────────────
# CUSTOM CSS - Dark Horror Theme
# ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Import horror-style font from Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Creepster&family=Oswald:wght@300;400;600&display=swap');
 
    /* Dark background for the whole app */
    .stApp {
        background-color: #0a0a0a;
        color: #e0e0e0;
    }
 
    /* Main title styling */
    .horror-title {
        font-family: 'Creepster', cursive;
        font-size: 3.5rem;
        color: #cc0000;
        text-shadow: 0 0 20px #ff0000, 0 0 40px #880000;
        text-align: center;
        letter-spacing: 4px;
        margin-bottom: 0.2rem;
    }
 
    /* Subtitle */
    .horror-subtitle {
        font-family: 'Oswald', sans-serif;
        font-size: 1rem;
        color: #888;
        text-align: center;
        letter-spacing: 6px;
        text-transform: uppercase;
        margin-bottom: 2rem;
    }
 
    /* Story output box */
    .story-output {
        background: linear-gradient(145deg, #0f0f0f, #1a0a0a);
        border: 1px solid #440000;
        border-left: 4px solid #cc0000;
        border-radius: 4px;
        padding: 2rem;
        font-family: 'Georgia', serif;
        font-size: 1.05rem;
        line-height: 1.9;
        color: #d4c5b0;
        white-space: pre-wrap;
        box-shadow: inset 0 0 30px rgba(200, 0, 0, 0.05), 0 0 20px rgba(0,0,0,0.8);
    }
 
    /* Input section card */
    .input-card {
        background: #111111;
        border: 1px solid #2a0a0a;
        border-radius: 8px;
        padding: 1.5rem;
        margin-bottom: 1rem;
    }
 
    /* Custom button */
    .stButton > button {
        background: linear-gradient(135deg, #8b0000, #cc0000);
        color: white;
        font-family: 'Oswald', sans-serif;
        font-size: 1.1rem;
        letter-spacing: 3px;
        text-transform: uppercase;
        border: none;
        border-radius: 2px;
        padding: 0.75rem 2rem;
        width: 100%;
        cursor: pointer;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(200, 0, 0, 0.3);
    }
 
    .stButton > button:hover {
        background: linear-gradient(135deg, #cc0000, #ff0000);
        box-shadow: 0 4px 25px rgba(255, 0, 0, 0.5);
        transform: translateY(-2px);
    }
 
    /* Sidebar styling */
    .css-1d391kg {
        background-color: #0d0d0d;
    }
 
    /* Labels */
    .stTextArea label, .stSelectbox label, .stSlider label {
        color: #888 !important;
        font-family: 'Oswald', sans-serif;
        letter-spacing: 2px;
        text-transform: uppercase;
        font-size: 0.8rem !important;
    }
 
    /* Divider */
    hr {
        border: none;
        border-top: 1px solid #330000;
        margin: 2rem 0;
    }
 
    /* Success/info boxes */
    .stSuccess, .stInfo {
        background-color: #1a0a0a;
        border-color: #cc0000;
    }
 
    /* Metadata tags */
    .meta-tag {
        display: inline-block;
        background: #1a0505;
        border: 1px solid #440000;
        color: #cc5555;
        padding: 0.2rem 0.7rem;
        border-radius: 2px;
        font-size: 0.75rem;
        font-family: 'Oswald', sans-serif;
        letter-spacing: 1px;
        margin-right: 0.5rem;
        margin-bottom: 0.5rem;
    }
 
    /* Animation styles */
    .fade-in {
        animation: fadeIn 2s ease-in;
    }
 
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }
 
    .typewriter {
        overflow: hidden;
        border-right: 0.15em solid #cc0000;
        white-space: nowrap;
        animation: typing 4s steps(50, end), blink-caret 0.75s step-end infinite;
    }
 
    @keyframes typing {
        from { width: 0; }
        to { width: 100%; }
    }
 
    @keyframes blink-caret {
        from, to { border-color: transparent; }
        50% { border-color: #cc0000; }
    }
</style>
""", unsafe_allow_html=True)
 
# ─────────────────────────────────────────────────────────────
# TYPEWRITER ANIMATION FUNCTION
# ─────────────────────────────────────────────────────────────
def animate_story_text(placeholder, title, story_text, speed=0.02):
    """Animate the story text with a typewriter effect."""
    # First, show the title
    placeholder.markdown(
        f'<div class="story-output">'
        f'<strong style="font-family:Georgia; font-size:1.3rem; '
        f'color:#cc3333; display:block; margin-bottom:1rem;">'
        f'{title}</strong></div>',
        unsafe_allow_html=True
    )
    time.sleep(0.5)  # Pause after title
    
    # Animate the story text
    current_text = ""
    for char in story_text:
        current_text += char
        placeholder.markdown(
            f'<div class="story-output">'
            f'<strong style="font-family:Georgia; font-size:1.3rem; '
            f'color:#cc3333; display:block; margin-bottom:1rem;">'
            f'{title}</strong>'
            f'{current_text}</div>',
            unsafe_allow_html=True
        )
        time.sleep(speed)  # Control animation speed
    
    # Final display with fade-in class
    placeholder.markdown(
        f'<div class="story-output fade-in">'
        f'<strong style="font-family:Georgia; font-size:1.3rem; '
        f'color:#cc3333; display:block; margin-bottom:1rem;">'
        f'{title}</strong>'
        f'{story_text}</div>',
        unsafe_allow_html=True
    )
 
# ─────────────────────────────────────────────────────────────
# INITIALIZE BACKEND OBJECTS
# Uses st.cache_resource so they're created only once
# ─────────────────────────────────────────────────────────────
@st.cache_resource
def get_generator():
    """Create and cache the story generator (avoids re-init on every rerun)."""
    return HorrorStoryGenerator()
 
@st.cache_resource
def get_database():
    """Create and cache the SQLite database connection."""
    return StoryDatabase()
 
generator = get_generator()
db = get_database()
 
# ─────────────────────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────────────────────
st.markdown('<h1 class="horror-title">☠ HORROR FORGE ☠</h1>', unsafe_allow_html=True)
st.markdown('<p class="horror-subtitle">AI-Powered Horror Story Generator · NLP & Generative AI</p>', unsafe_allow_html=True)
st.markdown("---")
 
# ─────────────────────────────────────────────────────────────
# SIDEBAR - Story Configuration Panel
# ─────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Story Configuration")
    st.markdown("---")
 
    # --- Horror Sub-Genre ---
    horror_genre = st.selectbox(
        "Horror Genre",
        options=[
            "🩸 Psychological Horror",
            "👻 Supernatural / Ghost",
            "🧟 Zombie / Apocalyptic",
            "🔪 Slasher / Thriller",
            "👽 Sci-Fi Horror",
            "🧙 Occult / Dark Fantasy",
            "🌊 Lovecraftian / Cosmic",
        ],
        help="Choose the sub-genre of your horror story."
    )
    # Extract clean genre label (remove emoji)
    clean_genre = horror_genre.split(" ", 1)[1]
 
    st.markdown("---")
 
    # --- Number of Characters ---
    num_characters = st.slider(
        "Number of Characters",
        min_value=1,
        max_value=5,
        value=2,
        help="How many characters appear in the story?"
    )
 
    # --- Story Location ---
    location = st.selectbox(
        "Story Location",
        options=[
            "Abandoned Hospital",
            "Dense Forest at Night",
            "Haunted Victorian Mansion",
            "Isolated Farmhouse",
            "Underwater Research Lab",
            "Derelict Spaceship",
            "Small Coastal Town",
            "Underground Cave System",
            "Cursed Small Village",
            "Fog-covered Graveyard",
        ]
    )
 
    # --- Story Length ---
    story_length = st.radio(
        "Story Length",
        options=["Short (~300 words)", "Medium (~600 words)", "Long (~1000 words)"],
        index=1
    )
    # Map label to word count
    length_map = {
        "Short (~300 words)":  "short",
        "Medium (~600 words)": "medium",
        "Long (~1000 words)":  "long"
    }
    length_key = length_map[story_length]
 
    st.markdown("---")
 
    # --- Tone/Atmosphere ---
    atmosphere = st.select_slider(
        "Atmosphere",
        options=["Creepy", "Eerie", "Terrifying", "Nightmarish", "Hellish"],
        value="Terrifying"
    )
 
    # --- Gore Level ---
    gore_level = st.slider(
        "Gore Level",
        min_value=0,
        max_value=10,
        value=5,
        help="Adjust the level of graphic violence: 0 = psychological only, 10 = extreme horror."
    )
 
    # --- Narrative Perspective ---
    perspective = st.selectbox(
        "Narrative Perspective",
        options=["Third Person", "First Person"],
        help="Choose the storytelling viewpoint."
    )
 
    # --- Optional: Include Twist Ending ---
    add_twist = st.checkbox("🔄 Add a Twist Ending", value=True)
    add_cliffhanger = st.checkbox("🎭 End on a Cliffhanger", value=False)
    enable_typewriter = st.checkbox("✍️ Typewriter Animation", value=False, help="Animate the story text as if it's being typed")
 
    st.markdown("---")
    st.markdown(
        "<small style='color:#555;'>Final Year CSE Project<br>"
        "AI Horror Story Generator<br>NLP + Generative AI</small>",
        unsafe_allow_html=True
    )
 
# ─────────────────────────────────────────────────────────────
# MAIN CONTENT - Two Columns
# ─────────────────────────────────────────────────────────────
col_input, col_output = st.columns([1, 1.6], gap="large")
 
# ── LEFT COLUMN: User Input ──────────────────────────────────
with col_input:
    st.markdown("#### 📝 Your Story Prompt")
 
    # Story Prompt text area
    user_prompt = st.text_area(
        label="Describe the setup (who, what, why):",
        placeholder=(
            "e.g. A nurse working a night shift discovers that one of the "
            "patients has been dead for three days — yet their vitals monitor "
            "keeps beeping normally..."
        ),
        height=160,
        label_visibility="collapsed"
    )
 
    # Display current settings summary
    st.markdown("**Current Settings:**")
    st.markdown(
        f'<span class="meta-tag">🎭 {clean_genre}</span>'
        f'<span class="meta-tag">📍 {location}</span>'
        f'<span class="meta-tag">👤 {num_characters} chars</span>'
        f'<span class="meta-tag">📏 {length_key}</span>'
        f'<span class="meta-tag">🌡 {atmosphere}</span>'
        f'<span class="meta-tag">🩸 Gore {gore_level}/10</span>'
        f'<span class="meta-tag">👁 {perspective}</span>',
        unsafe_allow_html=True
    )
 
    st.markdown("")
 
    # ── GENERATE BUTTON ──────────────────────────────────────
    generate_btn = st.button("🩸 GENERATE HORROR STORY", use_container_width=True)
 
    st.markdown("---")
 
    # ── PREVIOUS STORIES (from DB) ───────────────────────────
    st.markdown("#### 🗂 Saved Stories")
    saved = db.get_all_stories(limit=5)
    if saved:
        for row in saved:
            with st.expander(f"📜 {row['title']} ({row['genre']})"):
                st.write(row["story"][:400] + "...")
                st.caption(f"🕐 {row['created_at']}")
    else:
        st.caption("No saved stories yet. Generate one!")
 
# ── RIGHT COLUMN: Story Output ───────────────────────────────
with col_output:
    st.markdown("#### 👁 Generated Horror Story")
 
    # This placeholder will be replaced by the story
    story_placeholder = st.empty()
    story_placeholder.markdown(
        '<div class="story-output" style="color:#444; font-style:italic;">'
        '🕯 Your story will appear here...<br><br>'
        'Enter a prompt on the left and click GENERATE to awaken the darkness.'
        '</div>',
        unsafe_allow_html=True
    )
 
    # ── HANDLE GENERATION ────────────────────────────────────
    if generate_btn:
        # Validate that user entered a prompt
        if not user_prompt.strip():
            st.error("⚠️ Please enter a story prompt before generating.")
        else:
            # Show a loading spinner while the AI generates the story
            with st.spinner("🩸 The darkness is writing your story..."):
 
                # Small artificial delay for dramatic effect
                time.sleep(0.5)
 
                # Call the generator with all user options
                result = generator.generate_story(
                    prompt=user_prompt,
                    genre=clean_genre,
                    location=location,
                    num_characters=num_characters,
                    length=length_key,
                    atmosphere=atmosphere,
                    add_twist=add_twist,
                    add_cliffhanger=add_cliffhanger,
                    gore_level=gore_level,
                    perspective=perspective
                )
 
            # Check if generation succeeded
            if result["success"]:
                story_text = result["story"]
                story_title = result["title"]
 
                # Display the generated story
                if enable_typewriter:
                    animate_story_text(story_placeholder, story_title, story_text)
                else:
                    # Display title
                    story_placeholder.markdown(
                        f'<strong style="font-family:Georgia; font-size:1.3rem; '
                        f'color:#cc3333; display:block; margin-bottom:1rem;">'
                        f'{story_title}</strong>',
                        unsafe_allow_html=True
                    )
                    
                    # Split story into paragraphs and add infographics
                    paragraphs = story_text.split('\n\n')
                    for i, para in enumerate(paragraphs):
                        if para.strip():
                            # Display paragraph with fade-in
                            st.markdown(
                                f'<div class="story-output fade-in">{para}</div>',
                                unsafe_allow_html=True
                            )
 
                # Show word count and save button
                word_count = len(story_text.split())
                st.success(f"✅ Story generated! Word count: {word_count}")
 
                # Save to database
                db.save_story(
                    title=story_title,
                    story=story_text,
                    prompt=user_prompt,
                    genre=clean_genre,
                    location=location,
                    length=length_key
                )
                st.info("💾 Story saved to database automatically.")
 
                # Download button
                st.download_button(
                    label="⬇️ Download Story as .txt",
                    data=f"{story_title}\n\n{story_text}",
                    file_name=f"horror_story_{int(time.time())}.txt",
                    mime="text/plain"
                )
 
                # ── TEXT-TO-SPEECH ──────────────────────────
                st.markdown("#### 🎵 Audiobook Mode")
                with st.spinner("🎵 Generating creepy narration..."):
                    audio_file = generate_audio(story_text)
                    st.audio(audio_file)
 
                # ── PDF EXPORT ──────────────────────────────
                st.markdown("#### 📄 Export Options")
                pdf_file = export_story_to_pdf(story_title, story_text)
                with open(pdf_file, "rb") as f:
                    pdf_data = f.read()
                st.download_button(
                    label="📄 Download as PDF",
                    data=pdf_data,
                    file_name=os.path.basename(pdf_file),
                    mime="application/pdf"
                )
 
            else:
                # Show error if generation failed
                st.error(f"❌ Generation failed: {result['error']}")
                story_placeholder.markdown(
                    '<div class="story-output" style="color:#cc3333;">'
                    f'Error: {result["error"]}<br><br>'
                    'Please check your API key in the .env file and try again.'
                    '</div>',
                    unsafe_allow_html=True
                )
 
# ─────────────────────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<center><small style='color:#333;'>"
    "AI Horror Story Generator · Final Year CSE Major Project · "
    "Built with Python, NLP & Generative AI · Streamlit UI"
    "</small></center>",
    unsafe_allow_html=True
)