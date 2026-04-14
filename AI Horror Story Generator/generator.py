"""
╔══════════════════════════════════════════════════════════════╗
║     AI HORROR STORY GENERATOR - Final Year CSE Project       ║
║     generator.py - NLP + LLM Story Generation Engine         ║
╚══════════════════════════════════════════════════════════════╝
 
This module is the brain of the project. It handles:
 
  1. NLP Pre-processing:
       - Tokenizes and analyzes the user's input prompt
       - Extracts keywords, entities, and sentiment
       - Builds a structured context object for the LLM
 
  2. Prompt Engineering:
       - Constructs a detailed system + user prompt for the LLM
       - Injects genre, location, length, and style constraints
       - Uses chain-of-thought structure for better outputs
 
  3. LLM API Integration:
       - Calls the Anthropic Claude API (or OpenAI if configured)
       - Handles API errors gracefully with fallback messages
 
  4. Post-processing:
       - Cleans and formats the raw LLM output
       - Extracts or generates a story title
       - Returns a structured result dict
 
NLP Libraries Used:
  - nltk  : tokenization, stopword removal, POS tagging
  - re    : regex-based text cleaning
  - os    : environment variable access for API keys
 
LLM APIs Supported (configure in .env):
  - Anthropic Claude API  (recommended)
  - OpenAI GPT-4 API      (alternative)
"""
 
import os
import re
import json
import nltk
from nltk.tokenize import word_tokenize, sent_tokenize
from nltk.corpus import stopwords
from nltk.probability import FreqDist
from dotenv import load_dotenv
 
# ─────────────────────────────────────────────────────────────
# Download required NLTK resources (runs only if not present)
# ─────────────────────────────────────────────────────────────
def _download_nltk_data():
    """Silently download NLTK data packages if not already present."""
    packages = ["punkt", "stopwords", "averaged_perceptron_tagger", "punkt_tab"]
    for pkg in packages:
        try:
            nltk.download(pkg, quiet=True)
        except Exception:
            pass  # If download fails, continue anyway
 
_download_nltk_data()
 
# Load environment variables from .env file
load_dotenv()
 
 
# ═════════════════════════════════════════════════════════════
# NLP PREPROCESSOR
# Analyzes the raw user prompt using NLP techniques
# ═════════════════════════════════════════════════════════════
class NLPPreprocessor:
    """
    Applies NLP techniques to extract useful information
    from the user's raw text prompt.
 
    Techniques applied:
      - Tokenization      : splits text into words/sentences
      - Stopword Removal  : removes common English filler words
      - Keyword Extraction: finds the most meaningful words
      - POS Tagging       : identifies nouns (potential entities)
      - Sentiment hint    : detects any emotional tone words
    """
 
    def __init__(self):
        # Load English stopwords (the, is, at, which, etc.)
        try:
            self.stop_words = set(stopwords.words("english"))
        except Exception:
            self.stop_words = set()
 
        # Horror-specific vocabulary for enrichment
        self.horror_vocab = {
            "dark", "blood", "death", "ghost", "shadow", "fear", "terror",
            "scream", "monster", "creature", "curse", "evil", "nightmare",
            "demon", "haunted", "murder", "dead", "corpse", "sacrifice",
            "ritual", "possession", "spirit", "apparition", "dread"
        }
 
    def process(self, raw_prompt: str) -> dict:
        """
        Run NLP pipeline on raw_prompt.
 
        Returns a dict with:
          - cleaned_text   : lowercased, punctuation-stripped text
          - tokens         : list of words
          - keywords       : top meaningful words (no stopwords)
          - nouns          : potential character/object names
          - horror_hits    : horror words already in the prompt
          - sentence_count : how many sentences in the prompt
        """
        # ── Step 1: Clean raw text ───────────────────────────
        cleaned = raw_prompt.lower().strip()
        cleaned = re.sub(r"[^a-zA-Z0-9\s.,!?']", "", cleaned)
 
        # ── Step 2: Tokenize into words ──────────────────────
        try:
            tokens = word_tokenize(cleaned)
        except Exception:
            tokens = cleaned.split()
 
        # ── Step 3: Remove stopwords to isolate keywords ─────
        meaningful_tokens = [
            t for t in tokens
            if t.isalpha() and t not in self.stop_words and len(t) > 2
        ]
 
        # ── Step 4: Frequency distribution → top keywords ────
        freq_dist = FreqDist(meaningful_tokens)
        keywords = [word for word, _ in freq_dist.most_common(10)]
 
        # ── Step 5: POS Tagging → extract Nouns ──────────────
        nouns = []
        try:
            pos_tags = nltk.pos_tag(meaningful_tokens)
            # NN = singular noun, NNP = proper noun, NNPS = plural proper noun
            nouns = [word for word, pos in pos_tags if pos in ("NN", "NNP", "NNPS")]
        except Exception:
            nouns = keywords[:3]
 
        # ── Step 6: Detect horror vocabulary in prompt ───────
        horror_hits = [t for t in tokens if t in self.horror_vocab]
 
        # ── Step 7: Count sentences ──────────────────────────
        try:
            sentence_count = len(sent_tokenize(raw_prompt))
        except Exception:
            sentence_count = raw_prompt.count(".") + 1
 
        return {
            "cleaned_text":   cleaned,
            "tokens":         tokens,
            "keywords":       keywords,
            "nouns":          nouns[:5],
            "horror_hits":    horror_hits,
            "sentence_count": sentence_count,
            "original":       raw_prompt
        }
 
 
# ═════════════════════════════════════════════════════════════
# PROMPT ENGINEER
# Builds structured prompts for the LLM from NLP analysis
# ═════════════════════════════════════════════════════════════
class PromptEngineer:
    """
    Converts structured user inputs + NLP analysis
    into an optimized prompt for the LLM API.
 
    Uses few-shot and chain-of-thought prompting techniques
    to guide the model toward high-quality horror narratives.
    """
 
    # Word count targets per length
    LENGTH_TARGETS = {
        "short":  "approximately 250-350 words",
        "medium": "approximately 550-700 words",
        "long":   "approximately 900-1100 words"
    }
 
    # Genre-specific writing style instructions
    GENRE_STYLES = {
        "Psychological Horror": (
            "Focus on unreliable narration, paranoia, and the disintegration "
            "of the protagonist's sanity. The horror should be ambiguous — "
            "the reader should question what is real."
        ),
        "Supernatural / Ghost": (
            "Build atmosphere through cold spots, flickering lights, shadows "
            "moving against the light, and whispers from empty rooms. "
            "The ghost should have a tragic or malevolent backstory."
        ),
        "Zombie / Apocalyptic": (
            "Emphasize survival desperation, the loss of humanity, and the "
            "horror of watching loved ones turn. Society has collapsed."
        ),
        "Slasher / Thriller": (
            "Use short, punchy sentences during action scenes. Build tension "
            "through isolation, cat-and-mouse chase, and the hunter's "
            "methodical, merciless nature."
        ),
        "Sci-Fi Horror": (
            "Ground the horror in plausible science gone wrong — genetic "
            "mutation, alien biology, rogue AI, or dimensional anomalies. "
            "The unknown nature of the threat amplifies the fear."
        ),
        "Occult / Dark Fantasy": (
            "Use archaic, ritualistic language for incantations. "
            "Describe forbidden knowledge, ancient gods, and the terrible "
            "price of dabbling with forces beyond human comprehension."
        ),
        "Lovecraftian / Cosmic": (
            "The horror is the insignificance of humanity against incomprehensible "
            "ancient entities. Describe madness-inducing geometry, colors that "
            "don't exist, and creatures that cannot be fully perceived."
        ),
    }
 
    def build_system_prompt(self) -> str:
        """Returns the LLM system role instruction."""
        return (
            "You are a master horror fiction writer — a dark literary craftsman "
            "whose stories have won the Bram Stoker Award five times. "
            "You write in the tradition of Stephen King, Shirley Jackson, "
            "H.P. Lovecraft, and Edgar Allan Poe. "
            "Your prose is evocative, atmospheric, and psychologically unsettling. "
            "You never use clichés without subverting them. "
            "You always output ONLY the story — no commentary, no disclaimers, "
            "no metadata. Begin directly with the story title on the first line "
            "in TITLE CASE, then a blank line, then the story text."
        )
 
    def build_user_prompt(
        self,
        nlp_result: dict,
        genre: str,
        location: str,
        num_characters: int,
        length: str,
        atmosphere: str,
        add_twist: bool,
        add_cliffhanger: bool,
        gore_level: int,
        perspective: str
    ) -> str:
        """
        Assemble the full user-facing prompt from all inputs.
 
        This is the most important function — the quality of the
        story depends almost entirely on prompt quality.
        """
 
        # Get style guide for the selected genre
        genre_style = self.GENRE_STYLES.get(genre, "Write a deeply unsettling horror story.")
 
        # Build keyword context from NLP analysis
        kw_str = ", ".join(nlp_result["keywords"][:6]) if nlp_result["keywords"] else "unknown"
 
        # Twist/cliffhanger instruction
        ending_instruction = ""
        if add_twist and add_cliffhanger:
            ending_instruction = (
                "End with BOTH a shocking twist that recontextualizes everything "
                "that came before AND an open cliffhanger that leaves the reader "
                "unsettled and unable to sleep."
            )
        elif add_twist:
            ending_instruction = (
                "End with a shocking twist ending that recontextualizes the "
                "entire story in a new, horrifying light."
            )
        elif add_cliffhanger:
            ending_instruction = (
                "End on a chilling cliffhanger — the danger is not resolved, "
                "the worst may be yet to come."
            )
        else:
            ending_instruction = (
                "End with a haunting, memorable final line that will stay "
                "with the reader long after they finish."
            )
 
        # Assemble the full prompt using structured sections
        prompt = f"""Write a {genre} horror story with the following specifications:
 
PREMISE (User's Idea):
{nlp_result['original']}
 
STORY PARAMETERS:
- Genre Style: {genre_style}
- Setting / Location: {location}
- Number of Characters: {num_characters} distinct character(s)
- Target Length: {self.LENGTH_TARGETS.get(length, '500 words')}
- Atmosphere / Tone: {atmosphere}
- Gore Level: {gore_level}/10 (0 = psychological horror only, 10 = extreme graphic violence)
- Narrative Perspective: {perspective}
- Key Themes (extracted by NLP): {kw_str}
 
NARRATIVE REQUIREMENTS:
1. Open with an immediately gripping first sentence — no slow buildup.
2. Establish the setting with at least two vivid sensory details (smell, sound, texture, temperature).
3. Give each character a distinct voice and a clear reason to be in this situation.
4. Build dread progressively — escalate the horror in at least three distinct beats.
5. {ending_instruction}
 
STYLE RULES:
- Vary sentence length: mix short, punchy sentences with longer, winding ones.
- Use "show don't tell" — never write "she was scared"; write what her body did.
- Favor concrete, specific images over vague abstractions.
- Use at least one piece of genuine, unsettling dialogue.
- The horror should feel earned and logical within the story's internal rules.
 
OUTPUT FORMAT:
Line 1: Story Title (Title Case, no quotes, no prefix like "Title:")
Line 2: (blank line)
Line 3 onward: The story text
 
Begin now."""
 
        return prompt
 
 
# ═════════════════════════════════════════════════════════════
# HORROR STORY GENERATOR
# Main class that orchestrates NLP → Prompt → LLM → Output
# ═════════════════════════════════════════════════════════════
class HorrorStoryGenerator:
    """
    The main orchestrator class for the Horror Story Generator.
 
    Pipeline:
      User Input
         ↓
      NLPPreprocessor.process()     ← tokenize, extract keywords
         ↓
      PromptEngineer.build_prompt() ← craft the LLM prompt
         ↓
      _call_llm_api()               ← call Claude / OpenAI API
         ↓
      _post_process()               ← clean and format output
         ↓
      Return { success, title, story }
    """
 
    def __init__(self):
        self.nlp = NLPPreprocessor()
        self.prompt_eng = PromptEngineer()
 
        # Load API keys from environment
        self.anthropic_key = os.getenv("ANTHROPIC_API_KEY", "")
        self.groq_key       = os.getenv("GROQ_API_KEY", "")
        self.openai_key     = os.getenv("OPENAI_API_KEY", "")
 
        # Decide which API to use
        if self.anthropic_key:
            self.api_backend = "anthropic"
        elif self.groq_key:
            self.api_backend = "groq"
        elif self.openai_key:
            self.api_backend = "openai"
        else:
            self.api_backend = "demo"  # Demo mode: returns sample story
 
    def generate_story(
        self,
        prompt: str,
        genre: str = "Supernatural / Ghost",
        location: str = "Haunted Victorian Mansion",
        num_characters: int = 2,
        length: str = "medium",
        atmosphere: str = "Terrifying",
        add_twist: bool = True,
        add_cliffhanger: bool = False,
        gore_level: int = 5,
        perspective: str = "Third Person"
    ) -> dict:
        """
        Main public method. Runs the full generation pipeline.
 
        Returns:
          {
            "success": True/False,
            "title":   "Story Title",
            "story":   "Full story text...",
            "error":   "Error message (if success=False)"
          }
        """
        try:
            # ── Step 1: NLP Analysis ─────────────────────────
            nlp_result = self.nlp.process(prompt)
 
            # ── Step 2: Build Prompts ────────────────────────
            system_prompt = self.prompt_eng.build_system_prompt()
            user_prompt   = self.prompt_eng.build_user_prompt(
                nlp_result, genre, location, num_characters,
                length, atmosphere, add_twist, add_cliffhanger,
                gore_level, perspective
            )
 
            # ── Step 3: Call LLM API ─────────────────────────
            raw_output = self._call_llm_api(system_prompt, user_prompt)
 
            # ── Step 4: Post-process ─────────────────────────
            title, story = self._post_process(raw_output)
 
            return {"success": True, "title": title, "story": story, "error": ""}
 
        except Exception as e:
            return {
                "success": False,
                "title":   "Generation Failed",
                "story":   "",
                "error":   str(e)
            }
 
    # ──────────────────────────────────────────────────────────
    # PRIVATE: LLM API CALLER
    # ──────────────────────────────────────────────────────────
    def _call_llm_api(self, system_prompt: str, user_prompt: str) -> str:
        """
        Route to the appropriate LLM backend based on available API key.
 
        Supported backends:
          - anthropic : Claude 3 Haiku/Sonnet via Anthropic SDK
          - groq      : Groq API (OpenAI-compatible)
          - openai    : GPT-3.5 / GPT-4 via OpenAI SDK
          - demo      : Returns a hardcoded sample (no API key needed)
        """
        if self.api_backend == "anthropic":
            return self._call_anthropic(system_prompt, user_prompt)
        elif self.api_backend == "groq":
            return self._call_groq(system_prompt, user_prompt)
        elif self.api_backend == "openai":
            return self._call_openai(system_prompt, user_prompt)
        else:
            return self._demo_story()
 
    def _call_anthropic(self, system_prompt: str, user_prompt: str) -> str:
        """
        Call the Anthropic Claude API.
        Requires: pip install anthropic
        """
        try:
            import anthropic
 
            # Initialize Anthropic client
            client = anthropic.Anthropic(api_key=self.anthropic_key)
 
            # Make the API call
            message = client.messages.create(
                model="claude-3-haiku-20240307",  # Fast + affordable model
                max_tokens=1500,
                system=system_prompt,
                messages=[
                    {"role": "user", "content": user_prompt}
                ]
            )
 
            # Extract text from response
            return message.content[0].text
 
        except ImportError:
            raise Exception(
                "Anthropic SDK not installed. Run: pip install anthropic"
            )
 
    def _call_openai(self, system_prompt: str, user_prompt: str) -> str:
        """
        Call the OpenAI GPT API.
        Requires: pip install openai
        """
        try:
            from openai import OpenAI
 
            # Initialize OpenAI client
            client = OpenAI(api_key=self.openai_key)
 
            # Make the API call
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",  # Or "gpt-4" for better quality
                max_tokens=1500,
                temperature=0.9,       # Higher = more creative
                messages=[
                    {"role": "system",  "content": system_prompt},
                    {"role": "user",    "content": user_prompt}
                ]
            )
 
            return response.choices[0].message.content
 
        except ImportError:
            raise Exception(
                "OpenAI SDK not installed. Run: pip install openai"
            )
 
    def _call_groq(self, system_prompt: str, user_prompt: str) -> str:
        """
        Call the Groq API (OpenAI-compatible).
        Requires: pip install openai
        """
        try:
            from openai import OpenAI
 
            # Initialize Groq client (uses OpenAI SDK with custom base URL)
            client = OpenAI(
                api_key=self.groq_key,
                base_url="https://api.groq.com/openai/v1"
            )
 
            # Make the API call
            response = client.chat.completions.create(
                model="llama-3.1-8b-instant",  # Groq model
                max_tokens=1500,
                temperature=0.9,       # Higher = more creative
                messages=[
                    {"role": "system",  "content": system_prompt},
                    {"role": "user",    "content": user_prompt}
                ]
            )
 
            return response.choices[0].message.content
 
        except ImportError:
            raise Exception(
                "OpenAI SDK not installed. Run: pip install openai"
            )
 
    def _demo_story(self) -> str:
        """
        Returns a sample story when no API key is configured.
        This lets students run and demo the project without an API key.
        """
        return """The Watcher In Room 214
 
The phone rang at 3:17 AM.
 
Sarah had been awake anyway, sitting cross-legged on the hotel bed, staring at the door to the bathroom. The door that had been closed when she checked in. The door she hadn't closed.
 
She answered the phone.
 
Silence. Then — breathing.
 
"Hello?" Her voice came out smaller than she intended, swallowed by the dead air of the room. The air conditioning had stopped at midnight, and the room had grown thick and warm and wrong in a way she couldn't articulate.
 
More breathing. Slow. Patient. Like something that had been waiting a very long time and had learned not to hurry.
 
"Who is this?"
 
The line clicked dead.
 
Sarah sat motionless, phone still pressed to her ear, the dial tone drilling into her skull. She was on the fourth floor. She had checked before booking — fourth floor, away from the street noise, away from the elevator. No one could reach the window. She had been careful.
 
She always was.
 
The bathroom door opened one inch.
 
No movement. No silhouette in the gap. Just the faint smell of something she couldn't name — copper and old flowers and the specific stillness of a room that had held a secret for too long.
 
Her phone buzzed.
 
A text. From her own number.
 
Four words.
 
*Don't look under you.*
 
Sarah looked down.
 
The hand that closed around her ankle was cold as a November grave, and the sound that came out of Sarah's throat was not a scream — it was something older, something that bypassed language entirely.
 
The phone rang again.
 
This time, she didn't answer."""
 
    # ──────────────────────────────────────────────────────────
    # PRIVATE: POST-PROCESSOR
    # ──────────────────────────────────────────────────────────
    def _post_process(self, raw_output: str) -> tuple[str, str]:
        """
        Clean and structure the raw LLM output.
 
        The LLM is instructed to put the title on line 1 and
        the story on subsequent lines. This function:
          1. Strips surrounding whitespace
          2. Extracts the first line as the title
          3. Cleans any unwanted prefixes (Title:, #, etc.)
          4. Returns (title, story_body)
        """
        raw = raw_output.strip()
 
        # Split into lines
        lines = raw.split("\n")
 
        # Remove any leading empty lines
        while lines and not lines[0].strip():
            lines.pop(0)
 
        if not lines:
            return ("Untitled Horror Story", raw)
 
        # ── Extract title from line 1 ──────────────────────
        title_line = lines[0].strip()
 
        # Remove common prefixes the model might add
        for prefix in ["Title:", "TITLE:", "# ", "## ", "**", "__"]:
            if title_line.startswith(prefix):
                title_line = title_line[len(prefix):].strip()
 
        # Remove trailing markdown bold markers
        title_line = title_line.strip("*_#").strip()
 
        # ── Rest is the story body ─────────────────────────
        story_lines = lines[1:]
 
        # Remove the blank separator line if present
        if story_lines and not story_lines[0].strip():
            story_lines.pop(0)
 
        story_body = "\n".join(story_lines).strip()
 
        # If the model somehow merged title+story, use a fallback title
        if not story_body:
            story_body = raw
            title_line = "A Horror Story"
 
        return (title_line, story_body)


# ═════════════════════════════════════════════════════════════
# MAIN EXECUTION (for testing)
# ═════════════════════════════════════════════════════════════
if __name__ == "__main__":
    # Initialize the generator
    gen = HorrorStoryGenerator()
 
    # Generate a demo story
    result = gen.generate_story(
        prompt="A mirror that shows your death",
        genre="Supernatural / Ghost",
        location="Old Victorian Mansion",
        num_characters=2,
        length="short",
        atmosphere="Eerie and Foreboding",
        add_twist=True,
        add_cliffhanger=False
    )
 
    # Print the result
    if result["success"]:
        print(f"Title: {result['title']}")
        print("\n" + "="*50 + "\n")
        print(result["story"])
    else:
        print(f"Error: {result['error']}")