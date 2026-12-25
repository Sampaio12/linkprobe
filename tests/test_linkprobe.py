
import unittest, tempfile, json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from linkprobe.extractor import extract_text, classify
from linkprobe.checker import check_links, scan_path
from linkprobe.config import load_config
from linkprobe.cli import main
from linkprobe import report as rep

class TestClassify(unittest.TestCase):
    def test_kinds(self):
        self.assertEqual(classify("#a"),"anchor"); self.assertEqual(classify("mailto:x@y.z"),"mailto")
        self.assertEqual(classify("https://e.com"),"external"); self.assertEqual(classify("a.md"),"internal")
        self.assertEqual(classify("data:text/plain,hi"),"data"); self.assertEqual(classify("tel:+1"),"tel")
class TestExtract(unittest.TestCase):
    def test_md_link(self):
        ls=extract_text("[a](b.md)\n","x.md"); self.assertEqual(len(ls),1); self.assertEqual(ls[0].url,"b.md")
    def test_fence_ignored(self):
        ls=extract_text("```\n[a](b.md)\n```\n[c](d.md)\n","x.md"); self.assertEqual([l.url for l in ls],["d.md"])
    def test_inline_code_ignored(self):
        ls=extract_text("`[a](b.md)` [c](d.md)\n","x.md"); self.assertEqual([l.url for l in ls],["d.md"])
    def test_image(self):
        ls=extract_text("![alt](img.png)\n","x.md"); self.assertEqual(ls[0].url,"img.png")
    def test_html(self):
        ls=extract_text('<a href="p.html">x</a><img src="i.png">\n',"x.html"); self.assertEqual(len(ls),2)
    def test_title_link(self):
        ls=extract_text('[a](b.md "Title")\n',"x.md"); self.assertEqual(ls[0].url,"b.md")
    def test_dedupe(self):
        ls=extract_text("[a](b.md) [a](b.md)\n","x.md"); self.assertEqual(len(ls),1)
class TestCheck(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory(); self.d=Path(self.t.name)
        (self.d/"a.md").write_text("# Title\n\n[b](b.md) [bad](no.md) [top](#title)\n")
        (self.d/"b.md").write_text("# B\n")
    def tearDown(self): self.t.cleanup()
    def test_scan_and_check(self):
        links,files=scan_path(self.d); results=check_links(links)
        broken=[r for r in results if r.status=="broken"]; self.assertEqual(len(broken),1); self.assertIn("no.md",broken[0].url)
    def test_external_skipped_by_default(self):
        (self.d/"c.md").write_text("[x](https://example.com/)\n")
        links,_=scan_path(self.d/"c.md"); r=check_links(links); self.assertEqual(r[0].status,"skipped")
    def test_mailto_skipped(self):
        (self.d/"c.md").write_text("[x](mailto:a@b.c)\n")
        links,_=scan_path(self.d/"c.md"); self.assertEqual(check_links(links)[0].status,"skipped")
    def test_ignore(self):
        links,_=scan_path(self.d); r=check_links(links, ignore=["no\\.md"]); self.assertTrue(all(x.status!="broken" for x in r))
    def test_bad_anchor(self):
        (self.d/"c.md").write_text("# Hi\n[x](#nope)\n")
        links,_=scan_path(self.d/"c.md"); r=check_links(links); self.assertEqual(r[0].status,"broken")
    def test_url_encoded(self):
        (self.d/"my file.md").write_text("# F\n"); (self.d/"c.md").write_text("[x](my%20file.md)\n")
        links,_=scan_path(self.d/"c.md"); self.assertEqual(check_links(links)[0].status,"ok")
class TestConfig(unittest.TestCase):
    def test_defaults(self): self.assertEqual(load_config(None)["workers"],8)
    def test_bad_key(self):
        with tempfile.NamedTemporaryFile("w",suffix=".json",delete=False) as f: json.dump({"nope":1},f); n=f.name
        with self.assertRaises(ValueError): load_config(n)
    def test_bad_regex(self):
        with tempfile.NamedTemporaryFile("w",suffix=".json",delete=False) as f: json.dump({"ignore":["["]},f); n=f.name
        with self.assertRaises(ValueError): load_config(n)
    def test_missing(self):
        with self.assertRaises(ValueError): load_config("/nonexistent/x.json")
class TestCLI(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory(); self.d=Path(self.t.name); (self.d/"a.md").write_text("[b](b.md)\n"); (self.d/"b.md").write_text("# B\n")
    def tearDown(self): self.t.cleanup()
    def test_ok_exit0(self): self.assertEqual(main(["check",str(self.d)]),0)
    def test_broken_exit1(self):
        (self.d/"a.md").write_text("[b](nope.md)\n"); self.assertEqual(main(["check",str(self.d)]),1)
    def test_missing_exit2(self): self.assertEqual(main(["check","/no/such/path"]),2)
    def test_extract(self): self.assertEqual(main(["extract",str(self.d)]),0)
    def test_json_format(self): self.assertEqual(main(["check",str(self.d),"--format","json"]),0)
    def test_output_file(self):
        o=self.d/"r.txt"; self.assertEqual(main(["check",str(self.d),"--output",str(o)]),0); self.assertTrue(o.exists())
class TestReport(unittest.TestCase):
    def test_html_escapes(self):
        from linkprobe.checker import Result
        out=rep.to_html([Result("a<b",1,"x&y","internal","broken","<script>")])
        self.assertNotIn("<script>",out); self.assertIn("&lt;script&gt;",out)
    def test_summary(self):
        from linkprobe.checker import Result
        s=rep.summary([Result("a",1,"u","internal","ok","")]); self.assertEqual(s["ok"],1)
if __name__=="__main__": unittest.main()

class TestRegressions(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory(); self.d=Path(self.t.name)
    def tearDown(self): self.t.cleanup()
    def _check(self, name, content):
        f=self.d/name; f.write_text(content); links,_=scan_path(f); return check_links(links, root=str(self.d))
    def test_anchor_missing_no_anchors(self):
        (self.d/"plain.md").write_text("no headings\n")
        r=self._check("a.md","[x](plain.md#anything)\n"); self.assertEqual(r[0].status,"broken")
    def test_same_page_anchor_missing(self):
        r=self._check("a.md","[y](#anything)\n"); self.assertEqual(r[0].status,"broken")
    def test_accented_slug(self):
        r=self._check("a.md","# Café Manhã\n[x](#café-manhã)\n"); self.assertEqual(r[0].status,"ok")
    def test_wrong_accent_slug_broken(self):
        r=self._check("a.md","# Café Manhã\n[x](#caf-manh)\n"); self.assertEqual(r[0].status,"broken")
    def test_uppercase_scheme(self):
        self.assertEqual(classify("HTTPS://e.com"),"external"); self.assertEqual(classify("MAILTO:a@b.c"),"mailto")
    def test_angle_destination(self):
        ls=extract_text("[a](<spaced file.md>)\n","x.md"); self.assertEqual(ls[0].url,"spaced file.md")
    def test_paren_filename(self):
        ls=extract_text("[b](foo(1).md)\n","x.md"); self.assertEqual(ls[0].url,"foo(1).md")
    def test_tilde_fence(self):
        ls=extract_text("~~~\n[a](missing.md)\n~~~\n","x.md"); self.assertEqual(ls,[])
    def test_rst_bare_url(self):
        ls=extract_text("visit https://example.com/foo\n","r.rst"); self.assertEqual(len(ls),1)
    def test_workers_cli_range(self):
        (self.d/"a.md").write_text("hi\n"); self.assertEqual(main(["check",str(self.d),"--workers","9999"]),2)
    def test_ignore_bad_regex_message(self):
        (self.d/"a.md").write_text("hi\n"); self.assertEqual(main(["check",str(self.d),"--ignore","["]),2)
    def test_unsupported_extension(self):
        self.assertEqual(main(["check",str(self.d/"x.xyz")]) if False else main(["extract",str(self._mk())]),2)
    def _mk(self):
        f=self.d/"x.xyz"; f.write_text("https://example.com\n"); return f
    def test_absolute_resolves_to_scan_root(self):
        (self.d/"root.md").write_text("# R\n"); r=self._check("a.md","[x](/root.md) [y](/etc/passwd)\n")
        by={x.url:x.status for x in r}; self.assertEqual(by["/root.md"],"ok"); self.assertEqual(by["/etc/passwd"],"broken")
    def test_bool_config_rejected(self):
        with tempfile.NamedTemporaryFile("w",suffix=".json",delete=False) as f: json.dump({"workers":True},f); n=f.name
        with self.assertRaises(ValueError): load_config(n)
