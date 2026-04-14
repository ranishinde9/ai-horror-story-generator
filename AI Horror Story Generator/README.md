☠ AI Horror Story Generator
Final Year Computer Science Engineering Major Project
NLP + Generative AI | Python | Streamlit

📋 Project Overview
The AI Horror Story Generator is a web application that automatically generates
unique, creative horror stories based on user-defined parameters. It combines
Natural Language Processing (NLP) techniques with a Large Language Model (LLM)
API to produce human-like horror narratives on demand.
Problem Statement
Creative writing is time-consuming and requires domain expertise. Horror fiction
especially demands deep knowledge of genre conventions, pacing, and atmosphere-building.
This project automates that process — allowing anyone to generate a professional-quality
horror story in seconds.
How AI Solves It

The user's prompt is analyzed using NLP (NLTK) to extract intent, keywords, and entities.
A structured prompt is engineered from this analysis plus the user's settings.
The prompt is sent to a Large Language Model (Claude / GPT) via API.
The LLM generates a unique story following the horror writing guidelines embedded in the prompt.
The output is cleaned, formatted, and displayed in the web interface.


🚀 Features
FeatureDescription📝 Story PromptUser describes the basic story idea in natural language🎭 Horror Genre7 sub-genres: Psychological, Supernatural, Zombie, Slasher, Sci-Fi, Occult, Lovecraftian📍 Location Picker10 curated horror settings (Hospital, Forest, Mansion, etc.)👤 Character Count1–5 characters per story📏 Story LengthShort (300w), Medium (600w), Long (1000w)🌡 Atmosphere SliderCreepy → Eerie → Terrifying → Nightmarish → Hellish🔄 Twist EndingOptional shock twist that recontextualizes the story🎭 CliffhangerOptional unresolved ending for maximum dread💾 Auto-SaveStories saved to SQLite database automatically⬇️ DownloadExport story as a .txt file🗂 Story HistoryView and re-read past generated stories

🛠 Technology Stack
Frontend  : Streamlit (Python web framework)
Backend   : Python 3.11+
NLP       : NLTK (tokenization, POS tagging, keyword extraction)
AI Model  : Anthropic Claude API (or OpenAI GPT API)
Database  : SQLite (via Python's built-in sqlite3 module)
Config    : python-dotenv (.env file for API keys)

🏗 System Architecture
┌─────────────────────────────────────────────────────────┐
│                    USER INTERFACE                        │
│              (Streamlit Web Application)                 │
│  ┌──────────────────┐    ┌──────────────────────────┐   │
│  │   Input Panel    │    │    Story Display Panel   │   │
│  │  - Text Prompt   │    │  - Generated Story Text  │   │
│  │  - Genre Select  │    │  - Title + Word Count    │   │
│  │  - Location      │    │  - Download Button       │   │
│  │  - Length/Mood   │    │                          │   │
│  └────────┬─────────┘    └──────────────────────────┘   │
└───────────┼─────────────────────────────────────────────┘
            │ User Click: "Generate"
            ▼
┌─────────────────────────────────────────────────────────┐
│                  PYTHON BACKEND                          │
│              (generator.py + database.py)                │
│                                                          │
│   ┌────────────────────────────────────────────────┐    │
│   │          NLP PRE-PROCESSOR (NLTK)               │    │
│   │  • Tokenization  • Stopword Removal            │    │
│   │  • Keyword Extraction  • POS Tagging           │    │
│   │  • Horror Vocabulary Detection                 │    │
│   └──────────────────┬─────────────────────────────┘    │
│                      │ nlp_result dict                   │
│   ┌──────────────────▼─────────────────────────────┐    │
│   │           PROMPT ENGINEER                       │    │
│   │  • Combine NLP output + user settings          │    │
│   │  • Build structured system + user prompt       │    │
│   │  • Inject genre style, length, atmosphere      │    │
│   └──────────────────┬─────────────────────────────┘    │
│                      │ crafted prompts                   │
│   ┌──────────────────▼─────────────────────────────┐    │
│   │              LLM API CALLER                     │    │
│   │  • Anthropic Claude API  (primary)             │    │
│   │  • OpenAI GPT API        (fallback)            │    │
│   │  • Demo Mode             (no API key)          │    │
│   └──────────────────┬─────────────────────────────┘    │
│                      │ raw LLM response                  │
│   ┌──────────────────▼─────────────────────────────┐    │
│   │            POST-PROCESSOR                       │    │
│   │  • Extract title from line 1                   │    │
│   │  • Clean markdown/prefix artifacts             │    │
│   │  • Return { success, title, story }            │    │
│   └──────────────────┬─────────────────────────────┘    │
└──────────────────────┼──────────────────────────────────┘
                       │
            ┌──────────▼──────────┐
            │  SQLite DATABASE     │
            │  horror_stories.db  │
            │  • Auto-save story  │
            │  • Story history    │
            └─────────────────────┘

📁 Project Folder Structure
ai_horror_generator/
│
├── app.py              ← Main Streamlit web application (entry point)
├── generator.py        ← NLP preprocessing + LLM API integration
├── database.py         ← SQLite database operations
│
├── requirements.txt    ← Python package dependencies
├── .env.example        ← Template for API key configuration
├── .env                ← Your actual API keys (DO NOT COMMIT TO GIT)
├── .gitignore          ← Prevents secrets from being committed
│
├── horror_stories.db   ← SQLite database (auto-created on first run)
│
└── README.md           ← This file

⚙️ Installation & Setup
Step 1: Prerequisites
Make sure you have Python 3.9 or higher installed:
bashpython --version
# Should show Python 3.9.x or higher
Step 2: Clone or Download the Project
bash# If using git:
git clone https://github.com/yourusername/ai-horror-generator.git
cd ai-horror-generator

# Or just navigate to the project folder:
cd ai_horror_generator
Step 3: Create a Virtual Environment (Recommended)
bash# Create virtual environment
python -m venv venv

# Activate it:
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate
Step 4: Install Dependencies
bashpip install -r requirements.txt
Step 5: Add Your API Key
bash# Copy the example environment file
cp .env.example .env

# Open .env in a text editor and add your API key:
# ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxxxxxxx
Getting an API Key (Free for Students):

Anthropic Claude: https://console.anthropic.com → Sign up → API Keys → Create Key
OpenAI: https://platform.openai.com/api-keys → Create new secret key


No API Key? The app runs in Demo Mode automatically and shows a sample story.

Step 6: Run the Application
bashstreamlit run app.py
The app will open automatically at: http://localhost:8501

🎮 How to Use

Open the app in your browser (http://localhost:8501)
Configure your story in the left sidebar:

Select Horror Genre
Set number of Characters (1–5)
Choose Location
Pick Story Length
Adjust Atmosphere slider


Enter your prompt in the text area (describe your story idea)
Click "🩸 GENERATE HORROR STORY"
Wait ~10–15 seconds while the AI writes your story
Read the story that appears on the right panel
Download as .txt or find it in the Saved Stories section


💡 Sample Input & Output
Sample Input
Prompt   : A marine biologist discovers an ancient signal emanating from
           the deepest trench of the Pacific. When she dives to investigate,
           she finds something that was clearly never meant to be found.
Genre    : Lovecraftian / Cosmic Horror
Location : Underwater Research Lab
Characters: 2
Length   : Medium
Atmosphere: Nightmarish
Twist    : ✓ Enabled
Sample Output (excerpt)
The Frequency Below

The signal had been transmitting for eleven thousand years.

Dr. Mei Chen hadn't slept in four days, and the data still refused to
make sense. Bioluminescent anomalies at 36,000 feet, regular as a heartbeat,
ancient as the ocean floor itself. Her research partner, Torres, said it was
thermal venting. Torres had stopped looking at the hydrophone readouts
forty-eight hours ago.

She understood why.

The pressure suit felt wrong against her skin as she descended — wrong in
a way she couldn't name, like wearing clothes that belonged to someone who
had died wearing them. At 20,000 feet, the submersible's lights stopped
reaching the walls of the trench. At 30,000 feet, something reached back...

[story continues...]

The twist: The signal wasn't coming from the bottom.
It was coming from inside Mei. It always had been.

🔮 Advanced Features (Future Enhancements)
Phase 2 — Audio & Visual
FeatureImplementation🔊 Voice NarrationgTTS or ElevenLabs API to read stories aloud🖼 Horror Image GenerationDALL-E or Stable Diffusion API for cover art🎵 Ambient SoundHTML5 Audio API for background horror music
Phase 3 — Interactivity
FeatureImplementation🎮 Interactive Horror GameMulti-turn LLM conversation for branching narratives🤖 Storytelling ChatbotChatbot that plays characters in your story📖 Continue Story"Continue" button to extend any story🔗 Collaborative StoriesMultiple users add to the same story
Phase 4 — Personalization
FeatureImplementation👤 User ProfilesLogin system, personal story library📊 AnalyticsTrack most popular genres, locations, themes🏆 Story RatingUsers rate and share their best stories🎨 Custom GenresUsers define their own horror sub-genre rules

🧠 NLP Concepts Used
ConceptLibraryPurposeTokenizationNLTKSplit user prompt into individual words/sentencesStopword RemovalNLTKFilter out "the", "is", "at" to find meaningful wordsPOS TaggingNLTKIdentify nouns as potential story entitiesFrequency DistributionNLTKFind the most important keywords in the promptPrompt EngineeringCustomStructure prompts for maximum LLM story qualityText Post-processingregex/strClean and format the raw LLM output

📚 References & Resources

Streamlit Documentation
NLTK Documentation
Anthropic Claude API
OpenAI API Documentation
Prompt Engineering Guide
SQLite Python Tutorial


👨‍💻 Project Details

Project Title: AI Horror Story Generator using NLP and Generative AI
Domain: Artificial Intelligence, Natural Language Processing
Technology: Python, NLTK, Streamlit, LLM API, SQLite
Level: Final Year B.E./B.Tech Computer Science Engineering
Guide: [Your Guide's Name]
College: [Your College Name]