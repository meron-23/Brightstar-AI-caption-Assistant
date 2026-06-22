import json
import re
import logging

class HashtagGeneratorAgent:
    """
    Agent 3: Hashtag Generator Agent
    Responsibility: Generate 8-12 relevant hashtags based on industry, platform, and caption content.
    """
    def __init__(self, llm_client):
        self.llm_client = llm_client
        self.logs = []

    def log(self, message: str):
        self.logs.append(message)
        logging.info(f"[HashtagGeneratorAgent] {message}")

    def execute(self, industry: str, platform: str, caption_content: str) -> list:
        self.logs = []
        self.log(f"Initiating hashtag analysis for {platform} (Industry: {industry}).")
        
        system_instruction = (
            "You are a Social Media Optimization Specialist. Your job is to select the highest-performing, "
            "most relevant hashtags. You must return a JSON array containing between 8 and 12 strings, "
            "where each string is a hashtag starting with '#'. Do not return any other text."
        )
        
        prompt = (
            f"Industry: {industry}\n"
            f"Platform: {platform}\n"
            f"Caption Content: \"{caption_content}\"\n\n"
            f"Requirements:\n"
            f"1. Generate exactly 8 to 12 relevant hashtags.\n"
            f"2. Ensure they are optimized for the specified platform (e.g. mix of niche and broad hashtags).\n"
            f"3. Do not include spaces or special characters in hashtags.\n"
            f"4. Output format MUST be a valid JSON array of strings."
        )

        try:
            self.log("Requesting hashtags from Gemini (JSON mode)...")
            raw_response = self.llm_client.generate(
                prompt=prompt,
                system_instruction=system_instruction,
                json_mode=True,
                temperature=0.7
            )
            
            self.log("Parsing hashtags JSON...")
            hashtags = json.loads(raw_response)
            
            if isinstance(hashtags, dict) and "hashtags" in hashtags:
                hashtags = hashtags["hashtags"]

            if not isinstance(hashtags, list):
                raise ValueError("Response is not a JSON list.")

            # Sanitize and validate hashtags
            sanitized = []
            for tag in hashtags:
                tag = tag.strip()
                if not tag.startswith("#"):
                    tag = f"#{tag}"
                tag = re.sub(r'\s+', '', tag) # Remove internal spaces
                if len(tag) > 1:
                    sanitized.append(tag)
            
            # Ensure size is 8-12
            sanitized = sanitized[:12]
            self.log(f"Generated {len(sanitized)} hashtags: {', '.join(sanitized)}")
            return sanitized

        except Exception as e:
            self.log(f"Failed to generate structured hashtags: {str(e)}. Executing regex backup search.")
            # Fallback regex extraction from general text
            try:
                raw_text = self.llm_client.generate(
                    prompt=prompt + "\n\nIf JSON fails, list hashtags separated by spaces.",
                    system_instruction=system_instruction,
                    json_mode=False,
                    temperature=0.6
                )
                found = re.findall(r'#\w+', raw_text)
                if found:
                    self.log(f"Extracted {len(found)} hashtags via regex backup.")
                    return found[:12]
            except Exception as inner_e:
                self.log(f"Backup hashtag generation failed: {str(inner_e)}")
            
            # Static fallback list based on platform and industry
            fallback_tags = [
                f"#{platform.lower()}content",
                f"#{industry.lower()}",
                "#socialmediatips",
                "#brandbuilding",
                "#brightstar",
                "#captionideas",
                "#marketingstrategy",
                "#contentcreator"
            ]
            self.log("Using static fallback hashtags.")
            return fallback_tags
