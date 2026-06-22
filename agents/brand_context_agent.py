import logging

class BrandContextAgent:
    """
    Agent 1: Brand Context Agent
    Responsibility: Retrieve and structure the selected client's profile.
    Enhances raw data with an AI-generated brand persona briefing to guide downstream agents.
    """
    def __init__(self, llm_client=None):
        self.llm_client = llm_client
        self.logs = []

    def log(self, message: str):
        self.logs.append(message)
        logging.info(f"[BrandContextAgent] {message}")

    def execute(self, client_profile: dict) -> dict:
        self.logs = []
        self.log(f"Initializing context extraction for client: {client_profile.get('name')}")
        
        name = client_profile.get("name", "Unknown Brand")
        industry = client_profile.get("industry", "Unknown Industry")
        audience = client_profile.get("audience", "General Public")
        brand_voice = client_profile.get("brand_voice", "Friendly, Professional")
        content_strategy = client_profile.get("content_strategy", "General updates")
        platforms = client_profile.get("platforms", [])
        
        # Structure the baseline data
        structured_context = {
            "name": name,
            "industry": industry,
            "audience": audience,
            "brand_voice": brand_voice,
            "content_strategy": content_strategy,
            "preferred_platforms": platforms,
            "brand_brief": f"A brand in the {industry} industry targeting {audience} using a {brand_voice} tone."
        }
        
        self.log("Raw brand parameters structured successfully.")

        if self.llm_client and self.llm_client.is_configured():
            self.log("Requesting Gemini to generate a professional brand persona briefing...")
            prompt = (
                f"Client Name: {name}\n"
                f"Industry: {industry}\n"
                f"Target Audience: {audience}\n"
                f"Brand Voice: {brand_voice}\n"
                f"Content Strategy: {content_strategy}\n\n"
                f"As the Brand Context Agent, analyze this raw brand profile and synthesize a 2-3 sentence "
                f"guideline for caption writers. Highlight how the voice relates to the target audience "
                f"and what topics should be prioritized. Do not write captions, just provide writing instructions."
            )
            
            try:
                system_instruction = (
                    "You are a Senior Brand Strategist. Your job is to analyze brand attributes and create "
                    "brief, actionable guidelines for copywriters."
                )
                briefing = self.llm_client.generate(
                    prompt=prompt,
                    system_instruction=system_instruction,
                    temperature=0.3
                )
                structured_context["brand_brief"] = briefing.strip()
                self.log("AI Brand Briefing generated successfully.")
            except Exception as e:
                self.log(f"AI Briefing generation failed: {str(e)}. Falling back to structured profile.")
        else:
            self.log("LLM Client not available or not configured. Using static profile briefing.")

        return structured_context
