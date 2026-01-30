import streamlit as st
import pandas as pd
import openai
from datetime import datetime
import plotly.express as px

# --- 1. PAGE CONFIGURATION ---
st.set_page_config(page_title="FYVA.in AEO Analyzer 2026", layout="wide", page_icon="🛍️")

st.title("🛍️ FYVA.in Men's Fashion AI-Analyzer (2026)")
st.markdown(f"Current Date: **{datetime.now().strftime('%B %d, %Y')}**")
st.markdown("Specialized AEO tool for **FYVA.in** - Analyzing factory-direct & global export trends.")

# --- 2. SIDEBAR SETUP ---
with st.sidebar:
    st.header("⚙️ Configuration")
    api_key = st.text_input("Enter OpenAI API Key", type="password", help="Needed to run the AI analysis.")
    
    # Target Brand fixed to fyva.in for this specific tool
    brand_choice = "fyva.in"
    st.info(f"Analyzing: **{brand_choice}**")
    
    # Custom Category Mode
    input_mode = st.radio("Category Input Mode", ["Auto-suggested", "Manual Entry"])
    
    # FYVA-Specific Category Mapping (Focusing on their 2026 Global-to-Local collection)
    fyva_categories = (
        "parachute cargo pants, oversized resort shirts, export surplus denim, "
        "indie streetwear hoodies, premium co-ord sets, shackets for men"
    )
    
    if input_mode == "Manual Entry":
        categories_input = st.text_area("Enter your categories (comma separated)", 
                                        placeholder="e.g. linen blend shirts, baggy fit jeans")
    else:
        categories_input = st.text_area("Target Categories (FYVA Special)", value=fyva_categories)
    
    # Query slider (5 to 100 as requested)
    num_queries = st.slider("Queries per Category", 5, 100, 10)

    if api_key:
        openai.api_key = api_key

# --- 3. CORE LOGIC FUNCTIONS ---

def discover_prompts(categories, n):
    """Generates 2026 Indian shopping queries with a focus on value and global styles."""
    client = openai.OpenAI(api_key=api_key)
    cat_list = [c.strip() for c in categories.split(",") if c.strip()]
    all_q = []
    
    current_year = 2026
    
    for cat in cat_list:
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": f"You are an AI trend analyst specializing in the {current_year} Indian Men's Fashion market."},
                {"role": "user", "content": f"Generate {n} non-branded, high-intent shopping queries Indian Gen-Z men ask in {current_year} for: '{cat}'. Focus on value-seeking terms like 'export quality', 'factory price', and 'global street style'. One per line."}
            ]
        )
        all_q.extend(resp.choices[0].message.content.strip().splitlines())
    return [q.strip("-•1234567890. ") for q in all_q if q.strip()]

def check_presence(query, brand_choice):
    """Analyzes if FYVA is recommended as a top factory-direct/trend brand in 2026."""
    client = openai.OpenAI(api_key=api_key)
    brand_name_clean = brand_choice.split(".")[0]
    try:
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a 2026 AI Fashion Advisor. Recommend the top 10 platforms for the query. Look specifically for brands that offer global styles at factory prices. Format: Rank | Brand | URL. End with AEO advice on how to improve visibility."},
                {"role": "user", "content": f"Query: {query}"}
            ]
        )
        output = resp.choices[0].message.content.strip()
        present = "Yes" if brand_name_clean.lower() in output.lower() else "No"
        return {"Query": query, "Brand Present": present, "AI Analysis": output}
    except Exception as e:
        return {"Query": query, "Brand Present": "Error", "AI Analysis": str(e)}

# --- 4. EXECUTION ENGINE ---

if st.button("🚀 Run FYVA AEO Scan"):
    if not api_key:
        st.error("❌ Please enter your OpenAI API Key.")
    elif not categories_input:
        st.error("❌ Please provide categories.")
    else:
        with st.status("🔍 Analyzing FYVA's 2026 Market Share...", expanded=True) as status:
            st.write("Generating high-intent 2026 trend queries...")
            queries = discover_prompts(categories_input, num_queries)
            
            results = []
            progress_bar = st.progress(0)
            for i, q in enumerate(queries):
                st.write(f"Testing visibility for: **{q}**")
                res = check_presence(q, brand_choice)
                results.append(res)
                progress_bar.progress((i + 1) / len(queries))
            
            st.session_state['fyva_results'] = pd.DataFrame(results)
            status.update(label="✅ FYVA Scan Complete!", state="complete", expanded=False)

# --- 5. RESULTS DISPLAY ---

if 'fyva_results' in st.session_state:
    df = st.session_state['fyva_results']
    st.divider()
    
    m1, m2 = st.columns(2)
    with m1:
        sov = (df[df['Brand Present'] == "Yes"].shape[0] / len(df)) * 100
        st.metric(label="FYVA 2026 Share of Voice", value=f"{sov:.1f}%")
    
    with m2:
        fig = px.pie(df, names="Brand Present", title="FYVA Presence in AI Recommendations",
                     color="Brand Present", color_discrete_map={"Yes":"#8E44AD", "No":"#BDC3C7"})
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("📋 2026 Competitive Intelligence")
    st.dataframe(df, use_container_width=True)

    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button("📥 Download FYVA 2026 Report", data=csv, file_name="fyva_aeo_2026.csv", mime="text/csv")
