import os
from unittest.mock import patch
from streamlit.testing.v1 import AppTest
from engine import read_file, split_text, word_export, pdf_export

def test_files():
    text = "Short. " + "x"*1100 + ". " + "y"*2000 + " END"
    chunks = list(split_text(text))
    assert chunks[-1].endswith("END") and len(chunks)<10
    for suffix, data in [('txt',b"Water cycle"),('docx',word_export("Title","Water cycle")),('pdf',pdf_export("Title","Water cycle"))]:
        assert "Water cycle" in read_file("chapter."+suffix,data)[1][0][1]
    try:
        read_file("bad.pdf",b"broken")
    except ValueError:
        pass
    else:
        raise AssertionError

def test_session():
    with patch.dict(os.environ,GROQ_API_KEY=""):
        app = AppTest.from_file("app.py",default_timeout=15).run()
        app.checkbox[0].check().run()
        app.button[0].click().run()
        assert "transpiration" in app.session_state["work"][0][2]
        app.selectbox[0].select("Notes").run()
        app.button[0].click().run()
        assert app.warning and not app.exception
        with patch.dict(os.environ,GROQ_API_KEY="test"),patch("groq.Groq") as client:
            send = client.return_value.chat.completions.create
            send.return_value.choices[0].message.content = "Practice notes"
            app.run()
            app.selectbox[0].select("Notes").run()
            app.button[0].click().run()
            assert not app.exception and "transpiration" in send.call_args.kwargs["messages"][1]["content"]
            assert app.session_state["work"][0][2]=="Practice notes"
        app.sidebar.button[0].click().run()
        assert not app.session_state["work"] and not app.exception

if __name__=="__main__":
    test_files()
    test_session()
    print("Passed")
