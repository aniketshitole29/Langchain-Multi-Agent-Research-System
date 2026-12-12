import streamlit as st

st.set_page_config(page_title="Fieldnotes | Research assistant", page_icon="🧭")

STAGES = ("Searching the web", "Reading a source", "Writing your report", "Reviewing the report")
AGENTS = ("Search", "Reader", "Writer", "Critic")
EXAMPLES = {
    "Battery storage": "How do sodium-ion and lithium-ion batteries compare for grid storage?",
    "AI in education": "What does recent research say about AI tutoring and student learning?",
    "Urban cooling": "Which urban cooling strategies work best during heat waves?",
}

st.html("""
<style>
[data-testid="stMainBlockContainer"] {max-width: 810px; padding-top: 4rem}
@media (prefers-color-scheme: light) {
    [data-testid="stAppViewContainer"], [data-testid="stApp"], header[data-testid="stHeader"] {
        background: #f9f9f4;
    }
}
.mast {display:flex; align-items:center; gap:10px; font-weight:650; font-size:19px;
       padding-bottom:16px; border-bottom:1px solid #87988a55}
.mast small {margin-left:auto; font-size:12px; font-weight:400; opacity:.75}
.intro {padding:clamp(16px,5vw,42px) 0 10px}
.intro h1 {font:normal clamp(35px,6vw,56px)/1.1 Georgia,serif;
           letter-spacing:-.04em; padding:0 0 14px}
.intro p {opacity:.78; margin:0; line-height:1.6}
[data-testid="stForm"] {border-radius:18px; padding:20px; box-shadow:0 8px 28px #17382909}
[data-testid="stForm"] textarea {font-size:17px}
[data-testid="stForm"] button {background:#17634f; color:white; border:0;
                               border-radius:10px; min-height:46px}
[data-testid="stForm"] button:hover {background:#104b3c}
.st-key-examples button {border-radius:24px; padding:5px 15px}
.pipeline {padding:18px 14px;border:1px solid #87988a55;border-radius:18px}
.pipeline header {display:flex;justify-content:space-between;align-items:center;gap:8px}
.pipeline small {font-size:13px;opacity:.82}
.flow {display:flex;margin:20px 0 16px}
.stage {flex:1;text-align:center;position:relative;font-size:14px}
.stage:not(:last-child)::after {content:"";position:absolute;top:16px;left:calc(50% + 21px);
    width:calc(100% - 42px);height:2px;background:#87988a55}
.stage.done::after {background:#399575}
.stage span {display:grid;place-items:center;margin:0 auto 6px;border-radius:50%;
    width:34px;height:34px;background:#87988a22;font-weight:600}
.stage small {display:block;font-size:12px}
.stage.done span {background:#17634f;color:white}
.stage.active span {background:#d5f5e4;color:#104b3c;outline:2px solid #399575}
.stage.failed span {background:#ae3737;color:white}
@media (prefers-reduced-motion:no-preference) {
    .stage.active span {animation:pulse 1s ease-in-out infinite alternate}
    @keyframes pulse {to {box-shadow:0 0 0 6px #39957533}}
}
</style>
<div class="mast">
<svg width="34" height="34" viewBox="0 0 36 36" aria-hidden="true">
<circle cx="18" cy="18" r="18" fill="#17634f"/>
<path d="M18 3L21 15L33 18L21 21L18 33L15 21L3 18L15 15Z" fill="#c6e6be" transform="rotate(28 18 18)"/>
<circle cx="18" cy="18" r="2" fill="#17634f"/></svg>
Fieldnotes <small>Multi-agent research assistant</small></div>
<div class="intro"><h1>What would you like to explore?</h1>
<p>Ask a question. Four agents search the web, read a source, write a report and review the findings.</p></div>
""")


def choose_example(question):
    st.session_state.topic = question


with st.form("research"):
    topic = st.text_area("Research question", key="topic", height=115,
                         placeholder="How are cities adapting to extreme heat?")
    submitted = st.form_submit_button("Start research", icon=":material/arrow_forward:",
                                      type="primary", width="stretch")

if "result" not in st.session_state and not submitted:
    st.caption("Try a sample question")
    with st.container(horizontal=True, key="examples"):
        for label, question in EXAMPLES.items():
            st.button(label, on_click=choose_example, args=(question,))

panel = st.empty()


def render_pipeline(index, status):
    nodes = []
    for i, name in enumerate(AGENTS):
        style, label, symbol = "", "Waiting", i + 1
        if i < index:
            style, label, symbol = "done", "Done", "✓"
        elif status == "failed":
            if i == index:
                style, label, symbol = "failed", "Failed", "!"
            else:
                label = "Skipped"
        elif i == index:
            style, label = "active", "Running"
        nodes.append(f'<div class="stage {style}"><span>{symbol}</span>'
                     f'<b>{name}</b><small>{label}</small></div>')

    if status == "running":
        message = "Preparing agents…" if index < 0 else STAGES[index] + "…"
    elif status == "failed":
        message = "Setup failed" if index < 0 else f"Stopped at {AGENTS[index]}"
    else:
        message = "Report ready" if status == "complete" else "Ready to start"
    percent = max(index, 0) * 100 // len(AGENTS)
    panel.html(f"""
        <section class="pipeline" aria-live="polite">
          <header><b>Research pipeline</b><small>{percent}% complete</small></header>
          <div class="flow">{''.join(nodes)}</div>
          <small>{message}</small>
        </section>
    """)


if not submitted or not topic.strip():
    render_pipeline(*st.session_state.get("pipeline", (-1, "idle")))

if submitted and not topic.strip():
    st.warning("Enter a topic or question to start research.")
elif submitted:
    def show_stage(index):
        st.session_state.pipeline = (index, "running")
        render_pipeline(index, "running")

    show_stage(-1)
    try:
        from src.pipelines.pipeline import run_research_pipeline

        result = run_research_pipeline(topic.strip(), on_stage=show_stage)
        st.session_state.result = (topic.strip(), result)
        st.session_state.pipeline = (len(AGENTS), "complete")
    except ImportError as error:
        st.error(f"Could not load {error.name}. Check the active Python environment and requirements.txt.")
    except Exception as error:
        st.error(f"Research stopped ({type(error).__name__}). Check your connection and the OpenAI and Tavily API keys in .env, then retry.")
        if "result" in st.session_state:
            st.caption("Your last completed report is still shown below.")
    finally:
        index, status = st.session_state.pipeline
        if status == "running":
            st.session_state.pipeline = (index, "failed")
        render_pipeline(*st.session_state.pipeline)

if "result" in st.session_state:
    question, data = st.session_state.result
    st.divider()
    st.caption("Completed research")
    st.subheader(question, anchor=False)
    report, review, sources = st.tabs(["Report", "Review", "Source notes"])
    with report:
        st.download_button("Download report", data["report"], "research-report.md",
                           "text/markdown", icon=":material/download:", on_click="ignore")
        st.markdown(data["report"])
    with review:
        st.markdown(data["feedback"])
    with sources:
        st.markdown("#### Search results")
        st.markdown(data["search_results"])
        with st.expander("Reader notes"):
            st.markdown(data["scraped_content"])
