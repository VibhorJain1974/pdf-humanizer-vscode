"""
Rephrasy API Module
Handles AI detection and humanization via Rephrasy API
"""

import requests
import time
from colorama import Fore, Style


class RephraslyAPI:
    """Client for Rephrasy Humanizer and Detector APIs"""
    
    HUMANIZER_URL = "https://v2-humanizer.rephrasy.ai/api"
    DETECTOR_URL = "https://detector.rephrasy.ai/detect_api"
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    def detect_ai(self, text: str, depth: bool = True) -> dict:
        """
        Detect if text is AI-generated.
        
        Args:
            text: The text to analyze
            depth: If True, returns sentence-level scores
            
        Returns:
            dict with detection results including overall score
        """
        data = {
            "text": text,
            "mode": "depth" if depth else ""
        }
        
        try:
            response = requests.post(
                self.DETECTOR_URL,
                headers=self.headers,
                json=data,
                timeout=60
            )
            
            if response.status_code == 200:
                return {"success": True, "data": response.json()}
            elif response.status_code == 401:
                return {"success": False, "error": "Invalid API key. Check your .env file."}
            elif response.status_code == 422:
                return {"success": False, "error": f"Bad request: {response.text}"}
            else:
                return {"success": False, "error": f"HTTP {response.status_code}: {response.text}"}
                
        except requests.exceptions.Timeout:
            return {"success": False, "error": "Request timed out. Try again."}
        except requests.exceptions.ConnectionError:
            return {"success": False, "error": "Connection failed. Check your internet."}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def humanize(self, text: str, model: str = "v3", style: str = "professional", language: str = "English") -> dict:
        """
        Humanize AI-generated text.
        
        Args:
            text: The AI text to humanize
            model: 'v3' (recommended), 'Undetectable Model v2', 'Undetectable Model', 'SEO Model'
            style: 'creative', 'journalistic', or 'professional' (v3 only)
            language: Language name (e.g., 'English', 'German')
            
        Returns:
            dict with humanized text
        """
        data = {
            "text": text,
            "model": model,
            "style": style,
            "language": language,
            "words": True,
            "costs": True
        }
        
        try:
            response = requests.post(
                self.HUMANIZER_URL,
                headers=self.headers,
                json=data,
                timeout=120
            )
            
            if response.status_code == 200:
                result = response.json()
                return {"success": True, "data": result}
            elif response.status_code == 401:
                return {"success": False, "error": "Invalid API key. Check your .env file."}
            elif response.status_code == 422:
                return {"success": False, "error": f"Bad request: {response.text}"}
            else:
                return {"success": False, "error": f"HTTP {response.status_code}: {response.text}"}
                
        except requests.exceptions.Timeout:
            return {"success": False, "error": "Request timed out (text might be too long). Try smaller chunks."}
        except requests.exceptions.ConnectionError:
            return {"success": False, "error": "Connection failed. Check your internet."}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def humanize_with_retry(self, text: str, max_retries: int = 3, **kwargs) -> dict:
        """Humanize with automatic retry on failure"""
        for attempt in range(max_retries):
            result = self.humanize(text, **kwargs)
            if result["success"]:
                return result
            
            if attempt < max_retries - 1:
                wait_time = (attempt + 1) * 5
                print(f"  {Fore.YELLOW}⚠ Attempt {attempt+1} failed: {result['error']}")
                print(f"    Retrying in {wait_time}s...{Style.RESET_ALL}")
                time.sleep(wait_time)
        
        return result


def format_detection_report(detection_result: dict) -> str:
    """Format detection results into a readable report"""
    if not detection_result.get("success"):
        return f"❌ Detection failed: {detection_result.get('error', 'Unknown error')}"
    
    data = detection_result["data"]
    report = []
    
    # Overall score
    scores = data.get("scores", {})
    overall = scores.get("overall", "N/A")
    
    report.append("=" * 60)
    report.append("  🔍 AI DETECTION REPORT")
    report.append("=" * 60)
    
    if isinstance(overall, (int, float)):
        if overall <= 20:
            verdict = f"{Fore.GREEN}✅ HUMAN - Very likely human-written{Style.RESET_ALL}"
        elif overall <= 50:
            verdict = f"{Fore.YELLOW}⚠️  MIXED - Some AI patterns detected{Style.RESET_ALL}"
        else:
            verdict = f"{Fore.RED}🤖 AI - Likely AI-generated{Style.RESET_ALL}"
        
        report.append(f"  Overall AI Score: {overall}/100")
        report.append(f"  Verdict: {verdict}")
    
    # Sentence-level scores
    sentences = data.get("sentences", {})
    if sentences:
        report.append("")
        report.append("  📝 Sentence-Level Analysis:")
        report.append("-" * 60)
        
        flagged = 0
        for sentence, score in sentences.items():
            if isinstance(score, (int, float)):
                if score > 50:
                    flagged += 1
                    indicator = f"{Fore.RED}🤖 AI ({score:.1f}){Style.RESET_ALL}"
                elif score > 25:
                    indicator = f"{Fore.YELLOW}⚠️  Mixed ({score:.1f}){Style.RESET_ALL}"
                else:
                    indicator = f"{Fore.GREEN}✅ Human ({score:.1f}){Style.RESET_ALL}"
                
                # Truncate long sentences for display
                display_text = sentence[:80] + "..." if len(sentence) > 80 else sentence
                report.append(f"  {indicator}")
                report.append(f"    \"{display_text}\"")
                report.append("")
        
        total = len(sentences)
        report.append(f"  Summary: {flagged}/{total} sentences flagged as AI")
    
    report.append("=" * 60)
    return "\n".join(report)
