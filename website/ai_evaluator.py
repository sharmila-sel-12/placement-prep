from openai import OpenAI

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key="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",)

def evaluate_answer(question, answer):
    try:
        prompt = f"""
You are an interview evaluator.

Question: {question}
Candidate Answer: {answer}

Evaluate the answer and return the result EXACTLY in this format:

Score: <number out of 2>
Feedback: <short feedback about the answer>
"""

        response = client.chat.completions.create(
            model="openai/gpt-oss-120b:free",
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"Error evaluating answer: {e}"