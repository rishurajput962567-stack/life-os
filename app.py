import os
import json
from datetime import date
import requests
import streamlit as st
import streamlit.components.v1 as components

API = os.getenv("LIFE_OS_API_URL", "https://life-os-api-production-8f5412c1.up.railway.app").rstrip("/")
st.set_page_config(page_title="LIFE OS | Goals, Habits, Career & Finance", page_icon="✦", layout="wide", initial_sidebar_state="auto")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');
:root { --ink:#edf2ff; --muted:#9ba8c5; --panel:rgba(20,29,55,.72); --line:rgba(159,180,255,.17); }
.stApp { background: radial-gradient(ellipse at 15% 0%,#192e55 0%,#0a1020 48%,#080d19 100%); color:var(--ink); font-family:'DM Sans',sans-serif; }
h1,h2,h3 { font-family:'Space Grotesk',sans-serif !important; letter-spacing:-.035em; }
[data-testid="stSidebar"] { background:linear-gradient(180deg,#101b35,#0b1224); border-right:1px solid var(--line); }
div[data-testid="stMetric"] { background:linear-gradient(145deg,rgba(43,61,105,.65),rgba(15,24,47,.8)); border:1px solid var(--line); padding:18px 20px; border-radius:18px; box-shadow:0 16px 35px #0003; transform:perspective(900px) rotateX(1.5deg); }
div[data-testid="stMetric"] label { color:#aebcda !important; }
div[data-testid="stMetric"] [data-testid="stMetricValue"] { color:#f2f6ff !important; font-family:'Space Grotesk',sans-serif; }
div.stButton>button,div.stFormSubmitButton>button { border:1px solid #708cff66; background:linear-gradient(115deg,#536dfe,#8a5cf6); color:white; border-radius:12px; font-weight:700; transition:transform .2s,box-shadow .2s; }
div.stButton>button:hover,div.stFormSubmitButton>button:hover { transform:translateY(-2px); box-shadow:0 10px 25px #625fff55; border-color:#b3bfff; color:white; }
div[data-testid="stExpander"] { background:var(--panel); border:1px solid var(--line); border-radius:15px; }
input,textarea,[data-baseweb="select"]>div { border-radius:10px !important; }
.hero { padding:26px 30px; border:1px solid var(--line); border-radius:24px; background:linear-gradient(120deg,rgba(56,83,154,.55),rgba(28,36,73,.45)); box-shadow:0 25px 60px #0004; transform:perspective(1100px) rotateX(1deg); margin-bottom:18px; }
.hero-kicker { color:#9fb5ff; font-size:12px; font-weight:700; letter-spacing:.18em; text-transform:uppercase; }
.hero h1 { font-size:clamp(30px,4vw,48px); margin:5px 0 2px; color:#f4f6ff; }
.hero p { color:#b7c3df; margin:0; }
.dimension { padding:17px 18px; border:1px solid var(--line); border-radius:17px; background:linear-gradient(145deg,rgba(44,62,105,.7),rgba(16,24,47,.85)); min-height:115px; box-shadow:0 15px 30px #0003; transition:transform .2s; }
.dimension:hover { transform:perspective(700px) rotateY(-4deg) translateY(-3px); }
.dimension b { font-size:17px; color:#f5f7ff; }
.dimension small { color:#aab7d5; }
.muted { color:#9ba8c5; font-size:13px; }


/* Dark surfaces for Streamlit bordered containers/cards (prevents white panels). */
[data-testid="stVerticalBlockBorderWrapper"],
[data-testid="stVerticalBlockBorderWrapper"] > div,
.stApp [data-testid="stContainer"] {
  background:linear-gradient(145deg,rgba(24,37,68,.96),rgba(13,22,43,.98)) !important;
  border-color:rgba(159,180,255,.24) !important;
  color:#f3f6ff !important;
}
[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMarkdownContainer"],
[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stWidgetLabel"],
[data-testid="stVerticalBlockBorderWrapper"] p,
[data-testid="stVerticalBlockBorderWrapper"] span,
[data-testid="stVerticalBlockBorderWrapper"] label,
[data-testid="stVerticalBlockBorderWrapper"] small {
  color:#edf2ff !important;
}
[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stVerticalBlock"] {
  background:transparent !important;
}

/* High-contrast typography: make every label and paragraph readable */
.stApp, .stApp [data-testid="stAppViewContainer"] {
  color:#f3f6ff !important;
}
.stApp p, .stApp li, .stApp span, .stApp label,
.stApp .stMarkdown, .stApp .stMarkdown p,
.stApp [data-testid="stCaptionContainer"],
.stApp [data-testid="stWidgetLabel"],
.stApp [data-testid="stMarkdownContainer"] {
  color:#e5ebfb;
}
.stApp [data-testid="stCaptionContainer"] *,
.stApp small, .stApp .muted {
  color:#bdc9e2 !important;
}
.stApp h1, .stApp h2, .stApp h3, .stApp h4,
.stApp [data-testid="stHeadingWithActionElements"] {
  color:#f7f8ff !important;
}
.stApp input, .stApp textarea,
.stApp [data-baseweb="select"] input,
.stApp [data-baseweb="select"] div,
.stApp [data-testid="stDateInput"] input,
.stApp [data-testid="stNumberInput"] input {
  color:#f7f9ff !important;
  -webkit-text-fill-color:#f7f9ff !important;
}
.stApp input::placeholder, .stApp textarea::placeholder {
  color:#aebbd5 !important;
  opacity:1 !important;
}
.stApp [data-baseweb="select"] > div,
.stApp [data-testid="stDateInput"] > div,
.stApp [data-testid="stNumberInput"] > div {
  background-color:#172440 !important;
  border-color:#52658e !important;
}
.stApp [role="listbox"], .stApp [role="option"] {
  color:#f4f6ff !important;
  background:#172440 !important;
}
.stApp [data-testid="stExpander"] summary,
.stApp [data-testid="stExpander"] summary p,
.stApp [data-testid="stExpander"] summary span {
  color:#f1f4ff !important;
}
.stApp [data-testid="stTabs"] button,
.stApp [data-testid="stRadio"] label,
.stApp [data-testid="stCheckbox"] label {
  color:#e9efff !important;
}
.stApp [data-testid="stMetricLabel"] *,
.stApp [data-testid="stMetricDelta"] * {
  color:#d3ddf4 !important;
}
.stApp [data-testid="stMetricValue"] * {
  color:#ffffff !important;
}
.stApp [data-testid="stAlert"] p,
.stApp [data-testid="stAlert"] span {
  color:#f4f6ff !important;
}
[data-testid="stSidebar"] p, [data-testid="stSidebar"] span,
[data-testid="stSidebar"] label, [data-testid="stSidebar"] small {
  color:#e4eaff !important;
}


/* Typed text visibility: inputs, textareas and editable controls */
.stApp [data-testid="stTextInput"] input,
.stApp [data-testid="stTextArea"] textarea,
.stApp [data-testid="stNumberInput"] input,
.stApp [data-testid="stDateInput"] input,
.stApp [data-testid="stPasswordInput"] input,
.stApp [data-baseweb="input"] input,
.stApp [data-baseweb="textarea"] textarea {
  background: #101b32 !important;
  color: #ffffff !important;
  -webkit-text-fill-color: #ffffff !important;
  caret-color: #a9baff !important;
  font-size: 16px !important;
  font-weight: 500 !important;
  line-height: 1.55 !important;
  opacity: 1 !important;
  text-shadow: none !important;
}
.stApp [data-testid="stTextInput"] [data-baseweb="input"],
.stApp [data-testid="stTextArea"] [data-baseweb="textarea"],
.stApp [data-testid="stNumberInput"] [data-baseweb="input"],
.stApp [data-testid="stDateInput"] [data-baseweb="input"] {
  background: #101b32 !important;
  border: 1px solid #7185b4 !important;
  border-radius: 11px !important;
}
.stApp input::placeholder,
.stApp textarea::placeholder {
  color: #c0cbe2 !important;
  -webkit-text-fill-color: #c0cbe2 !important;
  opacity: 1 !important;
  font-weight: 400 !important;
}
.stApp input:focus, .stApp textarea:focus {
  outline: 2px solid #829aff !important;
  outline-offset: 1px !important;
}
.stApp input::selection, .stApp textarea::selection {
  background: #536dfe !important;
  color: #ffffff !important;
}

/* Responsive polish: desktop depth, mobile-first readability */
.stMainBlockContainer { max-width: 1180px; padding-top: 1.5rem; padding-bottom: 3rem; }
[data-testid="stHeader"] {
  background:rgba(8,13,25,.72);
  position:relative !important;
  z-index:10 !important;
}
/* Keep Streamlit's form keyboard hint from floating over focused inputs. */
[data-testid="InputInstructions"],
.stForm [data-testid="InputInstructions"] {
  display:none !important;
}
[data-testid="stSidebar"] { min-width:260px; }
.stMarkdown, .stText, label, p, li { overflow-wrap:anywhere; }
.stButton button, .stFormSubmitButton button { min-height:44px; padding:.55rem 1rem; }
[data-testid="stMetric"] { min-width:0; overflow:hidden; }
[data-testid="stMetricValue"] { overflow-wrap:anywhere; }
[data-testid="stTabs"] button { min-height:42px; }
.hero { transform:none; }
.dimension { height:100%; }
@media (max-width: 900px) {
  .stMainBlockContainer { padding-left:1.15rem; padding-right:1.15rem; }
  .hero { padding:22px 20px; border-radius:20px; }
  .hero h1 { font-size:clamp(28px,6vw,40px); line-height:1.12; }
  div[data-testid="stMetric"] { padding:14px 15px; border-radius:15px; transform:none; }
  .dimension { min-height:100px; padding:15px; }
  [data-testid="stSidebar"] { min-width:0; }
}
@media (max-width: 640px) {
  .stMainBlockContainer { padding:1rem .85rem 2.5rem; }
  .hero { padding:19px 16px; margin-bottom:14px; border-radius:17px; }
  .hero-kicker { font-size:10px; letter-spacing:.13em; }
  .hero h1 { font-size:29px; }
  .hero p { font-size:13px; line-height:1.5; }
  h1 { font-size:1.8rem !important; }
  h2 { font-size:1.35rem !important; }
  h3 { font-size:1.12rem !important; }
  div[data-testid="stMetric"] { padding:12px; border-radius:13px; }
  [data-testid="stMetricLabel"] { font-size:11px !important; }
  [data-testid="stMetricValue"] { font-size:clamp(20px,6vw,27px) !important; }
  [data-testid="stHorizontalBlock"] { flex-wrap:wrap; gap:.65rem; }
  [data-testid="stHorizontalBlock"] > [data-testid="column"] { min-width:calc(50% - .4rem) !important; flex:1 1 calc(50% - .4rem) !important; }
  [data-testid="stTabs"] [role="tablist"] { overflow-x:auto; flex-wrap:nowrap; scrollbar-width:thin; }
  [data-testid="stTabs"] button { white-space:nowrap; padding:.45rem .7rem; font-size:13px; }
  div[data-testid="stExpander"] { border-radius:12px; }
  input, textarea { font-size:16px !important; }
  .stSelectbox [data-baseweb="select"] { min-height:44px; }
  .stDateInput input { min-height:42px; }
  [data-testid="stSidebar"] { width:min(86vw,320px); }
  [data-testid="stSidebar"] .stRadio label { padding:.35rem 0; }
  .dimension:hover { transform:none; }
}
/* Consistent button styling, including disabled Streamlit controls. */
.stApp [data-testid="stButton"] button,
.stApp [data-testid="stFormSubmitButton"] button,
.stApp div.stButton > button,
.stApp div.stFormSubmitButton > button {
  background:linear-gradient(115deg,#536dfe,#8a5cf6) !important;
  color:#ffffff !important;
  -webkit-text-fill-color:#ffffff !important;
  border:1px solid #8297ff !important;
  border-radius:12px !important;
  font-weight:700 !important;
  min-height:44px !important;
  opacity:1 !important;
  box-shadow:0 6px 18px rgba(65,86,190,.22) !important;
}
.stApp [data-testid="stButton"] button:disabled,
.stApp [data-testid="stFormSubmitButton"] button:disabled,
.stApp div.stButton > button:disabled {
  background:linear-gradient(115deg,#293653,#202c46) !important;
  color:#c5d0e7 !important;
  -webkit-text-fill-color:#c5d0e7 !important;
  border-color:#465879 !important;
  box-shadow:none !important;
  cursor:not-allowed !important;
}
.stApp [data-testid="stButton"] button:focus-visible,
.stApp [data-testid="stFormSubmitButton"] button:focus-visible {
  outline:3px solid #b5c4ff !important;
  outline-offset:3px !important;
}

/* Restore reliable document scrolling across desktop and mobile. */
html, body, [data-testid="stApp"], .stApp,
[data-testid="stAppViewContainer"], [data-testid="stMain"],
[data-testid="stMainBlockContainer"] {
  height:auto !important;
  min-height:100% !important;
  max-height:none !important;
  overflow-y:visible !important;
}
html, body {
  overflow-x:hidden !important;
  overflow-y:auto !important;
  overscroll-behavior-y:auto !important;
  -webkit-overflow-scrolling:touch !important;
}
[data-testid="stAppViewContainer"], [data-testid="stMain"] {
  overflow-x:hidden !important;
  overflow-y:visible !important;
}
[data-testid="stMainBlockContainer"] {
  padding-bottom:max(4rem, env(safe-area-inset-bottom)) !important;
}


/* Accessible dark styling for Streamlit status/notice panels.
   st.info() was rendering as a white strip with white text on the public page. */
.stApp [data-testid="stAlert"],
.stApp [data-testid="stAlert"] > div,
.stApp [role="alert"],
.stApp [data-baseweb="notification"] {
  background:linear-gradient(115deg,rgba(28,48,88,.98),rgba(20,34,64,.98)) !important;
  color:#f4f7ff !important;
  border:1px solid #647db4 !important;
  border-radius:12px !important;
  box-shadow:0 8px 22px rgba(0,0,0,.18) !important;
  opacity:1 !important;
}
.stApp [data-testid="stAlert"] *,
.stApp [role="alert"] *,
.stApp [data-baseweb="notification"] * {
  color:#f4f7ff !important;
  -webkit-text-fill-color:#f4f7ff !important;
  opacity:1 !important;
}
.stApp [data-testid="stAlert"] svg,
.stApp [role="alert"] svg {
  fill:currentColor !important;
  color:#b9caff !important;
}
.stApp [data-testid="stAlert"] p {
  margin:.15rem 0 !important;
  line-height:1.5 !important;
}
.stApp [data-testid="stAlert"] a {
  color:#b9d7ff !important;
  text-decoration:underline !important;
}

/* Global form-control contrast fix.
   Chrome/Edge autofill can paint a light surface over dark inputs while the
   app's white text remains, making typed values look blank. Force both the
   native control and BaseWeb wrapper surfaces to stay dark and readable. */
.stApp input:not([type="checkbox"]):not([type="radio"]),
.stApp textarea,
.stApp select,
.stApp [data-baseweb="input"],
.stApp [data-baseweb="textarea"],
.stApp [data-baseweb="base-input"],
.stApp [data-testid="stTextInput"] [data-baseweb="input"] > div,
.stApp [data-testid="stTextArea"] [data-baseweb="textarea"] > div,
.stApp [data-testid="stNumberInput"] [data-baseweb="input"] > div,
.stApp [data-testid="stDateInput"] [data-baseweb="input"] > div {
  background-color:#101b32 !important;
  color:#f7f9ff !important;
  -webkit-text-fill-color:#f7f9ff !important;
  border-color:#7185b4 !important;
  caret-color:#b9caff !important;
  opacity:1 !important;
}
.stApp input::placeholder,
.stApp textarea::placeholder {
  color:#c0cbe2 !important;
  -webkit-text-fill-color:#c0cbe2 !important;
  opacity:1 !important;
}
/* Keep saved-email/password autofill readable in Chrome, Edge and Safari. */
.stApp input:-webkit-autofill,
.stApp input:-webkit-autofill:hover,
.stApp input:-webkit-autofill:focus,
.stApp textarea:-webkit-autofill,
.stApp textarea:-webkit-autofill:hover,
.stApp textarea:-webkit-autofill:focus,
.stApp select:-webkit-autofill {
  -webkit-box-shadow:0 0 0 1000px #101b32 inset !important;
  box-shadow:0 0 0 1000px #101b32 inset !important;
  -webkit-text-fill-color:#f7f9ff !important;
  caret-color:#b9caff !important;
  transition:background-color 99999s ease-out 0s !important;
}
/* Password visibility toggle and browser-adjacent icons stay distinct. */
.stApp [data-baseweb="input"] button,
.stApp [data-baseweb="base-input"] button {
  color:#dce6ff !important;
  background:transparent !important;
}
.stApp input:disabled,
.stApp textarea:disabled,
.stApp select:disabled {
  background-color:#202c46 !important;
  color:#b9c5dc !important;
  -webkit-text-fill-color:#b9c5dc !important;
  opacity:1 !important;
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { transition:none !important; animation:none !important; scroll-behavior:auto !important; }
}

/* LIFE OS visual system — editorial, restrained and deliberately human.
   Deep ink surfaces, precise borders, calm accent colour and consistent rhythm. */
:root {
  --life-bg:#080d18;
  --life-surface:#111b30;
  --life-surface-raised:#172440;
  --life-border:rgba(163,181,224,.16);
  --life-text:#f4f6fc;
  --life-muted:#9eabc4;
  --life-accent:#8ea5ff;
}
.stApp {
  background:
    radial-gradient(ellipse at 78% 3%, rgba(65,83,145,.19), transparent 34%),
    radial-gradient(ellipse at 7% 38%, rgba(40,67,111,.14), transparent 36%),
    linear-gradient(155deg,#0b1222 0%,#080d18 58%,#0c1324 100%) !important;
}
.stMainBlockContainer { max-width:1240px !important; padding-top:2rem !important; }
.hero {
  position:relative;
  isolation:isolate;
  overflow:hidden;
  min-height:190px;
  padding:34px 38px !important;
  margin:0 0 26px !important;
  border:1px solid rgba(166,185,239,.19) !important;
  border-radius:26px !important;
  background:
    radial-gradient(circle at 84% 48%,rgba(126,145,255,.23),transparent 20%),
    radial-gradient(circle at 92% 12%,rgba(151,116,255,.16),transparent 24%),
    linear-gradient(112deg,rgba(28,43,78,.97),rgba(15,24,46,.96) 62%,rgba(22,27,57,.94)) !important;
  box-shadow:0 24px 70px rgba(0,0,0,.28), inset 0 1px rgba(255,255,255,.04) !important;
}
.hero:after {
  content:"";
  position:absolute;
  z-index:-1;
  width:190px;height:190px;
  right:7%;top:50%;
  transform:translateY(-50%);
  border-radius:50%;
  border:1px solid rgba(177,190,255,.22);
  box-shadow:0 0 0 17px rgba(145,163,255,.035),0 0 0 36px rgba(145,163,255,.025),inset 0 0 45px rgba(139,154,255,.12);
  background:radial-gradient(circle at 38% 35%,rgba(183,194,255,.22),rgba(76,91,166,.09) 42%,transparent 70%);
  pointer-events:none;
}
.hero-kicker { color:#b7c5ff !important; letter-spacing:.2em !important; font-size:10px !important; }
.hero h1 { max-width:700px; font-size:clamp(32px,4vw,50px) !important; line-height:1.08 !important; font-weight:600 !important; }
.hero p { max-width:600px; color:#c1cbe0 !important; font-size:15px !important; margin-top:9px !important; }
.dimension {
  position:relative;
  overflow:hidden;
  min-height:132px !important;
  padding:21px !important;
  border-radius:19px !important;
  border:1px solid rgba(166,185,239,.17) !important;
  background:linear-gradient(145deg,rgba(28,43,74,.92),rgba(14,23,43,.98)) !important;
  box-shadow:0 12px 32px rgba(0,0,0,.18),inset 0 1px rgba(255,255,255,.035) !important;
}
.dimension:after {
  content:"";
  position:absolute;right:-35px;top:-52px;width:125px;height:125px;
  border-radius:50%;border:1px solid rgba(161,178,255,.13);
  box-shadow:0 0 0 13px rgba(161,178,255,.025),0 0 0 28px rgba(161,178,255,.018);
  pointer-events:none;
}
.dimension b { display:inline-block; font-size:18px !important; letter-spacing:-.02em; margin-bottom:9px; }
.dimension small { display:block; color:#b7c3dc !important; font-size:12px !important; line-height:1.55; }
div[data-testid="stMetric"] {
  border-radius:17px !important;
  border:1px solid var(--life-border) !important;
  background:linear-gradient(150deg,rgba(26,40,69,.94),rgba(14,23,43,.98)) !important;
  box-shadow:0 12px 28px rgba(0,0,0,.16) !important;
}
[data-testid="stVerticalBlockBorderWrapper"] {
  border-radius:18px !important;
  box-shadow:0 12px 30px rgba(0,0,0,.13) !important;
}
.stApp [data-testid="stTabs"] button[aria-selected="true"] {
  color:#fff !important;
  border-bottom-color:#9eafff !important;
}
.stApp div.stButton>button,.stApp div.stFormSubmitButton>button {
  background:linear-gradient(120deg,#647cf4,#8170dc) !important;
  border:1px solid rgba(191,201,255,.4) !important;
  box-shadow:0 7px 20px rgba(74,91,190,.2) !important;
}
[data-testid="stSidebar"] {
  background:linear-gradient(180deg,#101a30,#0b1222) !important;
  border-right:1px solid rgba(163,181,224,.13) !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label {
  border-radius:10px;padding:7px 9px;transition:background .18s ease;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
  background:rgba(145,163,255,.09);
}
.stApp h1,.stApp h2,.stApp h3 { letter-spacing:-.035em !important; }
.stApp [data-testid="stCaptionContainer"] { color:#aab7d0 !important; }
@media(max-width:640px) {
  .stMainBlockContainer { padding-top:1rem !important; }
  .hero { min-height:155px;padding:22px 19px !important;border-radius:19px !important; }
  .hero:after { width:112px;height:112px;right:-20px;opacity:.65; }
  .hero h1 { max-width:82%;font-size:29px !important; }
  .hero p { max-width:82%;font-size:13px !important; }
  .dimension { min-height:118px !important;padding:16px !important; }
}


/* Monochrome black finish — remove the blue/purple product palette. */
:root {
  --ink:#f2f2f2;
  --muted:#a4a4a4;
  --panel:rgba(18,18,18,.96);
  --line:rgba(255,255,255,.12);
  --life-bg:#050505;
  --life-surface:#101010;
  --life-surface-raised:#191919;
  --life-border:rgba(255,255,255,.13);
  --life-text:#f5f5f5;
  --life-muted:#a4a4a4;
  --life-accent:#d8d8d8;
}
.stApp {
  background:radial-gradient(ellipse at 50% -20%,rgba(255,255,255,.055),transparent 48%),linear-gradient(180deg,#090909 0%,#050505 58%,#080808 100%) !important;
  color:#f2f2f2 !important;
}
[data-testid="stSidebar"] {
  background:linear-gradient(180deg,#101010,#070707) !important;
  border-right:1px solid rgba(255,255,255,.10) !important;
}
.hero {
  background:linear-gradient(125deg,#191919 0%,#101010 58%,#151515 100%) !important;
  border:1px solid rgba(255,255,255,.13) !important;
  box-shadow:0 24px 70px rgba(0,0,0,.48),inset 0 1px rgba(255,255,255,.045) !important;
}
.hero:after {
  border-color:rgba(255,255,255,.12) !important;
  box-shadow:0 0 0 17px rgba(255,255,255,.018),0 0 0 36px rgba(255,255,255,.012),inset 0 0 45px rgba(255,255,255,.045) !important;
  background:radial-gradient(circle at 38% 35%,rgba(255,255,255,.10),rgba(255,255,255,.025) 42%,transparent 70%) !important;
}
.hero-kicker { color:#c4c4c4 !important; }
.hero p { color:#bcbcbc !important; }
.dimension {
  background:linear-gradient(145deg,#1a1a1a,#101010) !important;
  border-color:rgba(255,255,255,.12) !important;
  box-shadow:0 12px 32px rgba(0,0,0,.36),inset 0 1px rgba(255,255,255,.025) !important;
}
.dimension:after {
  border-color:rgba(255,255,255,.09) !important;
  box-shadow:0 0 0 13px rgba(255,255,255,.012),0 0 0 28px rgba(255,255,255,.008) !important;
}
div[data-testid="stMetric"],
[data-testid="stVerticalBlockBorderWrapper"],
[data-testid="stVerticalBlockBorderWrapper"] > div,
.stApp [data-testid="stContainer"] {
  background:linear-gradient(145deg,#191919,#101010) !important;
  border-color:rgba(255,255,255,.12) !important;
  box-shadow:0 12px 30px rgba(0,0,0,.30) !important;
}
.stApp div.stButton>button,
.stApp div.stFormSubmitButton>button,
.stApp [data-testid="stButton"] button,
.stApp [data-testid="stFormSubmitButton"] button {
  background:linear-gradient(180deg,#303030,#202020) !important;
  color:#fff !important;
  -webkit-text-fill-color:#fff !important;
  border:1px solid #555 !important;
  box-shadow:0 6px 18px rgba(0,0,0,.28) !important;
}
.stApp div.stButton>button:hover,
.stApp div.stFormSubmitButton>button:hover {
  background:linear-gradient(180deg,#3a3a3a,#282828) !important;
  border-color:#888 !important;
}
.stApp [data-testid="stButton"] button:disabled,
.stApp [data-testid="stFormSubmitButton"] button:disabled {
  background:#171717 !important;
  border-color:#333 !important;
  color:#888 !important;
  -webkit-text-fill-color:#888 !important;
}
.stApp [data-testid="stTabs"] button[aria-selected="true"] {
  color:#fff !important;
  border-bottom-color:#d0d0d0 !important;
}
.stApp [data-baseweb="select"] > div,
.stApp [data-testid="stDateInput"] > div,
.stApp [data-testid="stNumberInput"] > div,
.stApp input:not([type="checkbox"]):not([type="radio"]),
.stApp textarea,
.stApp select,
.stApp [data-baseweb="input"],
.stApp [data-baseweb="textarea"],
.stApp [data-baseweb="base-input"] {
  background-color:#141414 !important;
  border-color:#484848 !important;
  color:#f4f4f4 !important;
  -webkit-text-fill-color:#f4f4f4 !important;
}
.stApp input:focus,.stApp textarea:focus { outline-color:#bdbdbd !important; }
.stApp input::selection,.stApp textarea::selection { background:#666 !important;color:#fff !important; }
.stApp [role="listbox"],.stApp [role="option"] { background:#171717 !important;color:#f4f4f4 !important; }
.stApp [data-testid="stAlert"],.stApp [data-testid="stAlert"]>div,.stApp [role="alert"],.stApp [data-baseweb="notification"] {
  background:linear-gradient(120deg,#1b1b1b,#111) !important;
  border-color:#454545 !important;
}
.stApp [data-testid="stAlert"] svg,.stApp [role="alert"] svg { color:#d0d0d0 !important; }
.stApp a { color:#d2d2d2 !important; }
.stApp a:hover { color:#fff !important; }

</style>
""", unsafe_allow_html=True)

def navigate_to(page_name):
    st.session_state["workspace_nav"] = page_name


def api(method, path, payload=None, params=None):
    headers = {}
    token = st.session_state.get("token")
    if token: headers["Authorization"] = f"Bearer {token}"
    try:
        response = requests.request(method, API + path, json=payload, params=params, headers=headers, timeout=20)
        if response.status_code == 401 and token:
            # Expired/revoked sessions should return to login instead of leaving
            # the user on a workspace that can no longer load or save data.
            st.session_state.token = None
            st.session_state.user = None
            st.warning("Your session has expired. Please log in again; your saved data is still in your account.")
            st.rerun()
        if response.status_code >= 400:
            try: detail = response.json().get("detail", response.text)
            except Exception: detail = response.text
            st.error(f"Request failed ({response.status_code}): {detail}")
            return None
        if response.status_code == 204: return {}
        return response.json() if response.content else {}
    except requests.RequestException as exc:
        st.error(f"Backend connection issue: {exc}")
        return None


def razorpay_subscription_checkout(checkout):
    token = st.session_state.get("token", "")
    options = {
        "key": checkout["key_id"],
        "subscription_id": checkout["subscription_id"],
        "name": "LIFE OS",
        "description": f'{checkout.get("plan_name", "LIFE OS plan")} monthly subscription',
        "theme": {"color": "#6478ff"},
        "handler": None,
    }
    options_json = json.dumps(options)
    api_json = json.dumps(API)
    token_json = json.dumps(token)
    sub_json = json.dumps(checkout["subscription_id"])
    html = f"""
    <div style="font-family:Arial,sans-serif;color:#edf2ff;background:#111c35;border:1px solid #53658c;border-radius:14px;padding:14px">
      <p style="margin:0 0 10px;font-weight:600">Secure Razorpay checkout</p>
      <button id="lifeos-pay" style="background:#6578ff;color:white;border:0;border-radius:9px;padding:11px 16px;font-weight:700;cursor:pointer">Continue to payment</button>
      <p id="lifeos-result" style="font-size:13px;color:#c5d1ee;margin:10px 0 0">Your subscription will activate only after server-side verification and Razorpay confirmation.</p>
    </div>
    <script src="https://checkout.razorpay.com/v1/checkout.js"></script>
    <script>
    const opts = {options_json};
    const apiUrl = {api_json};
    const bearer = {token_json};
    const subscriptionId = {sub_json};
    const button = document.getElementById("lifeos-pay");
    const result = document.getElementById("lifeos-result");
    button.addEventListener("click", function() {{
      if (!window.Razorpay) {{
        result.textContent = "Secure checkout could not load. Check your connection and try again.";
        return;
      }}
      button.disabled = true;
      button.textContent = "Opening secure checkout…";
      const rzp = new Razorpay({{
        ...opts,
        handler: async function(response) {{
          result.textContent = "Verifying payment securely…";
          try {{
            const verified = await fetch(apiUrl + "/billing/verify", {{
              method: "POST",
              headers: {{"Content-Type":"application/json","Authorization":"Bearer " + bearer}},
              body: JSON.stringify({{
                subscription_id: subscriptionId,
                razorpay_payment_id: response.razorpay_payment_id,
                razorpay_signature: response.razorpay_signature
              }})
            }});
            const data = await verified.json();
            if (!verified.ok) throw new Error(data.detail || "Verification failed");
            result.textContent = "Payment signature verified. Subscription status: " + data.status + ". Refresh LIFE OS in a moment for webhook activation.";
            button.textContent = "Payment verification received";
          }} catch (error) {{
            result.textContent = "Payment verification is pending: " + error.message + ". Do not pay again until you check your subscription status or contact support.";
            button.disabled = false;
            button.textContent = "Check payment status";
          }}
        }},
        modal: {{ ondismiss: function() {{
          if (!result.textContent.includes("verified") && !result.textContent.includes("pending")) {{
            result.textContent = "Checkout closed. Your plan remains unchanged until payment is verified.";
          }}
          button.disabled = false;
          button.textContent = "Continue to payment";
        }} }}
      }});
      rzp.on("payment.failed", function(event) {{
        const description = event && event.error && event.error.description;
        result.textContent = "Payment failed: " + (description || "Please try again or contact support.");
        button.disabled = false;
        button.textContent = "Try payment again";
      }});
      rzp.open();
    }});
    </script>
    """
    components.html(html, height=145, scrolling=False)


def pricing_page():
    st.header("✦ LIFE OS plans")
    st.caption("Start free. Upgrade when you are ready.")
    current = api("GET", "/billing/me") if st.session_state.get("token") else {"plan_code": "free", "status": "free"}
    if current:
        st.info(f'Your current plan: **{current.get("plan_name", current.get("plan_code", "Free"))}** · Status: **{current.get("status", "free")}**')
        if current.get("status") in {"authenticated", "pending"}:
            st.caption("Razorpay has received the subscription authentication. Final activation is confirmed by its webhook.")
        if current.get("status") in {"active", "authenticated", "created", "pending", "halted"}:
            if st.button("Cancel subscription", key="cancel_billing_subscription"):
                cancelled = api("POST", "/billing/cancel")
                if cancelled and cancelled.get("cancelled"):
                    st.success("Your subscription has been cancelled.")
                    st.rerun()
        if st.button("Refresh subscription status", key="refresh_billing_status"):
            refreshed = api("GET", "/billing/me")
            if refreshed is not None:
                current = refreshed
                st.session_state["flash_message"] = (
                    f'Subscription status refreshed: {current.get("status", "free")}.'
                )
                st.rerun()
    available = api("GET", "/billing/plans") or []
    plan_status = {item["code"]: item for item in available}
    plans = [
        ("Free", "₹0", "free", ["Four life dimensions", "Goals, tasks and habits", "Basic weekly review"]),
        ("Founding Member", "₹99", "starter", ["Everything in Free", "Founding-member early access", "Support the product"]),
        ("Pro", "₹299", "pro", ["Everything in Free", "Advanced planning and insights", "Future AI-powered workflows"]),
        ("Premium", "₹599", "premium", ["Everything in Pro", "Future premium workflows", "Priority feature feedback"]),
    ]
    cols = st.columns(4)
    for col, (name, price, code, features) in zip(cols, plans):
        with col:
            with st.container(border=True):
                st.subheader(name)
                st.markdown(f"## {price}<span style='font-size:13px;color:#aebbd5'> / month</span>", unsafe_allow_html=True)
                for feature in features:
                    st.write("✓ " + feature)
                if code == "free":
                    st.success("Available now")
                elif not plan_status.get(code, {}).get("checkout_enabled", False):
                    st.info("Coming soon")
                elif not st.session_state.get("token"):
                    st.caption("Login to subscribe")
                elif current and current.get("plan_code") == code and current.get("status") == "active":
                    st.success("Your active plan")
                else:
                    if st.button(f"Choose {name}", key=f"choose_plan_{code}", use_container_width=True):
                        result = api("POST", "/billing/checkout", {"plan_code": code})
                        if result and result.get("subscription_id") and result.get("key_id"):
                            st.success("Subscription created. Continue with secure checkout below.")
                            razorpay_subscription_checkout(result)
    st.caption("Prices are proposed. Test-mode payments must be fully verified before live keys are enabled. Paid features must be delivered before public charging.")

def hero():
    st.markdown('<div class="hero"><div class="hero-kicker">A CLEARER WAY TO RUN YOUR LIFE</div><h1>Make room for what matters.</h1><p>Bring your goals, routines, work and money into one considered workspace.</p></div>', unsafe_allow_html=True)


def render_footer():
    st.divider()
    st.markdown(
        """<div style="text-align:center;padding:14px 8px 24px;color:#aebbd5;font-size:13px;line-height:1.8">
        <strong style="color:#e8edff">✦ LIFE OS</strong> · One workspace. Your entire life.<br>
        <a href="https://github.com/rishurajput962567-stack/life-os/blob/main/PRIVACY.md" target="_blank" style="color:#b9d7ff">Privacy notice</a>
        &nbsp;·&nbsp;
        <a href="https://github.com/rishurajput962567-stack/life-os/issues" target="_blank" style="color:#b9d7ff">Support</a><br>
        <span style="color:#8492b2">Early beta · Finance entries are manual · No bank connection</span>
        </div>""",
        unsafe_allow_html=True,
    )

if "token" not in st.session_state: st.session_state.token = None
if "user" not in st.session_state: st.session_state.user = None

# Recover the profile when Streamlit restores a valid token but loses the user object.
# Without this guard, the sidebar dereferences None and the workspace crashes.
if st.session_state.token and not isinstance(st.session_state.user, dict):
    recovered_user = api("GET", "/me")
    if recovered_user:
        st.session_state.user = recovered_user
    else:
        st.session_state.token = None
        st.session_state.user = None

if "flash_message" in st.session_state:
    st.success(st.session_state.pop("flash_message"))

if not st.session_state.token:
    hero()
    st.subheader("Your life, in sync.")
    st.markdown("**One workspace for the four areas competing for your attention.** Set goals, turn them into actions and review your progress without juggling scattered notes.")
    c1, c2 = st.columns(2)
    with c1:
        with st.container(border=True):
            st.markdown("### 🧠 Mind")
            st.write("Keep goals, habits and private journal reflections together.")
        with st.container(border=True):
            st.markdown("### 🚀 Career")
            st.write("Organise study, skills, projects and the next actions that move you forward.")
    with c2:
        with st.container(border=True):
            st.markdown("### ⚡ Body")
            st.write("Track fitness and wellbeing goals with simple habit check-ins.")
        with st.container(border=True):
            st.markdown("### 💎 Finance")
            st.write("Manually track income, expenses and savings goals. No bank connection.")
    st.info("Early beta: the goal planner currently uses curated starter templates, not a live AI model. Start free and help shape what comes next.")
    with st.container(border=True):
        mode = st.radio("Welcome", ["Login", "Create account"], horizontal=True)
        with st.form("auth_form"):
            name = st.text_input("Name (required)") if mode == "Create account" else None
            email = st.text_input("Email (required)")
            password = st.text_input("Password (required)", type="password", help="Use at least 10 characters.")
            submit = st.form_submit_button("Continue", use_container_width=True)
        if submit:
            if mode == "Create account":
                if not name or not email or len(password) < 10:
                    st.warning("Enter your name, email and a password with at least 10 characters.")
                else:
                    result = api("POST", "/auth/register", {"name":name.strip(),"email":email.strip(),"password":password})
                    if result is not None:
                        login_result = api("POST", "/auth/login", {"email":email.strip(),"password":password})
                        if login_result:
                            st.session_state.token = login_result["access_token"]
                            st.session_state.user = login_result["user"]
                            st.session_state["flash_message"] = "Welcome to LIFE OS. Your private workspace is ready."
                            st.rerun()
                        else:
                            st.success("Account created. Please switch to Login to continue.")
            else:
                result = api("POST", "/auth/login", {"email":email.strip(),"password":password})
                if result:
                    st.session_state.token = result["access_token"]
                    st.session_state.user = result["user"]
                    st.rerun()
    st.caption("Your password is protected with Argon2 hashing. Use a unique password.")
    st.markdown("[Privacy notice](https://github.com/rishurajput962567-stack/life-os/blob/main/PRIVACY.md) · [Support](https://github.com/rishurajput962567-stack/life-os/issues)")
    st.divider()
    pricing_page()
    render_footer()
    st.stop()

with st.sidebar:
    st.markdown("## ✦ LIFE OS")
    st.caption(f"Welcome, {st.session_state.user.get('name','Builder')}")
    st.markdown("[Privacy & support](https://github.com/rishurajput962567-stack/life-os/blob/main/PRIVACY.md)")
    page = st.radio("Workspace", ["Overview", "Mind", "Body", "Career", "Finance", "Life Modules", "Goal Planner", "Weekly Review", "Pricing", "Account"], key="workspace_nav")
    if st.button("Log out", use_container_width=True):
        result = api("POST", "/auth/logout")
        if result is not None:
            st.session_state.token = None
            st.session_state.user = None
            st.rerun()

hero()
dims = {"Mind":"mind","Body":"body","Career":"career","Finance":"finance"}
icons = {"Mind":"🧠","Body":"⚡","Career":"🚀","Finance":"💎"}

if page == "Overview":
    data = api("GET", "/dashboard")
    if data:
        a,b,c,d = st.columns(4)
        a.metric("Active goals", data["active_goals"])
        b.metric("Total tasks", data["total_tasks"])
        c.metric("Completed", data["completed_tasks"])
        d.metric("Completion", f'{data["completion_rate"]}%')
        st.subheader("Your four dimensions")
        cols = st.columns(4)
        for col, label in zip(cols, dims):
            stats = data["dimensions"][dims[label]]
            with col:
                st.markdown(f'<div class="dimension"><b>{icons[label]} {label}</b><br><small>{stats["goals"]} goals · {stats["tasks"]} tasks</small></div>', unsafe_allow_html=True)
                st.button(f"Open {label}", key=f"overview_open_{label.lower()}", use_container_width=True, on_click=navigate_to, args=(label,))
        st.subheader("Your timeline")
        st.caption(f"Today · {date.today().strftime('%A, %d %B %Y')} · Plan → Act → Review")
        st.progress(data["completion_rate"]/100)
        st.caption("Your completion rate across all tasks.")
        st.info("Start with one meaningful action in each dimension. Small consistent wins compound.")
        today_data = api("GET", "/today")
        if today_data:
            st.subheader("Today's actions")
            if today_data["tasks"]:
                for task in today_data["tasks"]:
                    status_label = " · OVERDUE" if task.get("overdue") else ""
                    st.write(("✅ " if task["done"] else "⬜ ") + f'{task["title"]} · {task["dimension"].title()}{status_label}')
            else:
                st.caption("No tasks due today yet. Create a goal or generate a starter plan.")
            if today_data["habits"]:
                st.subheader("Today's habit check-ins")
                for habit in today_data["habits"]:
                    st.write(("✅ " if habit["checked_in"] else "◯ ") + f'{habit["title"]} · {habit["dimension"].title()}')

elif page in dims and page != "Finance":
    dimension = dims[page]
    st.header(f'{icons[page]} {page}')
    st.caption({"Mind":"Clarity, learning, reflection and mental growth.","Body":"Movement, fitness, recovery and daily wellbeing.","Career":"Skills, study, projects and professional growth.","Finance":"Income, expenses, savings and money goals."}[page])
    goals = api("GET", "/goals", params={"dimension":dimension}) or []
    tasks = api("GET", "/tasks", params={"dimension":dimension}) or []
    habits = [h for h in (api("GET","/habits") or []) if h["dimension"] == dimension]
    c1,c2,c3 = st.columns(3)
    c1.metric("Goals",len(goals)); c2.metric("Tasks",len(tasks)); c3.metric("Habits",len(habits))
    tab_names = ["Goals", "Tasks", "Habits"] + (["Journal & mood"] if page == "Mind" else ["Workout log"] if page == "Body" else ["Skills & learning"] if page == "Career" else [])
    tabs = st.tabs(tab_names)
    tab1, tab2, tab3 = tabs[:3]
    with tab1:
        with st.form(f"{dimension}_goal"):
            title=st.text_input("Goal")
            desc=st.text_area("Why does this matter?")
            target=st.date_input("Target date",value=date.today())
            if st.form_submit_button("Add goal") and title.strip():
                if api("POST","/goals",{"dimension":dimension,"title":title.strip(),"description":desc,"target_date":str(target)}) is not None: st.rerun()
        for g in goals:
            with st.expander(f'{g["title"]} · {g["status"]}'):
                st.write(g.get("description") or "No description")
                st.caption(f'Target: {g.get("target_date") or "Not set"}')
                try:
                    goal_target = date.fromisoformat(g["target_date"]) if g.get("target_date") else date.today()
                except (TypeError, ValueError):
                    goal_target = date.today()
                with st.form(f'goal_edit_{g["id"]}'):
                    edit_goal_title = st.text_input("Goal title", value=g["title"], key=f'goal_title_{g["id"]}')
                    edit_goal_desc = st.text_area("Description", value=g.get("description") or "", key=f'goal_desc_{g["id"]}')
                    edit_goal_target = st.date_input("Target date", value=goal_target, key=f'goal_target_{g["id"]}')
                    if st.form_submit_button("Save goal changes"):
                        if edit_goal_title.strip():
                            result = api("PATCH", f'/goals/{g["id"]}', {"title":edit_goal_title.strip(),"description":edit_goal_desc,"target_date":str(edit_goal_target)})
                            if result is not None:
                                st.session_state["flash_message"] = "Goal updated."
                                st.rerun()
                        else:
                            st.warning("Goal title cannot be empty.")
                if st.button("Mark completed",key=f'goal_done_{g["id"]}'):
                    result=api("PATCH",f'/goals/{g["id"]}',{"status":"completed"})
                    if result is not None: st.rerun()
                if st.button("Delete goal",key=f'goal_del_{g["id"]}'):
                    result=api("DELETE",f'/goals/{g["id"]}')
                    if result is not None: st.rerun()
    with tab2:
        goal_opts={f'{g["title"]} · #{g["id"]}':g["id"] for g in goals}
        with st.form(f"{dimension}_task"):
            title=st.text_input("Task")
            priority=st.selectbox("Priority",["low","medium","high"],index=1)
            due=st.date_input("Due date",value=date.today())
            goal_label=st.selectbox("Linked goal",["None"]+list(goal_opts))
            if st.form_submit_button("Add task") and title.strip():
                result=api("POST","/tasks",{"dimension":dimension,"title":title.strip(),"priority":priority,"due_date":str(due),"goal_id":goal_opts.get(goal_label)})
                if result is not None: st.rerun()
        for t in tasks:
            with st.expander(f'Edit task · {t["title"]}'):
                try:
                    task_due = date.fromisoformat(t["due_date"]) if t.get("due_date") else date.today()
                except (TypeError, ValueError):
                    task_due = date.today()
                with st.form(f'task_edit_{t["id"]}'):
                    edit_task_title = st.text_input("Task title", value=t["title"], key=f'task_title_{t["id"]}')
                    edit_task_priority = st.selectbox("Priority", ["low","medium","high"], index=["low","medium","high"].index(t["priority"]) if t["priority"] in ["low","medium","high"] else 1, key=f'task_priority_{t["id"]}')
                    edit_task_due = st.date_input("Due date", value=task_due, key=f'task_due_{t["id"]}')
                    if st.form_submit_button("Save task changes"):
                        if edit_task_title.strip():
                            result = api("PATCH", f'/tasks/{t["id"]}', {"title":edit_task_title.strip(),"priority":edit_task_priority,"due_date":str(edit_task_due)})
                            if result is not None:
                                st.session_state["flash_message"] = "Task updated."
                                st.rerun()
                        else:
                            st.warning("Task title cannot be empty.")
            x,y,z=st.columns([5,1,1])
            x.write(("✅ " if t["done"] else "⬜ ")+t["title"]+f' · {t["priority"]}')
            if y.button("Undo" if t["done"] else "Done",key=f'task_{t["id"]}'):
                result=api("PATCH",f'/tasks/{t["id"]}/complete',params={"done":str(not t["done"]).lower()})
                if result is not None: st.rerun()
            if z.button("Delete",key=f'task_del_{t["id"]}'):
                result=api("DELETE",f'/tasks/{t["id"]}')
                if result is not None: st.rerun()
    with tab3:
        with st.form(f"{dimension}_habit"):
            title=st.text_input("Habit name")
            frequency=st.selectbox("Frequency",["daily","weekly"])
            if st.form_submit_button("Add habit") and title.strip():
                result=api("POST","/habits",{"dimension":dimension,"title":title.strip(),"frequency":frequency})
                if result is not None: st.rerun()
        for h in habits:
            checkins = api("GET", f'/habits/{h["id"]}/checkins') or []
            checked_today = any(item["date"] == str(date.today()) and item["done"] for item in checkins)
            with st.expander(f'Edit habit · {h["title"]}'):
                with st.form(f'habit_edit_{h["id"]}'):
                    edit_habit_title = st.text_input("Habit name", value=h["title"], key=f'habit_title_{h["id"]}')
                    edit_habit_frequency = st.selectbox("Frequency", ["daily","weekly"], index=0 if h["frequency"] == "daily" else 1, key=f'habit_frequency_{h["id"]}')
                    if st.form_submit_button("Save habit changes"):
                        if edit_habit_title.strip():
                            result = api("PATCH", f'/habits/{h["id"]}', {"title":edit_habit_title.strip(),"frequency":edit_habit_frequency})
                            if result is not None:
                                st.session_state["flash_message"] = "Habit updated."
                                st.rerun()
                        else:
                            st.warning("Habit name cannot be empty.")
            x,y,z=st.columns([4,1,1])
            x.write(("✅ " if checked_today else "◯ ") + f'{h["title"]} · {h["frequency"]}')
            if y.button("Undo" if checked_today else "Check in",key=f'habit_{h["id"]}'):
                result=api("POST",f'/habits/{h["id"]}/checkins',{"checkin_date":str(date.today()),"done":not checked_today})
                if result is not None:
                    st.session_state["flash_message"] = "Habit check-in updated."
                    st.rerun()
            if z.button("Delete",key=f'habit_del_{h["id"]}'):
                result=api("DELETE",f'/habits/{h["id"]}')
                if result is not None:
                    st.session_state["flash_message"] = "Habit deleted."
                    st.rerun()
    if page == "Career":
        with tabs[3]:
            st.caption("Track skills, proficiency, target levels and weekly learning time.")
            skills = api("GET", "/career/skills") or []
            with st.form("career_skill_form"):
                skill_name = st.text_input("Skill", placeholder="Python, SQL, communication...")
                skill_category = st.text_input("Category", value="Technical")
                sc1, sc2, sc3 = st.columns(3)
                skill_level = sc1.select_slider("Current level", options=[1,2,3,4,5], value=1)
                skill_target = sc2.select_slider("Target level", options=[1,2,3,4,5], value=5)
                skill_hours = sc3.number_input("Weekly learning hours", min_value=0.0, max_value=168.0, value=0.0, step=0.5)
                skill_notes = st.text_area("Learning notes", placeholder="Courses, projects or next milestone...")
                if st.form_submit_button("Add skill") and skill_name.strip():
                    result = api("POST", "/career/skills", {"name":skill_name.strip(),"category":skill_category.strip() or "General","level":skill_level,"target_level":skill_target,"weekly_hours":skill_hours,"notes":skill_notes.strip() or None})
                    if result is not None: st.rerun()
            if not skills:
                st.info("No skills yet. Add the first skill you want to develop.")
            else:
                total_hours = sum(float(x.get("weekly_hours",0)) for x in skills)
                average = sum(x["level"] / max(1,x["target_level"]) for x in skills) / len(skills) * 100
                k1,k2,k3 = st.columns(3)
                k1.metric("Skills tracked",len(skills)); k2.metric("Weekly learning hours",f"{total_hours:g} h"); k3.metric("Average target progress",f"{average:.0f}%")
                for skill in skills:
                    with st.expander(f'{skill["name"]} · Level {skill["level"]}/{skill["target_level"]}'):
                        st.progress(min(1.0, skill["level"] / max(1,skill["target_level"])))
                        with st.form(f'career_skill_edit_{skill["id"]}'):
                            en = st.text_input("Skill name",value=skill["name"],key=f'career_skill_name_{skill["id"]}')
                            ec = st.text_input("Category",value=skill["category"],key=f'career_skill_cat_{skill["id"]}')
                            el = st.select_slider("Current level",options=[1,2,3,4,5],value=skill["level"],key=f'career_skill_level_{skill["id"]}')
                            et = st.select_slider("Target level",options=[1,2,3,4,5],value=skill["target_level"],key=f'career_skill_target_{skill["id"]}')
                            eh = st.number_input("Weekly hours",min_value=0.0,max_value=168.0,value=float(skill["weekly_hours"]),step=0.5,key=f'career_skill_hours_{skill["id"]}')
                            enotes = st.text_area("Notes",value=skill.get("notes") or "",key=f'career_skill_notes_{skill["id"]}')
                            if st.form_submit_button("Save skill"):
                                result = api("PATCH",f'/career/skills/{skill["id"]}',{"name":en.strip(),"category":ec.strip(),"level":el,"target_level":et,"weekly_hours":eh,"notes":enotes.strip() or None})
                                if result is not None: st.rerun()
                        if st.button("Delete skill",key=f'career_skill_del_{skill["id"]}'):
                            result = api("DELETE",f'/career/skills/{skill["id"]}')
                            if result is not None: st.rerun()

    if page == "Body":
        with tabs[3]:
            st.caption("Log strength and cardio sessions. Your workout history is private to your account.")
            with st.form("body_workout_form"):
                workout_exercise = st.text_input("Exercise", placeholder="Squats, bench press, running...")
                workout_date = st.date_input("Workout date", value=date.today())
                wc1, wc2 = st.columns(2)
                workout_sets = wc1.number_input("Sets (optional)", min_value=0, max_value=100, value=0, step=1)
                workout_reps = wc2.number_input("Reps (optional)", min_value=0, max_value=1000, value=0, step=1)
                wc3, wc4 = st.columns(2)
                workout_weight = wc3.number_input("Weight in kg (optional)", min_value=0.0, max_value=2000.0, value=0.0, step=2.5)
                workout_duration = wc4.number_input("Duration in minutes (optional)", min_value=0, max_value=1440, value=0, step=5)
                workout_notes = st.text_area("Notes (optional)", placeholder="How did the session feel?")
                if st.form_submit_button("Save workout") and workout_exercise.strip():
                    saved = api("POST", "/body/workouts", {
                        "workout_date": str(workout_date),
                        "exercise": workout_exercise.strip(),
                        "sets": int(workout_sets) or None,
                        "reps": int(workout_reps) or None,
                        "weight_kg": float(workout_weight) or None,
                        "duration_minutes": int(workout_duration) or None,
                        "notes": workout_notes.strip() or None,
                    })
                    if saved is not None:
                        st.session_state["flash_message"] = "Workout saved to your private log."
                        st.rerun()
            workout_logs = api("GET", "/body/workouts") or []
            st.subheader("Workout history")
            if not workout_logs:
                st.info("No workouts logged yet. Save your first session above.")
            else:
                total_sessions = len({item["workout_date"] for item in workout_logs})
                st.metric("Logged sessions", total_sessions)
                current_week_start = date.today() - __import__("datetime").timedelta(days=date.today().weekday())
                this_week = [item for item in workout_logs if current_week_start <= date.fromisoformat(item["workout_date"]) <= date.today()]
                weekly_minutes = sum(item.get("duration_minutes") or 0 for item in this_week)
                weekly_sets = sum(item.get("sets") or 0 for item in this_week)
                pr_by_exercise = {}
                for item in workout_logs:
                    load = item.get("weight_kg")
                    if load is not None:
                        pr_by_exercise[item["exercise"]] = max(pr_by_exercise.get(item["exercise"], 0), load)
                p1,p2 = st.columns(2)
                p1.metric("Sessions this week",len({item["workout_date"] for item in this_week}))
                p2.metric("Training time this week",f"{weekly_minutes} min")
                st.caption(f"Total sets logged this week: {weekly_sets}")
                if pr_by_exercise:
                    st.subheader("Personal bests · highest logged weight")
                    for exercise, load in sorted(pr_by_exercise.items()):
                        st.write(f"🏅 {exercise}: {load:g} kg")
                else:
                    st.caption("Personal bests appear when you log a weight for an exercise.")
                for workout in workout_logs[:30]:
                    summary = f'{workout["exercise"]} · {workout["workout_date"]}'
                    with st.expander(summary):
                        details = []
                        if workout.get("sets") is not None and workout.get("reps") is not None:
                            details.append(f'{workout["sets"]} sets × {workout["reps"]} reps')
                        if workout.get("weight_kg") is not None:
                            details.append(f'{workout["weight_kg"]:g} kg')
                        if workout.get("duration_minutes") is not None:
                            details.append(f'{workout["duration_minutes"]} min')
                        st.write(" · ".join(details) if details else "No set, rep or duration details recorded.")
                        if workout.get("notes"):
                            st.caption(workout["notes"])
                        if st.button("Delete workout", key=f'body_workout_delete_{workout["id"]}'):
                            deleted = api("DELETE", f'/body/workouts/{workout["id"]}')
                            if deleted is not None:
                                st.session_state["flash_message"] = "Workout deleted."
                                st.rerun()

    if page == "Mind":
        with tabs[3]:
            st.caption("A private space to record your mood and reflect on your mental wellbeing.")
            with st.form("mind_journal_form"):
                mind_mood = st.select_slider("How are you feeling today?", options=["Low", "Okay", "Good", "Great"], value="Good")
                mind_reflection = st.text_area("What's on your mind?", placeholder="Write a private reflection...")
                if st.form_submit_button("Save mood & reflection") and mind_reflection.strip():
                    saved = api("POST", "/journal", {
                        "entry_date": str(date.today()),
                        "mood": mind_mood,
                        "content": mind_reflection.strip(),
                    })
                    if saved is not None:
                        st.session_state["flash_message"] = "Your mood and reflection were saved privately."
                        st.rerun()
            mind_entries = api("GET", "/journal") or []
            st.subheader("Recent reflections")
            if not mind_entries:
                st.info("Your journal is empty. Add your first mood check-in above.")
            for entry in mind_entries[:10]:
                with st.expander(f'{entry["entry_date"]} · {entry.get("mood") or "Reflection"}'):
                    with st.form(f'mind_journal_edit_{entry["id"]}'):
                        updated_mood = st.select_slider(
                            "Mood",
                            options=["Low", "Okay", "Good", "Great"],
                            value=entry.get("mood") if entry.get("mood") in ["Low", "Okay", "Good", "Great"] else "Okay",
                            key=f'mind_mood_{entry["id"]}',
                        )
                        updated_reflection = st.text_area(
                            "Reflection",
                            value=entry["content"],
                            key=f'mind_reflection_{entry["id"]}',
                        )
                        if st.form_submit_button("Save changes"):
                            if updated_reflection.strip():
                                saved = api("PATCH", f'/journal/{entry["id"]}', {
                                    "mood": updated_mood,
                                    "content": updated_reflection.strip(),
                                })
                                if saved is not None:
                                    st.session_state["flash_message"] = "Journal entry updated."
                                    st.rerun()
                            else:
                                st.warning("Reflection cannot be empty.")
                    if st.button("Delete entry", key=f'mind_journal_delete_{entry["id"]}'):
                        deleted = api("DELETE", f'/journal/{entry["id"]}')
                        if deleted is not None:
                            st.session_state["flash_message"] = "Journal entry deleted."
                            st.rerun()

elif page == "Finance":
    st.header("💎 Finance")
    st.caption("Track personal income and expenses. This is a manual tracker, not a bank connection.")
    records=api("GET","/finance/transactions") or []
    income=sum(x["amount"] for x in records if x["kind"]=="income")
    expenses=sum(x["amount"] for x in records if x["kind"]=="expense")
    a,b,c=st.columns(3); a.metric("Income",f"₹{income:,.2f}"); b.metric("Expenses",f"₹{expenses:,.2f}"); c.metric("Balance",f"₹{income-expenses:,.2f}")
    with st.form("finance_form"):
        kind=st.selectbox("Type",["expense","income"])
        amount=st.number_input("Amount (₹)",min_value=1.0,step=100.0)
        category=st.text_input("Category",placeholder="Food, salary, travel...")
        note=st.text_input("Note")
        txdate=st.date_input("Date",value=date.today())
        if st.form_submit_button("Save transaction") and category.strip():
            result=api("POST","/finance/transactions",{"kind":kind,"amount":amount,"category":category.strip(),"note":note,"transaction_date":str(txdate)})
            if result is not None: st.rerun()
    for r in records:
        with st.expander(f'{"➕" if r["kind"]=="income" else "➖"} ₹{r["amount"]:,.2f} · {r["category"]} · {r["transaction_date"]}'):
            try:
                existing_date = date.fromisoformat(r["transaction_date"])
            except (TypeError, ValueError):
                existing_date = date.today()
            with st.form(f'tx_edit_{r["id"]}'):
                edit_kind = st.selectbox("Type", ["expense", "income"], index=0 if r["kind"] == "expense" else 1, key=f'tx_kind_{r["id"]}')
                edit_amount = st.number_input("Amount (₹)", min_value=0.01, value=float(r["amount"]), step=100.0, key=f'tx_amount_{r["id"]}')
                edit_category = st.text_input("Category", value=r["category"], key=f'tx_category_{r["id"]}')
                edit_note = st.text_input("Note", value=r.get("note") or "", key=f'tx_note_{r["id"]}')
                edit_date = st.date_input("Date", value=existing_date, key=f'tx_date_{r["id"]}')
                if st.form_submit_button("Save changes"):
                    if edit_category.strip():
                        result = api("PATCH", f'/finance/transactions/{r["id"]}', {"kind":edit_kind,"amount":edit_amount,"category":edit_category.strip(),"note":edit_note,"transaction_date":str(edit_date)})
                        if result is not None:
                            st.session_state["flash_message"] = "Transaction updated."
                            st.rerun()
                    else:
                        st.warning("Enter a category before saving.")
            if st.button("Delete transaction", key=f'tx_del_{r["id"]}'):
                result=api("DELETE",f'/finance/transactions/{r["id"]}')
                if result is not None:
                    st.session_state["flash_message"] = "Transaction deleted."
                    st.rerun()
    st.divider()
    st.subheader("Monthly budget & spending analytics")
    selected_month = st.date_input("Budget month", value=date.today().replace(day=1), key="finance_budget_month").strftime("%Y-%m")
    analytics = api("GET", "/finance/analytics", params={"month":selected_month}) or {}
    ba,bb = st.columns(2)
    ba.metric("This month's income",f'₹{analytics.get("income",0):,.0f}')
    bb.metric("This month's expenses",f'₹{analytics.get("expenses",0):,.0f}')
    with st.form("monthly_budget_form"):
        bc1,bc2 = st.columns(2)
        budget_category = bc1.text_input("Budget category",placeholder="Food, travel, shopping...")
        budget_limit = bc2.number_input("Monthly limit (₹)",min_value=1.0,step=100.0)
        if st.form_submit_button("Save monthly budget") and budget_category.strip():
            saved_budget = api("POST","/finance/budgets",{"month":selected_month,"category":budget_category.strip(),"limit_amount":budget_limit})
            if saved_budget is not None: st.rerun()
    budget_rows = api("GET","/finance/budgets",params={"month":selected_month}) or []
    for budget in budget_rows:
        spent = next((x["spent"] for x in analytics.get("categories",[]) if x["category"] == budget["category"]),0)
        ratio = spent / budget["limit_amount"] if budget["limit_amount"] else 0
        st.write(f'{budget["category"]}: ₹{spent:,.0f} / ₹{budget["limit_amount"]:,.0f}')
        st.progress(min(1.0,ratio))
        if st.button("Remove budget",key=f'budget_del_{budget["id"]}'):
            if api("DELETE",f'/finance/budgets/{budget["id"]}') is not None: st.rerun()
    if analytics.get("unbudgeted_categories"):
        st.caption("Expenses without a category budget")
        for item in analytics["unbudgeted_categories"]:
            st.write(f'{item["category"]}: ₹{item["spent"]:,.0f}')
    st.subheader("Savings goals")
    savings = api("GET","/finance/savings") or []
    with st.form("savings_goal_form"):
        savings_title = st.text_input("Savings goal",placeholder="Emergency fund, laptop...")
        sa,sb = st.columns(2)
        savings_target = sa.number_input("Target amount (₹)",min_value=1.0,step=500.0)
        savings_current = sb.number_input("Already saved (₹)",min_value=0.0,step=100.0)
        savings_date = st.date_input("Target date",value=date.today())
        if st.form_submit_button("Add savings goal") and savings_title.strip():
            if api("POST","/finance/savings",{"title":savings_title.strip(),"target_amount":savings_target,"saved_amount":savings_current,"target_date":str(savings_date)}) is not None: st.rerun()
    for goal in savings:
        progress = min(1.0,goal["saved_amount"]/goal["target_amount"]) if goal["target_amount"] else 0
        st.write(f'{goal["title"]} · ₹{goal["saved_amount"]:,.0f} / ₹{goal["target_amount"]:,.0f} · {progress:.0%}')
        st.progress(progress)
        with st.form(f'savings_update_{goal["id"]}'):
            updated_saved = st.number_input("Update saved amount (₹)",min_value=0.0,value=float(goal["saved_amount"]),step=100.0,key=f'savings_amt_{goal["id"]}')
            if st.form_submit_button("Update savings"):
                if api("PATCH",f'/finance/savings/{goal["id"]}',{"saved_amount":updated_saved}) is not None: st.rerun()
        if st.button("Delete savings goal",key=f'savings_del_{goal["id"]}'):
            if api("DELETE",f'/finance/savings/{goal["id"]}') is not None: st.rerun()
    st.divider()
    st.subheader("Financial goals and actions")
    finance_goals=api("GET","/goals",params={"dimension":"finance"}) or []
    finance_tasks=api("GET","/tasks",params={"dimension":"finance"}) or []
    with st.form("finance_goal_form"):
        goal_title=st.text_input("Savings or money goal")
        goal_date=st.date_input("Goal target date",value=date.today())
        if st.form_submit_button("Add financial goal") and goal_title.strip():
            result=api("POST","/goals",{"dimension":"finance","title":goal_title.strip(),"target_date":str(goal_date)})
            if result is not None: st.rerun()
    for g in finance_goals:
        x,y,z=st.columns([5,1,1])
        x.write(f'🎯 {g["title"]} · {g["status"]}')
        if y.button("Done",key=f'fin_goal_done_{g["id"]}'):
            result=api("PATCH",f'/goals/{g["id"]}',{"status":"completed"})
            if result is not None: st.rerun()
        if z.button("Delete",key=f'fin_goal_del_{g["id"]}'):
            result=api("DELETE",f'/goals/{g["id"]}')
            if result is not None: st.rerun()
    with st.form("finance_task_form"):
        task_title=st.text_input("Financial action")
        if st.form_submit_button("Add financial action") and task_title.strip():
            result=api("POST","/tasks",{"dimension":"finance","title":task_title.strip(),"priority":"medium"})
            if result is not None: st.rerun()
    for t in finance_tasks:
        x,y,z=st.columns([5,1,1])
        x.write(("✅ " if t["done"] else "⬜ ")+t["title"])
        if y.button("Undo" if t["done"] else "Done",key=f'fin_task_{t["id"]}'):
            result=api("PATCH",f'/tasks/{t["id"]}/complete',params={"done":str(not t["done"]).lower()})
            if result is not None: st.rerun()
        if z.button("Delete",key=f'fin_task_del_{t["id"]}'):
            result=api("DELETE",f'/tasks/{t["id"]}')
            if result is not None: st.rerun()

elif page == "Life Modules":
    st.header("🧭 LIFE OS · 25-module workspace")
    st.caption("Manage work, growth, relationships and personal life in one private place.")
    groups = {
        "WORK": [("competitions","🏆 Competitions"),("opportunities","💼 Opportunities"),("projects","🚀 Projects"),("applications","📝 Applications"),("learning","📚 Learning"),("skills","🧩 Skills")],
        "BUILD": [("goals","🎯 Goals"),("habits","✅ Habits"),("exercise","💪 Exercise"),("nutrition","🥗 Nutrition"),("books","📖 Books"),("hobbies","🎨 Hobbies"),("focus","🧠 Focus")],
        "CONNECT": [("people","🤝 People"),("call_log","📞 Call Log"),("events","🗓️ Events"),("content","📣 Content"),("socials","🌐 Socials")],
        "YOU": [("ai_coach","✨ AI Coach"),("journal","📓 Journal"),("gratitude","🌻 Gratitude"),("medical","🩺 Medical"),("weekly_review","📊 Weekly Review"),("wins","🏅 Wins"),("profile","👤 Profile")]
    }
    group = st.selectbox("Area", list(groups))
    chosen = st.selectbox("Module", groups[group], format_func=lambda x:x[1], key="life_module_picker")
    key, label = chosen
    st.subheader(label)
    with st.form("module_create_" + key, clear_on_submit=True):
        title = st.text_input("Title")
        description = st.text_area("Notes, links, next steps or takeaways")
        c1,c2 = st.columns(2)
        status_value = c1.selectbox("Status", ["active","in_progress","completed","paused","archived"])
        due = c2.date_input("Date (optional)", value=None)
        extra = st.text_input("Extra detail (optional)")
        if st.form_submit_button("Save record", use_container_width=True):
            if title.strip():
                payload = {"module_key":key,"title":title.strip(),"description":description.strip() or None,"status":status_value,"due_date":str(due) if due else None,"details":{"extra":extra.strip()} if extra.strip() else {}}
                if api("POST","/modules",payload) is not None: st.rerun()
            else: st.warning("Enter a title first.")
    records = api("GET","/modules",params={"module_key":key}) or []
    st.caption(f"{len(records)} saved records")
    for item in records:
        with st.expander(item["title"] + " · " + item["status"]):
            st.write(item.get("description") or "No notes added.")
            if item.get("due_date"): st.caption("Date: " + item["due_date"])
            extra_value = (item.get("details") or {}).get("extra")
            if extra_value: st.caption("Extra: " + extra_value)
            try:
                existing_due_date = date.fromisoformat(item["due_date"]) if item.get("due_date") else None
            except (TypeError, ValueError):
                existing_due_date = None
            with st.form("module_edit_" + str(item["id"])):
                new_title = st.text_input("Title", value=item["title"])
                new_description = st.text_area("Notes", value=item.get("description") or "")
                statuses = ["active","in_progress","completed","paused","archived"]
                new_status = st.selectbox("Status", statuses, index=statuses.index(item["status"]) if item["status"] in statuses else 0)
                new_due_date = st.date_input("Date (optional)", value=existing_due_date, key=f'module_due_{item["id"]}')
                new_extra = st.text_input("Extra detail (optional)", value=(item.get("details") or {}).get("extra", ""), key=f'module_extra_{item["id"]}')
                if st.form_submit_button("Update record"):
                    if new_title.strip():
                        update_payload = {"title":new_title.strip(),"description":new_description,"status":new_status,"due_date":str(new_due_date) if new_due_date else None,"details":{"extra":new_extra.strip()} if new_extra.strip() else {}}
                        if api("PATCH",f'/modules/{item["id"]}',update_payload) is not None: st.rerun()
                    else:
                        st.warning("Title cannot be empty.")
            if st.button("Delete record", key="module_delete_" + str(item["id"])):
                if api("DELETE",f'/modules/{item["id"]}') is not None: st.rerun()

elif page == "Goal Planner":
    st.header("✦ Goal-to-Action Planner")
    st.caption("Create a practical starter plan across your four life dimensions. Current suggestions use curated templates, not a live AI model.")
    with st.form("planner"):
        dimension=st.selectbox("Life dimension",list(dims),format_func=lambda x:f'{icons[x]} {x}')
        goal=st.text_input("What do you want to achieve?")
        horizon=st.select_slider("Plan duration",options=[7,14,30,60,90],value=30,format_func=lambda x:f"{x} days")
        if st.form_submit_button("Build my plan") and goal.strip():
            result=api("POST","/planner/plan",{"dimension":dims[dimension],"goal":goal.strip(),"horizon_days":horizon})
            if result:
                st.success(f'Created your {dimension} goal and {len(result["tasks"])} starter actions.')
                st.write(f'Target date: {result["goal"]["target_date"]}')
                for task in result["tasks"]:
                    st.write(f'• {task["title"]} — {task["due_date"]}')
                st.caption(result["note"])

elif page == "Weekly Review":
    st.header("🗓️ Weekly Review")
    data=api("GET","/weekly-review")
    if data:
        a,b,c=st.columns(3); a.metric("Tasks created",data["tasks_created"]); b.metric("Completed",data["tasks_completed"]); c.metric("Completion",f'{data["completion_rate"]}%')
        st.metric("Habit check-ins",data["habit_checkins"])
        st.progress(data["completion_rate"]/100)
    entries=api("GET","/journal") or []
    st.subheader("Mind journal")
    with st.form("journal_form"):
        mood=st.select_slider("Mood",options=["Low","Okay","Good","Great"])
        content=st.text_area("What did you learn this week? What will you improve?")
        if st.form_submit_button("Save reflection") and content.strip():
            result=api("POST","/journal",{"entry_date":str(date.today()),"mood":mood,"content":content.strip()})
            if result is not None:
                st.success("Reflection saved.")
                st.rerun()
    for entry in entries[:5]:
        with st.expander(f'{entry["entry_date"]} · {entry.get("mood") or "Reflection"}'):
            with st.form(f'journal_edit_{entry["id"]}'):
                edit_mood = st.select_slider("Mood", options=["Low","Okay","Good","Great"], value=entry.get("mood") if entry.get("mood") in ["Low","Okay","Good","Great"] else "Okay", key=f'journal_mood_{entry["id"]}')
                edit_content = st.text_area("Reflection", value=entry["content"], key=f'journal_content_{entry["id"]}')
                if st.form_submit_button("Save reflection changes"):
                    if edit_content.strip():
                        result = api("PATCH", f'/journal/{entry["id"]}', {"mood":edit_mood,"content":edit_content.strip()})
                        if result is not None:
                            st.session_state["flash_message"] = "Reflection updated."
                            st.rerun()
                    else:
                        st.warning("Reflection cannot be empty.")
            if st.button("Delete reflection", key=f'journal_del_{entry["id"]}'):
                result = api("DELETE", f'/journal/{entry["id"]}')
                if result is not None:
                    st.session_state["flash_message"] = "Reflection deleted."
                    st.rerun()


elif page == "Pricing":
    pricing_page()


elif page == "Account":
    st.header("⚙️ Account & privacy")
    profile = api("GET", "/me")
    if profile:
        st.write(f'**Name:** {profile["name"]}')
        st.write(f'**Email:** {profile["email"]}')
    st.subheader("Export your data")
    st.caption("Download a copy of your goals, tasks, habits, check-ins, journal entries and manual finance records.")
    export_data = api("GET", "/account/export")
    if export_data is not None:
        st.download_button(
            "Download my LIFE OS data",
            data=json.dumps(export_data, ensure_ascii=False, indent=2),
            file_name="life-os-data-export.json",
            mime="application/json",
            use_container_width=True,
        )
    st.divider()
    st.subheader("Delete account")
    st.warning("This permanently deletes your LIFE OS account and all goals, tasks, habits, journal entries and finance records. This cannot be undone.")
    # Keep the destructive confirmation and submit action inside one form.
    # Streamlit forms avoid rerunning the whole page on every keystroke, which
    # previously left the disabled button stuck and Enter could change sidebar state.
    with st.form("delete_account_confirmation", clear_on_submit=False):
        confirmation = st.text_input(
            "Type DELETE to confirm",
            placeholder="Type DELETE exactly",
            help="This confirmation is case-sensitive.",
            key="delete_account_confirmation_text",
        )
        delete_submitted = st.form_submit_button(
            "Permanently delete my account",
            type="primary",
            disabled=confirmation.strip() != "DELETE",
            use_container_width=True,
        )
    if delete_submitted:
        if confirmation.strip() != "DELETE":
            st.error('Please type DELETE exactly to confirm account deletion.')
        else:
            result = api("DELETE", "/account")
            if result and result.get("deleted"):
                st.session_state.token = None
                st.session_state.user = None
                st.session_state.pop("delete_account_confirmation_text", None)
                st.session_state["flash_message"] = "Your LIFE OS account and associated data were deleted."
                st.rerun()


render_footer()