import unittest
from camalanca.editorial_notes import content_hash, remove_review_notes


class EditorialNotesTests(unittest.TestCase):
    def setUp(self):
        self.raw = ('<!-- wp:html --><details><summary>Registro di provenienza</summary>'
                    '<p>Fonte interna</p></details><!-- /wp:html -->'
                    '<!-- wp:group --><div class="pending-box"><p>I dati RUNTS sono trascritti dalla schermata.</p>'
                    '</div><!-- /wp:group -->'
                    '<!-- wp:group --><div class="pending-box"><p>Struttura proposta: bilanci e rendiconti.</p>'
                    '</div><!-- /wp:group --><p>Contenuto pubblico</p>')

    def test_removes_only_identified_blocks(self):
        self.assertEqual(remove_review_notes(self.raw, content_hash(self.raw)), '<p>Contenuto pubblico</p>')

    def test_rejects_drift_missing_and_duplicate(self):
        with self.assertRaises(ValueError):
            remove_review_notes(self.raw, "wrong")
        for raw in (self.raw.replace("Registro di provenienza", "Altro"), self.raw + self.raw):
            with self.assertRaises(ValueError):
                remove_review_notes(raw, content_hash(raw))
