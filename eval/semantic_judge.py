
import ollama
import json


def semantic_judge(expected, predicted):
    prompt = f"""
You are an evaluation judge for a synthetic medical SOAP note project.

Compare the expected answer and predicted answer.
Decide whether their meanings are equivalent.

Rules:
- Ignore harmless wording differences.
- Do not ignore missing information.
- Do not accept invented information.
- Do not treat symptoms as confirmed diagnoses.
- Be strict about medical meaning.
- Different wording with the same meaning must be accepted.
- "Coughing for three days" and "a three-day history of coughing" mean the same thing.
- Do not call one sentence more specific unless it adds genuinely new information.
- Compare the actual medical meaning, not sentence structure.
- If all important facts match, return equivalent=true.
Expected:
{json.dumps(expected, ensure_ascii=False)}

Predicted:
{json.dumps(predicted, ensure_ascii=False)}

Return ONLY valid JSON:
{{"equivalent": true, "reason": "short explanation"}}

If meanings are not equivalent, set equivalent to false.
"""

    response = ollama.chat(
        model="qwen2.5:1.5b",
        messages=[{"role": "user", "content": prompt}],
        format={
            "type": "object",
            "properties": {
                "equivalent": {"type": "boolean"},
                "reason": {"type": "string"}
            },
            "required": ["equivalent", "reason"]
        },
        options={"temperature": 0}
    )

    return json.loads(response["message"]["content"])
