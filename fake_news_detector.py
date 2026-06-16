import json

class FakeNewsDetector:
    def __init__(self, article, groq_client):
        self.article = article
        self.client = groq_client
        self.model_name = "llama-3.1-8b-instant"

    def detect_fake_news(self):
        # Safety fallback for invalid or missing body inputs
        if not self.article or len(str(self.article).split()) < 5:
            return {
                "label": "Skipped",
                "bias_label": "Center / Neutral",
                "bias_score": 1,
                "confidence": 1.0,
                "reason": "Text structure too short to evaluate."
            }

        system_instructions = (
            "You are an expert news editor auditing a live 2026 RSS media wire stream.\n"
            "Your job is to evaluate the text for both Factual Authenticity AND Political/Media Bias.\n\n"

            "1. FACTUAL AUTHENTICITY (label):\n"
            "Assume the current year is 2026. Legitimate updates from mainstream sources are 'Real'.\n"
            "Only classify as 'Fake' if the text contains absurd, satirical, or clearly corrupted disinformation.\n\n"

            "2. MEDIA BIAS (bias):\n"
            "Analyze the language, emotional framing, and spin of the snippet. Classify it as one of these exact values:\n"
            "- 'Left' (Progressive framing, heavy focus on social spending, liberal agendas)\n"
            "- 'Lean Left' (Mild progressive framing)\n"
            "- 'Center' (Neutral, highly objective, factual reporting with zero loaded language)\n"
            "- 'Lean Right' (Mild conservative framing)\n"
            "- 'Right' (Conservative framing, heavy focus on nationalist, deregulation, or traditionalist agendas)\n\n"

            "Return a valid JSON object matching this schema precisely:\n"
            "{\n"
            "  \"label\": \"Real\" or \"Fake\",\n"
            "  \"bias\": \"Left\", \"Lean Left\", \"Center\", \"Lean Right\", or \"Right\",\n"
            "  \"confidence\": a float between 0.0 and 1.0,\n"
            "  \"reason\": \"A 1-sentence synthesis justifying both the authenticity and the bias level.\"\n"
            "}"
        )
        user_content = f'Analyze this news text: "{self.article}"'

        try:
            # 1. Fetch raw output from Groq Engine
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": system_instructions},
                    {"role": "user", "content": user_content}
                ],
                temperature=0.1,
                response_format={"type": "json_object"}
            )

            output = response.choices[0].message.content
            result = json.loads(output.strip())

            # 2. Extract values from LLM response
            label = result.get("label", "Unknown")
            raw_bias = str(result.get("bias", "Center")).strip().lower()
            confidence = float(result.get("confidence", 0.0))
            reason = result.get("reason", "No reason provided.")

            # 3. Apply Option 2 Intensity Logic inside the class (1=Neutral, 5=Max Bias)
            if "center" in raw_bias or "neutral" in raw_bias:
                bias_label = "Center / Neutral"
                bias_score = 1
            elif "lean left" in raw_bias:
                bias_label = "Lean Left"
                bias_score = 2
            elif "lean right" in raw_bias:
                bias_label = "Lean Right"
                bias_score = 2
            elif raw_bias == "left":
                bias_label = "Strong Left"
                bias_score = 4
            elif raw_bias == "right":
                bias_label = "Strong Right"
                bias_score = 4
            else:
                # Fallback safeguard for unexpected variants
                if "left" in raw_bias:
                    bias_label = "Moderate Left"
                    bias_score = 3
                elif "right" in raw_bias:
                    bias_label = "Moderate Right"
                    bias_score = 3
                else:
                    bias_label = "Center / Neutral"
                    bias_score = 1

            # 4. Return structured payload with your new metric targets
            return {
                "label": label,
                "bias_label": bias_label,
                "bias_score": bias_score,
                "confidence": confidence,
                "reason": reason
            }

        except Exception as e:
            return {
                "label": "Error",
                "bias_label": "Unknown",
                "bias_score": 1,
                "confidence": 0.0,
                "reason": f"Groq API request failed: {str(e)}"
            }