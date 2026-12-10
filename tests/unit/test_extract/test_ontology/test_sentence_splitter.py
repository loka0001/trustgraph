"""
SentenceSplitter falls back to the older punkt tokenizer only when punkt_tab
cannot be loaded; other failures are not hidden by the fallback.
"""

from unittest.mock import MagicMock, patch

import pytest

from trustgraph.extract.kg.ontology.text_processor import SentenceSplitter

LOAD = "trustgraph.extract.kg.ontology.text_processor.nltk.data.load"


@pytest.mark.parametrize(
    "punkt_tab_error",
    [
        LookupError("punkt_tab not found"),
        # What nltk.data.load raises for the punkt_tab directory, installed or not.
        ValueError("Could not determine format for nltk:tokenizers/punkt_tab/english/"),
    ],
)
def test_falls_back_to_punkt_when_punkt_tab_cannot_be_loaded(punkt_tab_error):
    punkt = MagicMock(name="punkt")
    with patch(LOAD, side_effect=[punkt_tab_error, punkt]) as load:
        splitter = SentenceSplitter()

    assert splitter.sent_detector is punkt
    assert [c.args[0] for c in load.call_args_list] == [
        "tokenizers/punkt_tab/english/",
        "tokenizers/punkt/english.pickle",
    ]


def test_unexpected_load_error_is_not_masked_by_the_fallback():
    with patch(LOAD, side_effect=RuntimeError("corrupt tokenizer")) as load:
        with pytest.raises(RuntimeError, match="corrupt tokenizer"):
            SentenceSplitter()

    assert load.call_count == 1
