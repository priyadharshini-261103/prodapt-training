from transformers import pipeline

# Initialize once globally
summarizer = pipeline("summarization", model="facebook/bart-large-cnn")

def generate_summary_local(analytics_data: dict, stakeholder: str = "student", max_length: int = 150) -> str:
    text_data = f"Overall: {analytics_data.get('overall', {})}. Skills: {analytics_data.get('skills', {})}. Candidate info: {analytics_data.get('candidate', {})}"
    summary = summarizer(text_data, max_length=max_length, min_length=30, do_sample=False)
    return summary[0]['summary_text']
