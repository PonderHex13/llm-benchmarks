from utils.text import safe_filename


def test_basic():
    assert safe_filename('My Report.PDF') == 'my_report.pdf'


def test_empty():
    assert safe_filename('***') == 'untitled'
