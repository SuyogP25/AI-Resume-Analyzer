import streamlit as st
import PyPDF2
import google.generativeai as genai


st.title("AI Resume Analyzer")
st.write("App is running...")

genai.configure(api_key="AIzaSyBywJOJd9gFPqUVXN4PphtgJLa89gkHa_A")

PREFERRED_MODELS = [
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-flash-latest",
    "gemini-2.0-flash",
    "gemini-1.5-flash",
]


def model_short_name(model_name):
    return model_name.replace("models/", "", 1)


@st.cache_data(show_spinner=False)
def get_available_model_names():
    try:
        models = genai.list_models()
    except Exception:
        return []

    available_names = []
    for model in models:
        methods = getattr(model, "supported_generation_methods", [])
        if "generateContent" in methods:
            available_names.append(model_short_name(model.name))
    return available_names


def get_candidate_model_names():
    available_names = get_available_model_names()
    candidates = []

    for preferred in PREFERRED_MODELS:
        if not available_names or preferred in available_names:
            candidates.append(preferred)

    for model_name in available_names:
        if model_name not in candidates:
            candidates.append(model_name)

    return candidates


def extract_text(file):
    pdf = PyPDF2.PdfReader(file)
    text = ""
    for page in pdf.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text


def analyze_resume(text):
    prompt = f"""
    Analyze this resume and provide:

1. Resume Score (out of 10)
2. Key Skills
3. Missing Skills (for Software Developer)
4. Suggestions
5. Overall Feedback

Give output in clean bullet points.

Resume:
    {text}
    """

    errors = []
    candidates = get_candidate_model_names()

    for model_name in candidates:
        try:
            model = genai.GenerativeModel(model_name)
            response = model.generate_content(prompt)
            return response.text
        except Exception as e:
            errors.append(f"{model_name}: {e}")

    available_names = get_available_model_names()
    available_message = (
        ", ".join(available_names)
        if available_names
        else "Could not fetch available models for this API key."
    )

    return (
        "Could not analyze the resume with any available Gemini text model.\n\n"
        f"Models tried: {', '.join(candidates) if candidates else 'None'}\n\n"
        f"Available generateContent models: {available_message}\n\n"
        "Last error:\n"
        f"{errors[-1] if errors else 'No model candidates found.'}"
    )


uploaded_file = st.file_uploader("Upload your resume (PDF)", type="pdf")

if uploaded_file:
    with st.spinner("Analyzing resume..."):
        text = extract_text(uploaded_file)
        result = analyze_resume(text)

    if text.strip() == "":
        st.error("Could not read PDF properly")
    else:
        result = analyze_resume(text)

        st.subheader("Analysis Result:")
        st.markdown(result)
