import os
import json
import streamlit as st
import plotly.graph_objects as go
from dotenv import load_dotenv

# Load environment variables from .env if present
load_dotenv()

# Import agents and central client
from agents.llm_client import GeminiClient
from agents.brand_context_agent import BrandContextAgent
from agents.caption_generator_agent import CaptionGeneratorAgent
from agents.hashtag_generator_agent import HashtagGeneratorAgent
from agents.quality_review_agent import QualityReviewAgent

# Page Configuration
st.set_page_config(
    page_title="Brightstar AI Caption Assistant",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Premium Styles (Glassmorphism & Harmonious Palettes)
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap');

/* Typography override */
html, body, [class*="css"] {
    font-family: 'Outfit', sans-serif;
}

/* Main title styling */
.main-title {
    background: linear-gradient(135deg, #6366f1 0%, #a855f7 50%, #ec4899 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-weight: 700;
    font-size: 2.8rem;
    margin-bottom: 5px;
}

.subtitle {
    color: #6b7280;
    font-size: 1.1rem;
    margin-bottom: 2rem;
}

/* Client Card styling */
.client-card {
    background-color: rgba(17, 24, 39, 0.03);
    border: 1px solid rgba(229, 231, 235, 0.8);
    border-radius: 16px;
    padding: 24px;
    margin-bottom: 20px;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

[data-theme="dark"] .client-card {
    background-color: rgba(31, 41, 55, 0.3);
    border: 1px solid rgba(75, 85, 99, 0.4);
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.2);
}

.client-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
    border-color: #6366f1;
}

.card-title {
    font-size: 1.4rem;
    font-weight: 600;
    color: #1e1b4b;
    margin-bottom: 8px;
}

[data-theme="dark"] .card-title {
    color: #f3f4f6;
}

.card-tag {
    background-color: rgba(99, 102, 241, 0.1);
    color: #4f46e5;
    font-size: 0.75rem;
    font-weight: 600;
    padding: 4px 10px;
    border-radius: 20px;
    display: inline-block;
    margin-bottom: 12px;
    border: 1px solid rgba(99, 102, 241, 0.2);
}

[data-theme="dark"] .card-tag {
    background-color: rgba(99, 102, 241, 0.2);
    color: #c7d2fe;
}

.platform-badge {
    background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%);
    color: white;
    border-radius: 20px;
    padding: 3px 12px;
    font-size: 0.75rem;
    font-weight: 500;
    margin-right: 6px;
    display: inline-block;
}

/* Caption Output Card */
.output-card {
    border-left: 5px solid #6366f1;
    background-color: rgba(255, 255, 255, 0.8);
    border-radius: 12px;
    padding: 24px;
    margin-bottom: 24px;
    box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.05);
}

[data-theme="dark"] .output-card {
    background-color: rgba(17, 24, 39, 0.4);
    border-left: 5px solid #a855f7;
    box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.3);
}

.option-badge {
    background-color: #6366f1;
    color: white;
    font-size: 0.9rem;
    font-weight: 700;
    padding: 4px 12px;
    border-radius: 8px;
    margin-bottom: 12px;
    display: inline-block;
}

.caption-text {
    font-size: 1.05rem;
    line-height: 1.6;
    color: #1f2937;
    white-space: pre-wrap;
    background-color: rgba(249, 250, 251, 0.8);
    padding: 16px;
    border-radius: 8px;
    border: 1px dashed rgba(156, 163, 175, 0.4);
    margin-bottom: 16px;
}

[data-theme="dark"] .caption-text {
    color: #e5e7eb;
    background-color: rgba(31, 41, 55, 0.5);
    border: 1px dashed rgba(75, 85, 99, 0.6);
}

.hashtag-container {
    margin-bottom: 16px;
}

.hashtag-pill {
    background-color: rgba(16, 185, 129, 0.1);
    color: #059669;
    border: 1px solid rgba(16, 185, 129, 0.2);
    border-radius: 8px;
    padding: 4px 10px;
    font-size: 0.85rem;
    font-weight: 500;
    margin-right: 6px;
    margin-bottom: 6px;
    display: inline-block;
}

[data-theme="dark"] .hashtag-pill {
    background-color: rgba(16, 185, 129, 0.2);
    color: #a7f3d0;
}

</style>
""", unsafe_allow_html=True)

# Data Persistence Functions
CLIENTS_FILE = "data/clients.json"

def load_clients():
    if not os.path.exists(CLIENTS_FILE):
        return []
    try:
        with open(CLIENTS_FILE, "r") as f:
            return json.load(f)
    except Exception:
        return []

def save_clients(clients):
    try:
        os.makedirs(os.path.dirname(CLIENTS_FILE), exist_ok=True)
        with open(CLIENTS_FILE, "w") as f:
            json.dump(clients, f, indent=2)
        return True
    except Exception:
        return False

# Initialize Session State
if "navigation" not in st.session_state:
    st.session_state.navigation = "Clients"
if "generation_results" not in st.session_state:
    st.session_state.generation_results = None

# Sidebar Section
st.sidebar.markdown(
    """
    <div style='text-align: center; padding: 15px 0 5px 0;'>
        <h2 style='color: #6366f1; font-weight: 700; margin-bottom: 5px; font-size: 1.8rem;'>Brightstar AI</h2>
        <p style='color: #6b7280; font-size: 0.85rem; letter-spacing: 1px; text-transform: uppercase;'>Caption Assistant</p>
    </div>
    <hr style='margin-top: 10px; margin-bottom: 20px;' />
    """, 
    unsafe_allow_html=True
)

# API Configurations
st.sidebar.subheader("Gemini API Configuration")

# Check for environment variable
env_api_key = os.environ.get("GEMINI_API_KEY", "")
api_key_placeholder = "••••••••••••••••" if env_api_key else "Enter your Gemini API Key..."

custom_api_key = st.sidebar.text_input(
    "Gemini API Key", 
    type="password", 
    value="", 
    placeholder=api_key_placeholder,
    help="Provided API key overrides the GEMINI_API_KEY environment variable. Obtain keys from Google AI Studio."
)

selected_model = st.sidebar.text_input(
    "Model Name", 
    value=os.environ.get("GEMINI_MODEL", "gemini-3.1-flash-lite"),
    help="Defaults to gemini-3.1-flash-lite. You can change this to any valid model such as gemini-1.5-flash or gemini-2.5-pro."
)

# Instantiate the Gemini client
api_key_to_use = custom_api_key.strip() if custom_api_key.strip() else env_api_key
gemini_client = GeminiClient(api_key=api_key_to_use, model=selected_model)

# Navigation Menu
st.sidebar.subheader("Navigation")
nav_selection = st.sidebar.radio(
    "Go To",
    ["Clients", "Generate Captions"],
    label_visibility="collapsed"
)
st.session_state.navigation = nav_selection

# Display System Status
st.sidebar.markdown("<br><hr/>", unsafe_allow_html=True)
if gemini_client.is_configured():
    st.sidebar.success("Gemini API Connected")
else:
    st.sidebar.warning("API Key Missing. Please set in environment or sidebar.")

# ----------------------------------------------------
# PAGE 1: CLIENTS
# ----------------------------------------------------
if st.session_state.navigation == "Clients":
    st.markdown("<h1 class='main-title'>Brand Profiles</h1>", unsafe_allow_html=True)
    st.markdown("<p class='subtitle'>Manage client brand attributes, audiences, and platform preferences.</p>", unsafe_allow_html=True)

    clients = load_clients()

    # Form to Add New Client
    with st.expander("Add New Client Profile", expanded=False):
        with st.form("add_client_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                name = st.text_input("Client/Brand Name*", placeholder="e.g. Sunny Juice Co")
                industry = st.text_input("Industry*", placeholder="e.g. Food & Beverage")
                audience = st.text_input("Target Audience*", placeholder="e.g. Health-conscious moms 25-45")
            with col2:
                brand_voice = st.text_input("Brand Voice*", placeholder="e.g. Vibrant, Healthy, Informative")
                content_strategy = st.text_input("Content Strategy*", placeholder="e.g. Recipe ideas, wellness tips, discounts")
                platforms = st.multiselect(
                    "Preferred Platforms*",
                    ["Instagram", "Facebook", "TikTok", "LinkedIn", "Twitter/X"],
                    default=["Instagram"]
                )
            
            submit_button = st.form_submit_button("Save Client Profile")
            if submit_button:
                if not name or not industry or not audience or not brand_voice or not content_strategy or not platforms:
                    st.error("Please fill out all fields marked with *.")
                else:
                    new_client = {
                        "name": name,
                        "industry": industry,
                        "audience": audience,
                        "brand_voice": brand_voice,
                        "content_strategy": content_strategy,
                        "platforms": platforms
                    }
                    clients.append(new_client)
                    if save_clients(clients):
                        st.success(f"Successfully saved brand profile for '{name}'!")
                        # Rerun to show update
                        st.rerun()
                    else:
                        st.error("Failed to write to database file.")

    # Display Existing Clients
    if not clients:
        st.info("No client profiles found. Use the form above to add your first client!")
    else:
        st.subheader("Current Client Directory")
        # Split clients into 3 columns for responsive layout
        cols = st.columns(3)
        for i, client in enumerate(clients):
            col_to_use = cols[i % 3]
            with col_to_use:
                # Custom CSS card injection
                platforms_html = "".join([f"<span class='platform-badge'>{plat}</span>" for plat in client.get("platforms", [])])
                
                card_html = f"""
                <div class="client-card">
                    <span class="card-tag">{client.get('industry', 'General')}</span>
                    <div class="card-title">{client.get('name')}</div>
                    <p style="font-size: 0.9rem; margin-bottom: 8px;"><strong>Target:</strong> {client.get('audience')}</p>
                    <p style="font-size: 0.9rem; margin-bottom: 8px;"><strong>Voice:</strong> {client.get('brand_voice')}</p>
                    <p style="font-size: 0.9rem; margin-bottom: 12px;"><strong>Strategy:</strong> {client.get('content_strategy')}</p>
                    <div style="margin-top: 8px;">{platforms_html}</div>
                </div>
                """
                st.markdown(card_html, unsafe_allow_html=True)

# ----------------------------------------------------
# PAGE 2: GENERATE CAPTIONS
# ----------------------------------------------------
elif st.session_state.navigation == "Generate Captions":
    st.markdown("<h1 class='main-title'>Generate Brand Captions</h1>", unsafe_allow_html=True)
    st.markdown("<p class='subtitle'>Select a client brand and define your post goals to orchestrate the caption pipeline.</p>", unsafe_allow_html=True)

    clients = load_clients()

    if not clients:
        st.warning("Please configure at least one client profile under 'Clients' before generating captions.")
    else:
        # Configuration Fields
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.subheader("Pipeline Input Settings")
            # Client selection dropdown
            client_names = [c.get("name") for c in clients]
            selected_client_name = st.selectbox("Select Client Brand", client_names)
            selected_client = next(c for c in clients if c.get("name") == selected_client_name)

            # Available platforms based on client profile
            client_plats = selected_client.get("platforms", ["Instagram"])
            selected_platform = st.selectbox("Target Platform", client_plats)

            # Content Parameters
            post_topic = st.text_area("Post Topic*", placeholder="e.g. Tips on how to keep hair moisturized during summer heat.")
            promotion = st.text_input("Promotion/Offer (Optional)", placeholder="e.g. 15% off summer conditioning kits.")
            cta = st.text_input("Call To Action (Optional)", placeholder="e.g. Click the link in bio to book.")

            generate_clicked = st.button("Run Multi-Agent Workflow", width="stretch")

        with col2:
            st.subheader("Multi-Agent Execution & Outputs")
            
            if generate_clicked:
                if not post_topic:
                    st.error("Please supply a Post Topic to begin caption generation.")
                elif not gemini_client.is_configured():
                    st.error("Gemini API key is not configured. Please supply an API key in the sidebar.")
                else:
                    # Instantiate Agents
                    agent_brand = BrandContextAgent(gemini_client)
                    agent_caption = CaptionGeneratorAgent(gemini_client)
                    agent_hashtag = HashtagGeneratorAgent(gemini_client)
                    agent_review = QualityReviewAgent(gemini_client)

                    # Multi-agent Pipeline execution
                    status_placeholder = st.empty()

                    # Step 1: Brand Context Retrieval
                    status_placeholder.info("Running Agent 1: Brand Context Agent...")
                    brand_context = agent_brand.execute(selected_client)

                    # Step 2: Caption Generation
                    status_placeholder.info("Running Agent 2: Caption Generator Agent...")
                    caption_options = agent_caption.execute(
                        brand_context=brand_context,
                        platform=selected_platform,
                        topic=post_topic,
                        promotion=promotion,
                        cta=cta
                    )

                    # Step 3 & 4: Hashtag Generation and Quality Review (Option by Option)
                    final_outputs = []
                    for idx, option in enumerate(caption_options):
                        option_letter = option.get("option", chr(65 + idx)) # A, B, C
                        caption_text = option.get("caption", "")

                        status_placeholder.info(f"Running Agents 3 & 4 for Option {option_letter}...")
                        
                        # Generate Hashtags
                        hashtags = agent_hashtag.execute(
                            industry=brand_context.get("industry"),
                            platform=selected_platform,
                            caption_content=caption_text
                        )

                        # Perform Review
                        review = agent_review.execute(
                            brand_context=brand_context,
                            platform=selected_platform,
                            caption_text=caption_text,
                            hashtags=hashtags
                        )

                        final_outputs.append({
                            "option": option_letter,
                            "caption": caption_text,
                            "hashtags": hashtags,
                            "review": review
                        })

                    # Success and Save results in session state
                    status_placeholder.success("Multi-agent execution completed successfully!")
                    st.session_state.generation_results = final_outputs

            # Display Outputs if available
            if st.session_state.generation_results:
                st.subheader("Generated Caption Strategy Options")
                
                # Render results
                for result in st.session_state.generation_results:
                    option_letter = result.get("option")
                    caption_text = result.get("caption")
                    hashtags = result.get("hashtags", [])
                    review = result.get("review", {})

                    st.markdown(
                        f"""
                        <div class="output-card">
                            <span class="option-badge">Option {option_letter}</span>
                            <div class="caption-text">{caption_text}</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                    # Hashtags layout
                    st.markdown("**Generated Hashtags:**")
                    hashtags_html = "".join([f"<span class='hashtag-pill'>{tag}</span>" for tag in hashtags])
                    st.markdown(f"<div class='hashtag-container'>{hashtags_html}</div>", unsafe_allow_html=True)

                    # Quality Review Layout
                    st.markdown("**Quality Auditor Score Card:**")
                    score_col1, score_col2 = st.columns([1, 2])
                    
                    overall = review.get("overall_score", 8.0)
                    score_class = "score-high" if overall >= 8 else ("score-medium" if overall >= 6 else "score-low")
                    
                    with score_col1:
                        st.markdown(
                            f"""
                            <div style='text-align: center; border: 1px solid rgba(156,163,175,0.3); border-radius: 12px; padding: 12px;'>
                                <span style='font-size: 0.85rem; color: #6b7280; text-transform: uppercase;'>Overall Rating</span>
                                <div class='score-badge {score_class}' style='font-size: 1.8rem; padding: 5px 15px; margin: 10px auto 5px auto; width: fit-content;'>{overall}</div>
                                <span style='font-size: 0.8rem; color: #4b5563; font-style: italic;'>Out of 10.0</span>
                            </div>
                            """,
                            unsafe_allow_html=True
                        )
                        st.info(f"**Auditor Summary:**\n{review.get('summary', 'Good post overall.')}")

                    with score_col2:
                        # Render simple Plotly Horizontal Bar Chart for granular scores
                        fig = go.Figure(go.Bar(
                            x=[
                                review.get("voice_score", 8),
                                review.get("audience_score", 8),
                                review.get("platform_score", 8),
                                review.get("cta_score", 8)
                            ],
                            y=['Brand Voice', 'Audience Fit', 'Platform Opt', 'CTA Presence'],
                            orientation='h',
                            marker_color=['#6366f1', '#a855f7', '#3b82f6', '#10b981'],
                            text=[
                                f"{review.get('voice_score', 8)}/10",
                                f"{review.get('audience_score', 8)}/10",
                                f"{review.get('platform_score', 8)}/10",
                                f"{review.get('cta_score', 8)}/10"
                            ],
                            textposition='auto',
                            hovertemplate='%{y}: %{x}/10<extra></extra>'
                        ))
                        fig.update_layout(
                            margin=dict(l=10, r=10, t=10, b=10),
                            height=160,
                            xaxis=dict(range=[0, 10], showgrid=False),
                            yaxis=dict(autorange="reversed"),
                            paper_bgcolor='rgba(0,0,0,0)',
                            plot_bgcolor='rgba(0,0,0,0)'
                        )
                        st.plotly_chart(fig, width="stretch", config={'displayModeBar': False}, key=f"plotly_chart_{option_letter}")

                    # Expand review explanations
                    with st.expander(f"Detailed Evaluation Breakdown - Option {option_letter}"):
                        st.markdown(f"**Brand Voice Alignment ({review.get('voice_score')}/10):**\n{review.get('voice_feedback')}")
                        st.markdown(f"**Audience Fit ({review.get('audience_score')}/10):**\n{review.get('audience_feedback')}")
                        st.markdown(f"**Platform Optimization ({review.get('platform_score')}/10):**\n{review.get('platform_feedback')}")
                        st.markdown(f"**CTA Presence ({review.get('cta_score')}/10):**\n{review.get('cta_feedback')}")
                    
                    st.markdown("<hr style='margin-top: 15px; margin-bottom: 25px;' />", unsafe_allow_html=True)
            else:
                st.info("Input post parameter details on the left, and start the multi-agent workflow to observe generating options.")
