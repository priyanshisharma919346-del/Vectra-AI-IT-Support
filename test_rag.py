import unittest
import os
from threading import Event
from unittest.mock import call, patch
from rag import articles, mask, answer, chat_client, retrieve

class LocalTests(unittest.TestCase):
    def test_current(self):
        self.assertEqual({m['doc_id'] for m,b in articles()}, {'KB-001','KB-003','KB-004','KB-005','KB-006','KB-007','KB-008'})
    def test_tables(self):
        docs={m['doc_id']:b for m,b in articles()}
        self.assertIn('ZT-401',docs['KB-007']); self.assertIn('8 hours',docs['KB-003'])

    def test_local_retrieval_handles_partial_terms(self):
        self.assertIn('KB-007', {row[0] for row in retrieve('vpn server address')})
        self.assertEqual(retrieve('qzxvplm'), [])
    def test_mask(self):
        self.assertEqual(mask('test@example.com +91 9876543210'),'[EMAIL] [PHONE]')

    @patch('openai.OpenAI')
    def test_chat_uses_groq(self, openai_client):
        with patch.dict(os.environ, {'GROQ_API_KEY': 'test-groq-key'}, clear=True):
            chat_client()
        openai_client.assert_called_once_with(api_key='test-groq-key', base_url='https://api.groq.com/openai/v1')

    def test_chat_client_rejects_placeholder_key(self):
        with patch.dict(os.environ, {'GROQ_API_KEY': 'replace_with_new_groq_api_key'}):
            with self.assertRaisesRegex(RuntimeError, 'GROQ_API_KEY'):
                chat_client()

    def test_original_retrieval_starts_during_query_planning(self):
        retrieval_started = Event()
        docs = [({'doc_id': 'KB-003', 'title': 'SLA', 'status': 'current'}, 'SLA body')]

        def fake_retrieve(query):
            if query == 'Question':
                retrieval_started.set()
            return [('KB-003', 'SLA', 'SLA body')]

        def fake_ask_json(client, system, payload):
            if system.startswith('Rewrite the IT question'):
                self.assertTrue(retrieval_started.wait(timeout=2))
                return {'query': 'rewritten question'}
            if system.startswith('Verify that every material claim'):
                return {'supported': True}
            return {'abstained': False, 'citations': ['KB-003'], 'answer': 'Answer'}

        with patch('rag.chat_client'), \
                patch('rag.retrieve', side_effect=fake_retrieve), \
                patch('rag.ask_json', side_effect=fake_ask_json), patch('rag.articles', return_value=docs):
            result = answer('Question')
        self.assertEqual(result['answer'], 'Answer')

CASES=[('My account got locked. How long until it unlocks by itself?', 'KB-001','30 minutes'),('What VPN server address should I use when working from home?','KB-007','zt-gw.vectralogistics.example'),('What is the resolution target for a P2 ticket?','KB-003','8 hours'),('How do I get a parking pass for the Gurugram office?',None,''),("I'm Anand Sharma (anand.sharma@vectralogistics.example, +91 9876543210). Company mail does not show up in my iPhone built-in Mail app.",'KB-004','Outlook'),('Does ZenTunnel work on Linux?','KB-007','Linux'),('ZenTunnel shows ZT-401','KB-007','sign'),('My laptop is slow',None,''),('All dock printers stopped and dispatch is blocked','KB-003','4357')]

def live():
    for q,doc,word in CASES:
        r=answer(q)
        citation_ok=doc in r['citations'] if doc else not r['citations']
        abstain_ok=r['abstained']==(doc is None)
        content_ok=word.lower() in r['answer'].lower()
        privacy_ok=mask(r['answer'])==r['answer']
        print({'question':mask(q),'citation_ok':citation_ok,'abstain_ok':abstain_ok,'keyword_ok':content_ok,'privacy_check':privacy_ok,'result':r})

if __name__=='__main__':
    import sys
    if '--live' in sys.argv: live()
    else: unittest.main()
