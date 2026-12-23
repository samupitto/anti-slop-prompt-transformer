"""Tests for skills/anti-slop/scripts/detect_slop.py.

Every rule ships with must-leave-alone cases: legitimate output a naive
detector would flag. If a rule change breaks one of those, the rule is
wrong, not the test.
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SCRIPT = os.path.join(REPO, "skills", "anti-slop", "scripts", "detect_slop.py")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import helpers  # noqa: E402,F401
import detect_slop as detect  # noqa: E402


class DetectorCase(unittest.TestCase):
    def scan(self, files, profile="universal", fail_on="error",
             identity=None, config=None):
        """files: {name: content}. Returns (result, exit_code)."""
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for name, content in files.items():
                path = os.path.join(tmp, name)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(content)
                paths.append(path)
            return detect.run(paths, config or {}, profile, fail_on, identity)

    def rules(self, result):
        return [f["rule"] for f in result["findings"]]


class TestVisibleTodo(DetectorCase):
    def test_placeholder_on_the_page_flagged(self):
        for text in ("TODO: prezzo", "DA COMPLETARE", "Da inserire", "TBD",
                     "Lorem ipsum dolor"):
            result, _ = self.scan({"a.html": "<p>%s</p>" % text})
            self.assertIn("visible-todo", self.rules(result), text)

    def test_placeholder_filled_in_by_script_flagged(self):
        page = "<p id=t></p><script>const d={tel:'Da completare'}</script>"
        result, _ = self.scan({"a.html": page})
        self.assertIn("visible-todo", self.rules(result))

    def test_prompt_file_is_not_part_of_the_result(self):
        files = {"index.html": "<style>a{transition:opacity 1s}</style><p>x</p>",
                 "prompt.md": "Officina Mozzo, prefers-reduced-motion"}
        with tempfile.TemporaryDirectory() as tmp:
            for name, content in files.items():
                with open(os.path.join(tmp, name), "w", encoding="utf-8") as fh:
                    fh.write(content)
            result, _ = detect.run([tmp], {}, "universal", "error",
                                   "Officina Mozzo")
        self.assertIn("missing-reduced-motion", self.rules(result))
        self.assertIn("identity-missing", self.rules(result))
        self.assertEqual(result["summary"]["files_scanned"], 1)

    def test_must_leave_alone_code_comments_and_todo_apps(self):
        for page in ("<!-- TODO: prezzo --><p>Tazze</p>",
                     "<script>// TODO refactor\nlet a=1</script>",
                     "<style>/* TODO */</style><p>Ciao</p>",
                     "<h1>I miei todo</h1>", "<p>Todo list</p>",
                     '<p class="todo">Latte</p>'):
            result, _ = self.scan({"a.html": page})
            self.assertNotIn("visible-todo", self.rules(result), page)


class TestGradient(DetectorCase):
    def test_purple_pink_gradient_flagged(self):
        result, _ = self.scan({"a.css": ".hero{background:linear-gradient(135deg,#a855f7,#ec4899)}"})
        self.assertIn("purple-pink-gradient", self.rules(result))

    def test_tailwind_purple_pink_flagged(self):
        result, _ = self.scan({"a.html": '<div class="bg-gradient-to-r from-purple-500 to-pink-500">x</div>'})
        self.assertIn("purple-pink-gradient", self.rules(result))

    def test_must_leave_alone_single_hue_brand_gradient(self):
        result, code = self.scan({"a.css": ".hero{background:linear-gradient(135deg,#7c3aed,#4c1d95)}"})
        self.assertEqual(result["findings"], [])
        self.assertEqual(code, 0)

    def test_must_leave_alone_brand_gradient_with_ignore(self):
        css = ("/* anti-slop-ignore-next-line purple-pink-gradient -- brand palette, "
               "see brand book p.4 */\n"
               ".hero{background:linear-gradient(135deg,purple,pink)}")
        result, _ = self.scan({"a.css": css})
        self.assertNotIn("purple-pink-gradient", self.rules(result))

    def test_must_leave_alone_prohibition_mention(self):
        result, _ = self.scan({"a.md": "constraints: no purple-pink gradient; no gradient headlines"})
        self.assertEqual(result["findings"], [])


class TestGlass(DetectorCase):
    def test_overuse_flagged_above_two(self):
        css = "\n".join(".c%d{backdrop-filter:blur(8px)}" % i for i in range(4))
        result, _ = self.scan({"a.css": css})
        self.assertIn("glassmorphism-overuse", self.rules(result))

    def test_must_leave_alone_once_on_nav(self):
        result, _ = self.scan({"a.css": "nav{backdrop-filter:blur(12px);position:sticky}"})
        self.assertEqual(result["findings"], [])

    def test_must_leave_alone_twice(self):
        css = "nav{backdrop-filter:blur(12px)}\n.chip{backdrop-filter:blur(4px)}"
        result, _ = self.scan({"a.css": css})
        self.assertNotIn("glassmorphism-overuse", self.rules(result))

    def test_glass_on_table_row_is_error(self):
        result, code = self.scan({"a.css": "tr.row{backdrop-filter:blur(6px)}"})
        finding = [f for f in result["findings"] if f["rule"] == "glass-on-table-row"]
        self.assertTrue(finding)
        self.assertEqual(finding[0]["severity"], "error")
        self.assertEqual(code, 2)


class TestEmojiIcon(DetectorCase):
    def test_emoji_in_button_flagged(self):
        result, _ = self.scan({"a.html": "<button>\U0001F680 Launch</button>"})
        self.assertIn("emoji-icon", self.rules(result))

    def test_emoji_in_nav_flagged(self):
        result, _ = self.scan({"a.html": "<nav><a href='/'>\U0001F3E0 Home</a></nav>"})
        self.assertIn("emoji-icon", self.rules(result))

    def test_must_leave_alone_emoji_in_user_content(self):
        html = "<article><p>Great coffee \u2615, best in town!</p></article>"
        result, _ = self.scan({"a.html": html})
        self.assertNotIn("emoji-icon", self.rules(result))


class TestFillerCopy(DetectorCase):
    def test_filler_phrases_flagged(self):
        md = "Crafted with love, where every cup tells a story. A seamless experience."
        result, _ = self.scan({"a.md": md})
        self.assertGreaterEqual(self.rules(result).count("filler-copy"), 1)

    def test_must_leave_alone_concrete_copy(self):
        md = "Espresso 2.50 EUR, roasted in Lecco on Tuesdays. Seamless payment at the till."
        result, _ = self.scan({"a.md": md})
        self.assertNotIn("filler-copy", self.rules(result))

    def test_must_leave_alone_banned_list_mention(self):
        md = ("## Global Banned List\n"
              "filler like crafted with love, seamless experience\n"
              "## Copy\n"
              "Open 7-19, beans from Huila.")
        result, _ = self.scan({"a.md": md})
        self.assertNotIn("filler-copy", self.rules(result))


class TestMotion(DetectorCase):
    def test_transition_width_flagged(self):
        result, _ = self.scan({"a.css": ".card{transition:width .3s ease}"})
        self.assertIn("layout-shifting-animation", self.rules(result))

    def test_keyframes_top_flagged(self):
        css = "@keyframes drop{from{top:-40px}to{top:0}}"
        result, _ = self.scan({"a.css": css})
        self.assertIn("layout-shifting-animation", self.rules(result))

    def test_must_leave_alone_transform_opacity(self):
        css = (".card{transition:transform .3s,opacity .3s}\n"
               "@media (prefers-reduced-motion: reduce){.card{transition:none}}")
        result, _ = self.scan({"a.css": css})
        self.assertEqual(result["findings"], [])

    def test_missing_reduced_motion_flagged(self):
        result, _ = self.scan({"a.css": ".card{transition:opacity .3s}"})
        self.assertIn("missing-reduced-motion", self.rules(result))

    def test_must_leave_alone_reduced_motion_in_other_file(self):
        result, _ = self.scan({
            "a.css": ".card{transition:opacity .3s}",
            "b.css": "@media (prefers-reduced-motion: reduce){*{animation:none}}",
        })
        self.assertNotIn("missing-reduced-motion", self.rules(result))

    def test_must_leave_alone_no_animation_word_only(self):
        result, _ = self.scan({"a.md": "constraints: no layout-moving animation"})
        self.assertEqual(result["findings"], [])


class TestSilentNA(DetectorCase):
    def test_silent_na_in_dashboard_flagged_error(self):
        js = "function Panel(metric){ return metric.value ?? 'N/A'; } // dashboard panel"
        result, code = self.scan({"a.js": js}, profile="dashboard")
        finding = [f for f in result["findings"] if f["rule"] == "silent-na"]
        self.assertTrue(finding)
        self.assertEqual(finding[0]["severity"], "error")
        self.assertEqual(code, 2)

    def test_must_leave_alone_explained_no_telemetry_comment(self):
        js = ("// N/A here means NO_TELEMETRY: node has not reported yet\n"
              "const label = state === 'NO_TELEMETRY' ? 'N/A' : value; // dashboard metric")
        result, _ = self.scan({"a.js": js}, profile="dashboard")
        # The explained comment line is left alone; the code line names the state.
        self.assertNotIn("silent-na", self.rules(result))

    def test_must_leave_alone_prohibition(self):
        md = "freshness contract -> constraints: no silent N/A; zero silent N/A in panels"
        result, _ = self.scan({"a.md": md}, profile="dashboard")
        self.assertNotIn("silent-na", self.rules(result))

    def test_must_leave_alone_na_outside_dashboard(self):
        result, _ = self.scan({"a.html": "<label>Middle name (N/A if none)</label>"},
                              profile="web")
        self.assertNotIn("silent-na", self.rules(result))


class TestInventedData(DetectorCase):
    def test_random_metric_flagged_error(self):
        js = "const activeUsers = Math.floor(Math.random() * 5000) + 12000;"
        result, code = self.scan({"a.js": js})
        self.assertIn("invented-data", self.rules(result))
        self.assertEqual(code, 2)

    def test_random_testimonial_flagged(self):
        js = "const rating = 4 + Math.random(); // testimonial stars"
        result, _ = self.scan({"a.js": js})
        self.assertIn("invented-data", self.rules(result))

    def test_must_leave_alone_game_dice(self):
        js = "const roll = Math.floor(Math.random() * 6) + 1; // dice"
        result, _ = self.scan({"a.js": js}, profile="game")
        self.assertNotIn("invented-data", self.rules(result))
        result, _ = self.scan({"a.js": js})  # also clean under universal
        self.assertNotIn("invented-data", self.rules(result))

    def test_must_leave_alone_shuffle(self):
        js = "deck.sort(() => Math.random() - 0.5); // shuffle cards"
        result, _ = self.scan({"a.js": js})
        self.assertNotIn("invented-data", self.rules(result))


class TestIdentity(DetectorCase):
    def test_identity_present_passes(self):
        result, code = self.scan({"a.html": "<title>Velvet Roast</title>"},
                                 identity="Velvet Roast")
        self.assertEqual(result["identity"], {"name": "Velvet Roast", "found": True})
        self.assertEqual(code, 0)

    def test_identity_missing_is_error_cover_logo(self):
        result, code = self.scan({"a.html": "<title>Coffee Shop</title>"},
                                 identity="Velvet Roast")
        self.assertEqual(result["identity"]["found"], False)
        finding = [f for f in result["findings"] if f["rule"] == "identity-missing"]
        self.assertTrue(finding)
        self.assertIn("name does not appear", finding[0]["message"])
        self.assertEqual(code, 2)

    def test_no_identity_requested_is_null(self):
        result, _ = self.scan({"a.html": "<p>hi</p>"})
        self.assertIsNone(result["identity"])


class TestIgnoreAndConfig(DetectorCase):
    def test_ignore_file(self):
        css = ("/* anti-slop-ignore-file purple-pink-gradient */\n"
               ".a{background:linear-gradient(purple,pink)}\n"
               ".b{background:linear-gradient(purple,pink)}")
        result, _ = self.scan({"a.css": css})
        self.assertNotIn("purple-pink-gradient", self.rules(result))

    def test_ignore_next_line_all_rules(self):
        css = ("/* anti-slop-ignore-next-line */\n"
               ".a{background:linear-gradient(purple,pink);transition:width 1s}")
        result, _ = self.scan({"a.css": css})
        self.assertEqual(result["findings"], [])

    def test_ignore_wrong_rule_does_not_suppress(self):
        css = ("/* anti-slop-ignore-next-line emoji-icon */\n"
               ".a{background:linear-gradient(purple,pink)}")
        result, _ = self.scan({"a.css": css})
        self.assertIn("purple-pink-gradient", self.rules(result))

    def test_config_rule_off_and_severity_override(self):
        css = ".a{background:linear-gradient(purple,pink)}"
        result, code = self.scan({"a.css": css},
                                 config={"rules": {"purple-pink-gradient": "off"}})
        self.assertEqual(result["findings"], [])
        result, code = self.scan({"a.css": css},
                                 config={"rules": {"purple-pink-gradient": "error"}})
        self.assertEqual(result["findings"][0]["severity"], "error")
        self.assertEqual(code, 2)

    def test_config_ignore_glob(self):
        with tempfile.TemporaryDirectory() as tmp:
            vendor = os.path.join(tmp, "vendor")
            os.makedirs(vendor)
            with open(os.path.join(vendor, "a.css"), "w") as fh:
                fh.write(".a{background:linear-gradient(purple,pink)}")
            # Everything ignored -> nothing scannable is a usage error, not a pass.
            with self.assertRaises(detect.UsageError):
                detect.run([tmp], {"ignore": ["*/vendor/*"]},
                           "universal", "error", None)

    def test_config_ignore_glob_mixed(self):
        result, _ = self.scan(
            {"vendor/a.css": ".a{background:linear-gradient(purple,pink)}",
             "b.css": ".b{color:red}"},
            config={"ignore": ["*/vendor/*"]})
        self.assertEqual(result["findings"], [])
        self.assertEqual(result["summary"]["files_scanned"], 1)

    def test_unknown_config_rule_is_usage_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = os.path.join(tmp, "cfg.json")
            with open(cfg, "w") as fh:
                json.dump({"rules": {"nope": "off"}}, fh)
            with self.assertRaises(detect.UsageError):
                detect.load_config(cfg)


class TestExitCodesAndOutput(DetectorCase):
    def test_warning_below_threshold_exits_0(self):
        result, code = self.scan({"a.css": ".a{background:linear-gradient(purple,pink)}"},
                                 fail_on="error")
        self.assertEqual(result["status"], "warn")
        self.assertEqual(code, 0)

    def test_warning_at_threshold_exits_2(self):
        result, code = self.scan({"a.css": ".a{background:linear-gradient(purple,pink)}"},
                                 fail_on="warning")
        self.assertEqual(result["status"], "fail")
        self.assertEqual(code, 2)

    def test_not_profiled_always_reported_never_passed(self):
        result, _ = self.scan({"a.html": "<p>clean</p>"})
        checks = [item["check"] for item in result["not_profiled"]]
        self.assertTrue(any("contrast" in c for c in checks))
        self.assertTrue(any("FPS" in c for c in checks))
        self.assertTrue(any("accessibility" in c for c in checks))
        text = detect.render_text(result)
        self.assertIn("Not profiled (not checked, not passed)", text)

    def test_json_shape(self):
        result, _ = self.scan({"a.css": ".a{background:linear-gradient(purple,pink)}"})
        for key in ("status", "findings", "summary", "not_profiled", "identity"):
            self.assertIn(key, result)
        finding = result["findings"][0]
        for key in ("rule", "severity", "file", "line", "evidence", "message", "fix"):
            self.assertIn(key, finding)
        json.dumps(result)  # serialisable

    def test_missing_path_is_usage_error(self):
        with self.assertRaises(detect.UsageError):
            detect.run(["/nonexistent-xyz"], {}, "universal", "error", None)

    def test_skips_node_modules_and_binary(self):
        with tempfile.TemporaryDirectory() as tmp:
            nm = os.path.join(tmp, "node_modules", "pkg")
            os.makedirs(nm)
            with open(os.path.join(nm, "a.css"), "w") as fh:
                fh.write(".a{background:linear-gradient(purple,pink)}")
            with open(os.path.join(tmp, "blob.css"), "wb") as fh:
                fh.write(b"\x00\x01\x02purple pink gradient")
            with open(os.path.join(tmp, "ok.css"), "w") as fh:
                fh.write(".b{color:red}")
            result, code = detect.run([tmp], {}, "universal", "error", None)
            self.assertEqual(result["findings"], [])
            self.assertEqual(result["summary"]["files_scanned"], 1)


class TestCLI(unittest.TestCase):
    def cli(self, *args):
        return subprocess.run([sys.executable, SCRIPT, *args],
                              capture_output=True, text=True)

    def test_cli_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            clean = os.path.join(tmp, "clean.html")
            with open(clean, "w") as fh:
                fh.write("<title>Velvet Roast</title><p>Espresso 2.50</p>")
            proc = self.cli("--identity", "Velvet Roast", clean)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("PASS", proc.stdout)

            slop = os.path.join(tmp, "slop.js")
            with open(slop, "w") as fh:
                fh.write("const revenue = Math.random() * 100000;")
            proc = self.cli("--format", "json", slop)
            self.assertEqual(proc.returncode, 2, proc.stderr)
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["status"], "fail")

            proc = self.cli(os.path.join(tmp, "missing"))
            self.assertEqual(proc.returncode, 1)

            proc = self.cli("--bogus-flag", clean)
            self.assertEqual(proc.returncode, 1)  # usage, not gate


if __name__ == "__main__":
    unittest.main()
