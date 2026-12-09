"""Streamlit UI for the AI College Course Planner.  Run: uv run streamlit run app.py"""
import openai
import streamlit as st

from planner import config
from planner.agent import plan
from planner.catalog import load_catalog
from planner.llm import LLM
from planner.parse import ParseError, parse_request
from planner.verifier import LeanVerifier, make_verifier

TC15 = ("I have completed Calculus I, Physics I, and Introduction to Programming. I want to take "
        "between 6 and 12 credit hours and prefer not to have Friday classes.")

st.set_page_config(page_title="AI Course Planner", page_icon="🎓", layout="wide")

verifier = make_verifier()
llm = LLM()

with st.sidebar:
    st.header("System")
    catalog_name = st.selectbox("Course catalog", list(config.CATALOGS))
    catalog = load_catalog(config.CATALOGS[catalog_name])
    st.caption(f"{len(catalog.courses)} courses, {len(catalog.sections)} sections")
    st.write(f"**Model:** `{config.CHAT_MODEL}`")
    st.write(f"**Embeddings:** `{config.EMBED_MODEL}`")
    st.write(f"**Verifier:** {verifier.name}")
    st.write(f"**Max attempts:** {config.MAX_ATTEMPTS}")
    if isinstance(verifier, LeanVerifier) and not verifier.available():
        st.warning("Lean verifier is not built, so no schedule can be verified. Run: "
                   "`cd formal_methods && MACOSX_DEPLOYMENT_TARGET=14.0 lake build`")

st.title("🎓 AI College Course Planner")
# A starting request that makes sense for the chosen catalog (the student can edit it).
EXAMPLES = {
    "UT ECE Spring 2027 (Nick's scraper)": "I've completed ECE 302, ECE 306, ECE 312 and M 325K. I want 10 to 16 "
                                           "credit hours and I'm interested in algorithms.",
    "Nick's generated sample (20 courses)": "I've completed Introduction to Computing and Differential and "
                                            "Integral Calculus. I want 6 to 10 credit hours.",
}
request = st.text_area("Describe what you need this semester", EXAMPLES.get(catalog_name, TC15),
                       height=100, key=f"request-{catalog_name}")

override = st.checkbox("Override credit range")
col1, col2 = st.columns(2)
min_c = col1.number_input("Min credits", 0, 40, 6, disabled=not override)
max_c = col2.number_input("Max credits", 0, 40, 12, disabled=not override)

if st.button("Plan my semester", type="primary"):
    try:
        with st.spinner("Planning..."):
            prefs = None
            if override:
                parsed = parse_request(request, catalog, llm)
                prefs = parsed.model_copy(update={"min_credits": int(min_c), "max_credits": int(max_c)})
                prefs = type(parsed).model_validate(prefs.model_dump())   # re-check min <= max
            result = plan(request, llm=llm, verifier=verifier, catalog=catalog, prefs_override=prefs)
    except openai.APIConnectionError:
        st.error(f"Can't reach Ollama at {config.BASE_URL}. Is `ollama serve` running?")
        st.stop()
    except openai.APIStatusError as e:
        st.error(f"Model not available: {e}. Did you run `ollama pull {config.CHAT_MODEL}` "
                 f"and `ollama pull {config.EMBED_MODEL}`?")
        st.stop()
    except (ParseError, ValueError) as e:
        st.error(f"Could not use that request: {e}")
        st.stop()

    if result.preferences:
        p = result.preferences
        st.subheader("What I understood")
        st.table({"Completed": [", ".join(p.completed_courses) or "none"],
                  "Credits": [f"{p.min_credits}–{p.max_credits}"],
                  "Avoid days": [", ".join(p.avoid_days) or "none"],
                  "Interests": [", ".join(p.interests) or "none"]})

    if result.status == "verified":
        st.success(f"✅ {result.message}")
        rows = []
        for sec in result.schedule:
            c = catalog.courses[sec.course_id]
            rows.append({"Section": sec.id, "Course": c.id, "Name": c.name, "Credits": c.credits,
                         "Days": "; ".join(m.days for m in sec.meetings),
                         "Time": "; ".join(f"{m.start}–{m.end}" for m in sec.meetings)})
        st.table(rows)
        st.caption(f"Total credits: {sum(r['Credits'] for r in rows)}")
    elif result.status == "no_schedule":
        st.warning(f"⚠️ {result.message}")
    else:
        st.error(f"❌ {result.message}")

    st.subheader("How the planner got here")
    for a in result.attempts:
        ok = a.verification is not None and a.verification.valid
        with st.expander(f"Attempt {a.n}: {'accepted' if ok else 'rejected'}", expanded=not ok):
            st.write("**Proposed sections:**", ", ".join(a.section_ids) or "(none)")
            if a.error:
                st.write("**Verifier error:**", a.error)
            elif a.verification:
                st.write(f"**Checked by:** {a.verification.verifier_name}")
                for v in a.verification.violations:
                    st.write(f"- `{v.kind}`: {v.message}")
            st.code(a.raw_llm_output or "(empty)", language="json")
