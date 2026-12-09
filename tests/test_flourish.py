from etf_disclosures.flourish import extract_flourish_data


def test_extracts_rows_dates_and_html_entities():
    html = """
    <html><head><title>Final gains</title></head><body><script>
    _Flourish_data = {"rows":[{"columns":["Fund &amp; ETF","0.10",new Date(1768176000000)]}]};
    </script></body></html>
    """
    result = extract_flourish_data(html)
    assert result["title"] == "Final gains"
    assert result["data"]["rows"][0]["columns"] == ["Fund & ETF", "0.10", "2026-01-12"]


def test_missing_data_is_rejected():
    try:
        extract_flourish_data("<html></html>")
    except ValueError as error:
        assert "_Flourish_data" in str(error)
    else:
        raise AssertionError("Expected missing Flourish data to fail")


def test_ignores_javascript_after_first_data_object():
    html = """
    <script>
    _Flourish_data = {"rows":[]}; window.after = {"setting": true};
    </script>
    """
    assert extract_flourish_data(html)["data"] == {"rows": []}

