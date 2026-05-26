"""Tavily-powered scholarship verification service.

Uses Tavily web search to confirm scholarship details against live web data,
then uses the LLM to compare and produce a verification report.
"""
import os
import json
import logging
from typing import Optional
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)


class TavilyVerifier:
    def __init__(self):
        self.api_key = os.getenv("TAVILY_API_KEY", "").strip()
        self._client = None

    @property
    def client(self):
        if self._client is None:
            if not self.api_key:
                raise RuntimeError("TAVILY_API_KEY is not set in .env")
            from tavily import TavilyClient
            self._client = TavilyClient(api_key=self.api_key)
        return self._client

    def search_scholarship(self, title: str, provider: str) -> dict:
        """Search the web for a scholarship and return raw results."""
        query = f"{title} {provider} scholarship official"
        try:
            response = self.client.search(
                query=query,
                search_depth="advanced",
                max_results=5,
                include_answer=True,
            )
            return response
        except Exception as e:
            logger.error(f"Tavily search failed for '{title}': {e}")
            return {"answer": None, "results": [], "error": str(e)}

    def verify_scholarship(self, scholarship_data: dict) -> dict:
        """Verify a single scholarship against live web data.
        
        Returns a verification report with:
        - verified: bool — overall authenticity
        - confidence: str — high/medium/low
        - findings: dict — field-by-field comparison
        - sources: list — URLs used for verification
        - summary: str — human-readable summary
        """
        from services.groq_service import llm_provider

        title = scholarship_data.get("title", "")
        provider_name = scholarship_data.get("provider_name", "")

        # Step 1: Search via Tavily
        search_result = self.search_scholarship(title, provider_name)

        if search_result.get("error"):
            return {
                "verified": False,
                "confidence": "none",
                "findings": {},
                "sources": [],
                "summary": f"Search failed: {search_result['error']}",
            }

        # Collect source URLs
        sources = [r.get("url", "") for r in search_result.get("results", []) if r.get("url")]

        # Compile search content for LLM
        search_content = search_result.get("answer", "") or ""
        for r in search_result.get("results", [])[:5]:
            search_content += f"\n\nSource: {r.get('url', '')}\n{r.get('content', '')}"

        # Step 2: Ask LLM to compare
        prompt = f"""You are a scholarship data verifier. Compare the scholarship data below against the web search results and determine if the scholarship is authentic and if the details are accurate.

SCHOLARSHIP DATA:
- Title: {scholarship_data.get('title', '')}
- Provider: {scholarship_data.get('provider_name', '')}
- Country: {scholarship_data.get('country', '')}
- Degree Levels: {scholarship_data.get('degree_levels', [])}
- Award Amount: {scholarship_data.get('award_amount', '')}
- Deadline: {scholarship_data.get('deadline', '')}
- Application URL: {scholarship_data.get('application_url', '')}
- Description: {scholarship_data.get('description', '')}
- Requirements: {scholarship_data.get('requirements', '')}
- Min GPA: {scholarship_data.get('min_gpa', 'Not specified')}
- Financial Need Required: {scholarship_data.get('financial_need_required', False)}
- Female Only: {scholarship_data.get('female_only', False)}

WEB SEARCH RESULTS:
{search_content[:4000]}

Respond ONLY with a JSON object (no markdown fences):
{{
  "verified": true/false,
  "confidence": "high" | "medium" | "low",
  "title_correct": true/false,
  "provider_correct": true/false,
  "country_correct": true/false,
  "degree_levels_correct": true/false,
  "award_amount_correct": true/false,
  "deadline_accurate": true/false,
  "url_valid": true/false,
  "description_accurate": true/false,
  "requirements_accurate": true/false,
  "corrections": {{
    "field_name": "corrected value (only include fields that need correction)"
  }},
  "summary": "Brief summary of findings"
}}"""

        try:
            llm_response = llm_provider.generate_json(prompt)
            if llm_response is None:
                llm_response = {}
        except Exception as e:
            logger.error(f"LLM verification failed for '{title}': {e}")
            llm_response = {
                "verified": False,
                "confidence": "low",
                "summary": f"LLM analysis failed: {str(e)}",
            }

        llm_response["sources"] = sources
        return llm_response

    def verify_batch(self, scholarships: list[dict]) -> list[dict]:
        """Verify multiple scholarships. Returns list of verification reports."""
        results = []
        for s in scholarships:
            report = self.verify_scholarship(s)
            report["scholarship_id"] = s.get("id")
            report["scholarship_title"] = s.get("title")
            results.append(report)
        return results


# Singleton
tavily_verifier = TavilyVerifier()
