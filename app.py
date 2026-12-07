import logging
import streamlit as st
from rag import answer, mask
st.set_page_config(page_title='Vectra AI',page_icon='🛠️')
st.title('Vectra AI | IT Support Agent')
st.caption('Current knowledge base only • citations • safe escalation')
if 'history' not in st.session_state: st.session_state.history=[]
for role, text in st.session_state.history:
    with st.chat_message(role): st.markdown(text)
if q:=st.chat_input('Ask an IT support question'):
    q=mask(q)
    st.session_state.history.append(('user',q))
    with st.chat_message('user'): st.write(q)
    with st.chat_message('assistant'):
        try:
            with st.spinner('Searching and verifying knowledge base…'): r=answer(q)
            text=r['answer']+'\n\nSources: '+(', '.join(r['citations']) or 'None')
        except RuntimeError as exc:
            logging.exception('Support agent configuration error')
            text=f'Configuration error: {exc}'
        except Exception:
            logging.exception('Support answer request failed')
            text='Service temporarily unavailable. Please raise an IT service desk ticket.'
        st.write(text)
    st.session_state.history.append(('assistant',text))
