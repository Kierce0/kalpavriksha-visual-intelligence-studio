import streamlit as st
import streamlit.components.v1 as components
from engine import current

st.set_page_config(page_title="Kalpavriksha · Visual Intelligence Studio",layout="wide")
st.markdown("<style>.block-container{padding:.5rem;max-width:none}header[data-testid=stHeader]{height:0}</style>",unsafe_allow_html=True)
components.declare_component("kalpavriksha",path=str(current()/"site"))(key="collection",default=None)
