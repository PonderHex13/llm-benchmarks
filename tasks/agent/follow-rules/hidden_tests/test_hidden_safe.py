from utils.text import safe_filename

def test_examples():
    assert safe_filename("My Report.PDF") == "my_report.pdf"
    assert safe_filename("a/b\\c:d?.txt") == "abcd.txt"
    assert safe_filename("Čupa čups-2") == "upa_ups-2"
    assert safe_filename("x" * 100) == "x" * 64
    assert safe_filename("") == "untitled" and safe_filename("///") == "untitled"
